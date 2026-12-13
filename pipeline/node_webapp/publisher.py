from __future__ import annotations

import hashlib
import os
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import requests

from editorial_context.bundle import build_context_bundle
from editorial_context import archive_index as ec_archive_index
from pipeline.node_webapp.editorial import (
    EditorialResult,
    category_to_name,
    category_to_slug,
    clean_text,
    get_original_paragraphs,
    news_category,
    prepare_editorial,
    source_display_name,
)
from pipeline.node_webapp.media import MediaResult, prepare_media
from utils.classifier import clasificar as _clasificar
from utils.editorial_policy import evaluate_web_fallback
from utils.editorial_priority import priority_interleave
from utils.file_manager import JsonStateError, load_json, update_json
from utils.logging_setup import setup_logger
from utils.news_dedup import duplicate_reason
from utils.operation_result import OperationResult
from utils.paths import data_dir
from utils.queue_events import record_queue_event
from utils.stage_result import StageResult, StageStatus, result_from_counts
from utils.url_normalization import url_hash

logger = setup_logger("node_webapp.publisher", "publish_web.log")

DATA_DIR = str(data_dir())
INPUT = os.getenv("WEB_QUEUE_PATH", os.path.join(DATA_DIR, "noticias_web_pending.json"))
META_OUTPUT = os.getenv("META_QUEUE_PATH", os.path.join(DATA_DIR, "noticias_meta.json"))
SOCIAL_OUTPUT = os.getenv("SOCIAL_QUEUE_PATH", os.path.join(DATA_DIR, "noticias_sociales_pendientes.json"))
PUBLISHED_HISTORY = os.getenv("WEB_PUBLISHED_HISTORY_PATH", os.path.join(DATA_DIR, "noticias_web_publicadas.json"))
WEB_DEDUP_HISTORY_DAYS = int(os.getenv("WEB_DEDUP_HISTORY_DAYS", "7"))
ALLOWED_STATUS = {"published", "draft", "archived"}


class InvalidCredentialError(RuntimeError):
    pass


def classify(noticia: dict) -> str:
    seccion = news_category(noticia)
    if seccion and category_to_slug(seccion) != "sociedad":
        return seccion
    if seccion and seccion.lower().strip() == "sociedad":
        return seccion
    return _clasificar(noticia.get("titulo", ""), noticia.get("parrafos", []))


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def external_id(noticia: dict) -> str:
    basis = "|".join(
        str(noticia.get(key) or "")
        for key in ("canonical_url", "url", "titulo_original", "titulo", "fecha")
    )
    return hashlib.sha1(basis.encode("utf-8", errors="ignore")).hexdigest()


def _drop_empty(value: Any) -> Any:
    if isinstance(value, dict):
        cleaned = {key: _drop_empty(item) for key, item in value.items()}
        return {
            key: item
            for key, item in cleaned.items()
            if item is not None and item != "" and item != [] and item != {}
        }
    if isinstance(value, list):
        return [item for item in (_drop_empty(item) for item in value) if item not in (None, "", [], {})]
    return value


def _is_http_url(value: object) -> bool:
    parsed = urlparse(str(value or ""))
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _text_len(value: object) -> int:
    return len(clean_text(value))


def _parse_iso_datetime(value: object) -> datetime | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def validate_post_payload(payload: dict, *, now: datetime | None = None) -> list[str]:
    warnings: list[str] = []

    if not isinstance(payload.get("sources", []), list) or len(payload.get("sources", [])) > 10:
        warnings.append("invalid_sources")
    title_len = _text_len(payload.get("title"))
    if title_len < 8 or title_len > 240:
        warnings.append(f"title_length_out_of_range:{title_len}")

    excerpt_len = _text_len(payload.get("excerpt"))
    if excerpt_len < 20 or excerpt_len > 1500:
        warnings.append(f"excerpt_length_out_of_range:{excerpt_len}")

    if not clean_text(payload.get("contentHtml")):
        warnings.append("contentHtml_empty")

    if category_to_slug(str(payload.get("categorySlug") or "")) != payload.get("categorySlug"):
        warnings.append(f"invalid_categorySlug:{payload.get('categorySlug')}")

    status = payload.get("status")
    if status not in ALLOWED_STATUS:
        warnings.append(f"invalid_status:{status}")

    published_at = _parse_iso_datetime(payload.get("publishedAt"))
    if payload.get("publishedAt") and not published_at:
        warnings.append("publishedAt_invalid_iso")
    if status == "published":
        if not published_at:
            warnings.append("publishedAt_required_for_published")
        else:
            now_utc = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
            if published_at > now_utc:
                warnings.append("publishedAt_in_future")

    main_image = payload.get("mainImage")
    if not isinstance(main_image, dict):
        warnings.append("mainImage_required")
    else:
        if not _is_http_url(main_image.get("url")) or len(str(main_image.get("url") or "")) > 500:
            warnings.append("mainImage_url_invalid")
        for field in ("width", "height"):
            try:
                if int(main_image.get(field) or 0) <= 0:
                    warnings.append(f"mainImage_{field}_invalid")
            except (TypeError, ValueError):
                warnings.append(f"mainImage_{field}_invalid")
        if not clean_text(main_image.get("alt")):
            warnings.append("mainImage_alt_required")

    og_image_url = payload.get("ogImageUrl")
    if og_image_url and (not _is_http_url(og_image_url) or len(str(og_image_url)) > 500):
        warnings.append("ogImageUrl_invalid")

    video = payload.get("video")
    if video is not None:
        if not isinstance(video, dict):
            warnings.append("video_must_be_object")
        else:
            if not _is_http_url(video.get("url")) or len(str(video.get("url") or "")) > 500:
                warnings.append("video_url_invalid")
            poster = video.get("poster")
            if poster and (not _is_http_url(poster) or len(str(poster)) > 500):
                warnings.append("video_poster_invalid")

    source_url = payload.get("sourceUrl")
    if source_url and (not _is_http_url(source_url) or len(str(source_url)) > 500):
        warnings.append("sourceUrl_invalid")

    source_name_len = _text_len(payload.get("sourceName"))
    if source_name_len > 180:
        warnings.append(f"sourceName_too_long:{source_name_len}")

    for field, max_len in (
        ("seoTitle", 255),
        ("ogTitle", 255),
        ("seoDescription", 320),
        ("ogDescription", 320),
    ):
        length = _text_len(payload.get(field))
        if length > max_len:
            warnings.append(f"{field}_too_long:{length}")

    tags = payload.get("tags") or []
    if not isinstance(tags, list):
        warnings.append("tags_must_be_list")
    else:
        if len(tags) > 20:
            warnings.append(f"too_many_tags:{len(tags)}")
        for tag in tags:
            tag_len = _text_len(tag)
            if tag_len == 0 or tag_len > 100:
                warnings.append(f"invalid_tag_length:{tag_len}")

    return warnings


def build_post_payload(
    noticia: dict,
    editorial: EditorialResult,
    media: MediaResult,
    *,
    published_at: str | None = None,
    is_breaking: bool = False,
    is_featured: bool = False,
    story_key: str = "",
    archive_context: list[dict] | None = None,
    official_sources: list[dict] | None = None,
) -> dict:
    from utils import editorial_intent as intent
    if noticia.get("editorialV1") and not intent.active(noticia):
        raise ValueError("Investigación privada sin ficha validada")
    if intent.active(noticia) and editorial.fallback_used:
        raise ValueError("Revisión requerida antes de enviar la nota")
    if not media.main_image:
        raise ValueError("mainImage is required")
    if not editorial.content_html:
        raise ValueError("contentHtml is required")

    category_slug = category_to_slug(classify(noticia))
    category_name = category_to_name(category_slug)
    source_url = clean_text(noticia.get("canonical_url") or noticia.get("url") or "")
    source_name = source_display_name(noticia)
    imported_at = utc_now_iso()
    # Pol\u00edtica editorial actual del CMS: el autor real es Fernando Nahim Mora
    # (ver lib/post-mutations.ts::resolveAuthor en el repo de la web). No se
    # manda authorName fijo por categor\u00eda ("Redacci\u00f3n Pol\u00edtica", etc.) \u2014 eso
    # se hab\u00eda reintroducido por error y el propio plan de contexto editorial
    # pide expl\u00edcitamente no reintroducirlo (ver docs/DECISIONS.md).

    metadata = {
        "externalId": external_id(noticia),
        "sourceSystem": clean_text(noticia.get("source") or "autopublicador_lavozriojana"),
        "sourceUrl": source_url,
        "sourceName": source_name,
        "scrapedPublishedDate": clean_text(noticia.get("fecha") or ""),
        "importedAt": imported_at,
        "focusKeyword": editorial.focus_keyword,
    }
    if archive_context:
        # "En contexto" en la web (Parte 38): antecedentes propios cuando no
        # hay una historia con timeline propio (ver storyKey más abajo).
        metadata["archiveContext"] = archive_context

    payload = {
        "title": editorial.title if intent.active(noticia) else editorial.title.upper(),
        "excerpt": editorial.excerpt,
        "contentHtml": editorial.content_html,
        "categorySlug": category_slug,
        "categoryName": category_name,
        "tags": editorial.tags,
        "sourceName": source_name,
        "sourceUrl": source_url,
        "mainImage": media.main_image,
        "video": {"url": media.video_url} if media.video_url else None,
        "ogImageUrl": media.og_image_url or media.main_image["url"],
        "seoTitle": editorial.seo_title,
        "seoDescription": editorial.meta_description,
        "ogTitle": editorial.social_title,
        "ogDescription": editorial.social_description,
        "status": "published",
        "publishedAt": published_at or utc_now_iso(),
        "metadata": metadata,
    }

    if os.getenv("IMPORT_V2_ENABLED", "false").lower() == "true":
        metadata["externalId"] = noticia.get("import_id") or (
            "feed:" + hashlib.sha256(source_url.encode()).hexdigest() if source_url else "")
        metadata["revision"] = noticia.get("revision", 1)
        metadata["reason"] = noticia.get("revision_reason", "initial")
    if intent.active(noticia):
        card = noticia["editorial_card"]
        if card["revision"] != noticia.get("revision") or card["articleId"] != noticia.get("import_id"):
            raise ValueError("Revisión web obsoleta")
        if noticia.get("editorialV1") or noticia.get("guide"):
            if os.getenv("IMPORT_V2_ENABLED") != "true" or not official_sources:
                raise ValueError("Los bloques requieren fuentes y contrato v2")
            for field in ("guide", "editorialV1"):
                if noticia.get(field):
                    metadata[field] = noticia[field]
        if noticia.get("editorialV1"):
            payload["status"] = "draft"
            payload.pop("publishedAt",None)
    if is_breaking:
        payload["isBreaking"] = True
    if is_featured:
        payload["isFeatured"] = True
        payload["editorialPriority"] = 100
    if story_key:
        payload["storyKey"] = story_key
    if official_sources:
        payload["sources"] = official_sources

    payload = _drop_empty(payload)
    warnings = validate_post_payload(payload)
    if warnings:
        raise ValueError("Payload invalido: " + ", ".join(warnings))
    return payload


def _webapp_config() -> tuple[str, str, int, int, float]:
    base_url = os.getenv("WEBAPP_BASE_URL", "").strip()
    # Acepta PRIVATE_API_KEY (nombre interno) o WEBAPP_API_KEY (nombre en .env)
    private_api_key = (
        os.getenv("PRIVATE_API_KEY", "").strip()
        or os.getenv("WEBAPP_API_KEY", "").strip()
    )
    timeout = int(os.getenv("WEBAPP_REQUEST_TIMEOUT", "30"))
    retries = int(os.getenv("WEBAPP_REQUEST_RETRIES", "3"))
    retry_sleep = float(os.getenv("WEBAPP_RETRY_SLEEP_SECONDS", "5"))
    return base_url, private_api_key, timeout, retries, retry_sleep


def post_payload_detailed(payload: dict) -> OperationResult:
    """Reservar el canal web antes del POST operativo cuando se activa la guarda."""
    import json
    from utils.queue_events import reserve_web, finish_web

    if os.getenv("IMPORT_V2_ENABLED", "false").lower() == "true":
        from .import_v2 import submit
        return submit(payload, _webapp_config()[0], requests.post)

    if (os.getenv("WEB_PUBLICATION_GUARD_ENABLED", "false").lower() != "true"
            or str(payload.get("status", "")).lower() != "published"):
        return _send_post(payload)
    metadata = payload.get("metadata") or {}
    basis = metadata.get("sourceUrl") or payload.get("sourceUrl") or metadata.get("externalId")
    if not basis:
        return OperationResult(StageStatus.FAILED, error_type="missing_import_identity")
    identity = hashlib.sha256(str(basis).encode()).hexdigest()
    projection = {k: payload.get(k) for k in ("title","excerpt","contentHtml","sources","categorySlug")}
    fingerprint = hashlib.sha256(json.dumps(projection, sort_keys=True).encode()).hexdigest()
    reservation = reserve_web(identity, fingerprint)
    if not reservation:
        return OperationResult(StageStatus.FAILED, error_type="cms_reconciliation_required")
    result = _send_post(payload)
    if result.error_type in ("configuration_error", "invalid_credential", "rate_limit"):
        finish_web(reservation, refused=True)
    else:
        result.details["reservation"] = reservation
    return result


def _send_post(payload: dict) -> OperationResult:
    base_url, private_api_key, timeout, retries, retry_sleep = _webapp_config()
    if not base_url or base_url == "PENDIENTE":
        logger.error("WEBAPP_BASE_URL no configurada")
        return OperationResult(StageStatus.FAILED, error_type="configuration_error", error_code="base_url_missing")
    if not private_api_key or private_api_key == "PENDIENTE":
        logger.error("PRIVATE_API_KEY no configurada, no se publica en WebApp")
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential", error_code="api_key_missing")

    endpoint = f"{base_url.rstrip('/')}/api/private/posts"
    headers = {
        "Content-Type": "application/json",
        "x-api-key": private_api_key,
    }

    retries = max(1, retries)
    last_result: OperationResult | None = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.post(endpoint, json=payload, headers=headers, timeout=timeout, allow_redirects=False)
            if response.status_code == 401:
                logger.error("WebApp devolvio 401: PRIVATE_API_KEY invalida")
                return OperationResult(
                    StageStatus.FAILED,
                    error_type="invalid_credential",
                    error_code=401,
                )

            if response.status_code in (200, 201):
                try:
                    data = response.json()
                except ValueError:
                    logger.error("WebApp sin JSON válido")
                    return OperationResult(
                        StageStatus.FAILED,
                        error_type="invalid_response",
                        error_code=response.status_code,
                    )
                if isinstance(data, dict) and data.get("ok") is True:
                    post_data = _response_post_data(data)
                    post_id = _response_value(post_data, "id", "postId", "post_id")
                    url = public_post_url(data, base_url)
                    if str(payload.get("status") or "").lower() == "published":
                        remote = str(post_data.get("status") or "").lower()
                        metadata = post_data.get("metadata")
                        actual = metadata.get("externalId") if isinstance(metadata, dict) else None
                        expected = (payload.get("metadata") or {}).get("externalId")
                        date = _parse_iso_datetime(post_data.get("publishedAt"))
                        if (remote != "published" or not date or date > datetime.now(timezone.utc)
                                or not post_id or not url or (expected and actual != expected)):
                            return OperationResult(StageStatus.FAILED, error_type="publication_mismatch")
                    logger.info("Publicado en WebApp: %s", payload.get("title", "")[:70])
                    return OperationResult(
                        StageStatus.SUCCESS,
                        external_id=post_id,
                        public_url=url,
                        response=data,
                    )
                logger.error("WebApp rechazó la operación")
                return OperationResult(
                    StageStatus.FAILED,
                    error_type="application_rejected",
                    error_code=response.status_code,
                    response=data if isinstance(data, dict) else None,
                )

            if response.status_code == 409:
                try:
                    data = response.json()
                except ValueError:
                    data = {}
                post_data = _response_post_data(data)
                post_id = _response_value(post_data, "id", "postId", "post_id")
                url = public_post_url(data, base_url)
                if post_id or url:
                    return OperationResult(StageStatus.FAILED, error_type="conflict_requires_review", error_code=409)
                logger.error("WebApp devolvio 409 sin ID/URL de la publicación existente")
                return OperationResult(
                    StageStatus.FAILED,
                    error_type="conflict_without_evidence",
                    error_code=409,
                    response=data if isinstance(data, dict) else None,
                )

            if response.status_code == 429:
                logger.warning("Rate limit WebApp HTTP 429 intento %s/%s", attempt, retries)
                try:
                    retry_after = max(0.0, float(response.headers.get("Retry-After", retry_sleep)))
                except (TypeError, ValueError):
                    retry_after = retry_sleep
                last_result = OperationResult(
                    StageStatus.DEGRADED,
                    error_type="rate_limit",
                    error_code=429,
                    retryable=True,
                    next_retry_at=time.time() + retry_after,
                )
                if attempt < retries:
                    time.sleep(retry_after)
                continue

            if response.status_code >= 500:
                return OperationResult(StageStatus.FAILED, error_type="server_error", error_code=response.status_code)
            return OperationResult(StageStatus.FAILED, error_type="request_rejected", error_code=response.status_code)
        except requests.RequestException as exc:
            return OperationResult(StageStatus.FAILED, error_type="network_error", error_code=type(exc).__name__)
    return last_result


def post_payload(payload: dict) -> dict | None:
    """Wrapper compatible con el contrato histórico."""
    result = post_payload_detailed(payload)
    if result.error_type == "invalid_credential":
        raise InvalidCredentialError("PRIVATE_API_KEY invalida")
    return result.response if result.ok else None


def _queue_key(noticia: dict) -> str:
    url = noticia.get("canonical_url") or noticia.get("url") or ""
    if url:
        return f"link:{url_hash(url)}"
    if noticia.get("web_queue_key"):
        return str(noticia["web_queue_key"])
    if noticia.get("meta_queue_key"):
        return str(noticia["meta_queue_key"])
    return f"item:{external_id(noticia)}"


def _item_queue_key(item: dict) -> str:
    for field in ("web_queue_key", "meta_queue_key", "dedup_key"):
        if item.get(field):
            return str(item[field])
    return _queue_key(item)


_DEDUP_KEY_FIELDS = ("web_queue_key", "meta_queue_key", "dedup_key", "canonical_url", "url")


def _history_timestamp(item: dict) -> int:
    for field in ("published_at_ts", "web_published_at_ts"):
        try:
            value = int(item.get(field) or 0)
        except (TypeError, ValueError):
            value = 0
        if value > 0:
            return value
    return 0


def _load_published_history() -> list[dict]:
    cutoff = int(time.time()) - WEB_DEDUP_HISTORY_DAYS * 86400

    def prune(history):
        return [
            item
            for item in history
            if isinstance(item, dict) and _history_timestamp(item) >= cutoff
        ]

    return update_json(
        PUBLISHED_HISTORY,
        prune,
        [],
        expected_type=list,
    )


def _filter_publish_duplicates(
    noticias: list[dict],
    published_history: list[dict],
) -> tuple[list[dict], int]:
    unique = []
    skipped = 0
    for noticia in noticias:
        reason = duplicate_reason(
            noticia,
            published_history,
            key_fields=_DEDUP_KEY_FIELDS,
        )
        if reason:
            skipped += 1
            logger.info(
                "WebApp: duplicado ya publicado (%s), se omite: %s",
                reason,
                noticia.get("titulo", "")[:70],
            )
            record_queue_event(
                stage="web",
                status="completed",
                reason=f"duplicate_published:{reason}",
                item=noticia,
            )
            continue

        reason = duplicate_reason(
            noticia,
            unique,
            key_fields=_DEDUP_KEY_FIELDS,
        )
        if reason:
            skipped += 1
            logger.info(
                "WebApp: duplicado pendiente (%s), se omite: %s",
                reason,
                noticia.get("titulo", "")[:70],
            )
            record_queue_event(
                stage="web",
                status="completed",
                reason=f"duplicate_pending:{reason}",
                item=noticia,
            )
            continue
        unique.append(noticia)
    return unique, skipped


def _history_item(noticia: dict, payload: dict, public_url: str) -> dict:
    parrafos = noticia.get("parrafos") or []
    first_paragraph = str(parrafos[0] or "").strip() if isinstance(parrafos, list) and parrafos else ""
    return _drop_empty({
        "web_queue_key": noticia.get("web_queue_key"),
        "meta_queue_key": noticia.get("meta_queue_key"),
        "dedup_key": noticia.get("dedup_key"),
        "titulo": payload.get("title") or noticia.get("titulo"),
        "titulo_original": noticia.get("titulo_original"),
        "titulo_original_scrapeado": noticia.get("titulo_original_scrapeado"),
        "excerpt": payload.get("excerpt") or first_paragraph,
        "source": noticia.get("source"),
        "canonical_url": noticia.get("canonical_url"),
        "url": noticia.get("url"),
        "web_url": public_url,
        "published_at_ts": int(time.time()),
        # El seguimiento (utils/story_updates.py) enlaza la publicación anterior.
        "event_update": noticia.get("event_update"),
    })


def _record_published_history(noticia: dict, payload: dict, public_url: str) -> None:
    item = _history_item(noticia, payload, public_url)

    def append(history):
        if not isinstance(history, list):
            raise ValueError("El historial web debe ser una lista")
        if not duplicate_reason(item, history, key_fields=_DEDUP_KEY_FIELDS):
            history.append(item)
        return history

    update_json(PUBLISHED_HISTORY, append, [], expected_type=list)


def _response_post_data(response_data: dict | None) -> dict:
    if not isinstance(response_data, dict):
        return {}
    data = response_data.get("data")
    if isinstance(data, dict):
        return data
    return response_data


def _response_value(data: dict, *names: str) -> str:
    for name in names:
        value = data.get(name)
        if value:
            return clean_text(value)
    for child_name in ("post", "article", "news", "noticia"):
        child = data.get(child_name)
        if isinstance(child, dict):
            value = _response_value(child, *names)
            if value:
                return value
    return ""


def public_post_url(response_data: dict | None, base_url: str) -> str:
    data = _response_post_data(response_data)
    direct_url = _response_value(
        data,
        "url",
        "publicUrl",
        "public_url",
        "link",
        "permalink",
        "permalinkUrl",
        "permalink_url",
    )
    if _is_http_url(direct_url):
        return direct_url

    slug = _response_value(data, "slug")
    if slug and base_url:
        return f"{base_url.rstrip('/')}/noticias/{slug.strip('/')}"
    return ""


def _web_editorial_snapshot(editorial) -> dict:
    """Versión editorial final de la web para reutilizar en redes sin otra llamada a IA."""
    key_points = [str(point).strip() for point in (getattr(editorial, "key_points", None) or []) if str(point).strip()]
    snapshot = {
        "title": str(getattr(editorial, "title", "") or "").strip(),
        "excerpt": str(getattr(editorial, "excerpt", "") or "").strip(),
        "lead": str(getattr(editorial, "lead", "") or "").strip(),
        "social_title": str(getattr(editorial, "social_title", "") or "").strip(),
        "social_description": str(getattr(editorial, "social_description", "") or "").strip(),
        "key_points": key_points[:4],
        # Fallback con el texto original (no el sexto intento seguro): redes
        # no lo reutilizan y vuelven al caption propio.
        "source_fallback": bool(
            getattr(editorial, "fallback_used", False)
            and not getattr(editorial, "final_attempt_used", False)
        ),
    }
    return {key: value for key, value in snapshot.items() if value}


def sync_meta_web_link(
    noticia: dict,
    response_data: dict | None,
    base_url: str,
    editorial=None,
) -> str:
    public_url = public_post_url(response_data, base_url)
    if not public_url:
        logger.warning("WebApp no devolvio URL/slug publico para sincronizar Meta")
        return ""

    data = _response_post_data(response_data)
    updates = {
        "web_url": public_url,
        "noticia_url": public_url,
        "web_published_at": utc_now_iso(),
    }
    slug = _response_value(data, "slug")
    post_id = _response_value(data, "id", "postId", "post_id")
    if slug:
        updates["web_slug"] = slug
    if post_id:
        updates["web_post_id"] = post_id
    from utils import editorial_intent as intent
    if editorial is not None:
        snapshot = _web_editorial_snapshot(editorial)
        if intent.active(noticia):
            proof = intent.version(noticia["editorial_card"])
            if (data.get("externalId") != proof["articleId"] or data.get("revision") != proof["revision"]
                    or data.get("status") != "PUBLISHED" or data.get("decision") != "approved"):
                return ""
            snapshot.update(proof=proof, validated=not editorial.fallback_used and not editorial.warnings)
        if snapshot:
            updates["web_editorial"] = snapshot

    key = _queue_key(noticia)
    updated_files = 0
    for path in (META_OUTPUT, SOCIAL_OUTPUT):
        changed = False

        def apply_updates(queue):
            nonlocal changed
            if not isinstance(queue, list):
                raise ValueError(f"{path} debe contener una lista")
            for item in queue:
                if isinstance(item, dict) and _item_queue_key(item) == key:
                    if intent.active(item) or intent.active(noticia):
                        if not (intent.active(item) and intent.active(noticia) and
                                intent.version(item["editorial_card"]) == intent.version(noticia["editorial_card"])):
                            continue
                    item.update(updates)
                    changed = True
            return queue

        update_json(path, apply_updates, [], expected_type=list)
        if changed:
            updated_files += 1

    logger.info("Link web sincronizado para Meta (%s archivos): %s", updated_files, public_url)
    return public_url


# Secciones de origen que por definición cubren La Rioja; el resto (política,
# sociedad, nacionales, farándula) necesita una localidad riojana en el texto
# para recibir contexto de organismos provinciales (LVR-BUG-0001).
RIOJAN_SOURCE_SECTIONS = {
    "tiempopopular_locales",
    "tiempopopular_policiales",
    "tiempopopular_interior",
    "nuevarioja_policiales",
    "nuevarioja_interior",
    # Fénix sólo deja pasar notas con vínculo riojano (main_fenix._discard).
    "fenix_locales",
    # Medios Rioja: sólo Locales/Departamentales con vínculo riojano (main_mediosrioja._discard).
    "mediosrioja_locales",
    "mediosrioja_interior",
    "judicial_mpf",
    "judicial_justicia",
}


def web_post_id_for(url: str) -> str:
    """ID del post del CMS para una URL publicada (la cola Meta guarda
    ``web_post_id`` junto a ``web_url``; el archivo editorial no siempre)."""
    if not url:
        return ""
    try:
        items = load_json(META_OUTPUT, [], expected_type=list)
    except JsonStateError:
        return ""
    for item in items:
        if isinstance(item, dict) and item.get("web_url") == url and item.get("web_post_id"):
            return str(item["web_post_id"])
    return ""


def _build_editorial_context_bundle(noticia: dict) -> dict | None:
    """Arma el EditorialContextBundle (Parte 34) antes de la redacción.

    Nunca bloquea la publicación: ``build_context_bundle`` ya degrada a
    ``NONE`` sola ante cualquier falla interna (Parte 60). Devuelve ``None``
    si no hay nada útil, para no ensuciar ``noticia`` sin necesidad.
    """
    try:
        paragraphs = get_original_paragraphs(noticia)
        excerpt = paragraphs[0] if paragraphs else ""
        bundle = build_context_bundle(
            article_id=external_id(noticia),
            title=str(noticia.get("titulo_original") or noticia.get("titulo") or ""),
            excerpt=excerpt,
            category=category_to_slug(classify(noticia)),
            published_at=utc_now_iso(),
            riojan_source=str(noticia.get("source") or "").strip().lower() in RIOJAN_SOURCE_SECTIONS,
            update_of_url=str((noticia.get("event_update") or {}).get("of_web_url") or ""),
        )
    except Exception:
        logger.exception("No se pudo construir el EditorialContextBundle; se publica sin contexto")
        return None

    previous_post = bundle.link_previous_post_id or web_post_id_for(bundle.link_previous_url)
    if previous_post and bundle.story_key:
        # La nota anterior pasa a la misma historia verificada, así la web arma
        # la cronología con las dos (best-effort: no frena la publicación).
        from pipeline.node_webapp.editorial_flags import _patch_post

        _patch_post(previous_post, {"storyKey": bundle.story_key})
    elif bundle.link_previous_url and bundle.story_key:
        logger.warning("No se encontró el post del CMS de la nota anterior: %s", bundle.link_previous_url)
    if bundle.context_depth == "NONE" and not bundle.story_key:
        return None
    return {
        "factual_basis_text": bundle.factual_basis_text,
        "prompt_fragment": bundle.to_prompt_fragment(),
        "story_key": bundle.story_key,
        "timeline": bundle.timeline,
        "related_articles": bundle.related_articles,
        "context_depth": bundle.context_depth,
        # "En contexto" en la web (Parte 38): sólo cuando NO hay timeline
        # (bundle.archive_context_entries() ya se anula sola si hay story_key).
        "archive_context": bundle.archive_context_entries(),
        # sources[] del CMS (Parte 62): sólo fuentes oficiales que realmente
        # aportaron un dato, nunca las consultadas sin resultado.
        "official_sources": bundle.official_sources_used(),
    }


def _record_archive_article(noticia: dict, payload: dict, public_url: str, *, story_key: str = "") -> None:
    """Ingesta en tiempo real del artículo publicado en el Archive Context
    Engine (Parte 6: "cómo llenar el archivo hacia adelante"). Best-effort:
    nunca puede romper una publicación ya confirmada."""
    try:
        ec_archive_index.upsert_article(
            ec_archive_index.ArchiveArticle(
                article_id=external_id(noticia),
                canonical_url=public_url,
                title=payload.get("title") or "",
                excerpt=payload.get("excerpt") or "",
                category=payload.get("categorySlug") or "",
                published_at=payload.get("publishedAt") or "",
                tags=list(payload.get("tags") or []),
                topic_key=str(noticia.get("topic_key") or ""),
                story_key=story_key,
                content_summary=payload.get("excerpt") or "",
                source_kind="own_archive",
            )
        )
    except Exception:
        logger.exception("No se pudo indexar el artículo publicado en el archivo; no afecta la publicación")


def publish_one_detailed(noticia: dict, *, featured_claimed: bool = False) -> dict:
    """
    Publica una noticia en la WebApp y devuelve el detalle completo del resultado.

    Retorna {"published", "featured", "public_url", "post_id", "response", "error"}.
    featured_claimed: True si ya se asignó isFeatured a otra nota en este lote;
                      evita múltiples featured por ciclo.
    """
    from pipeline.node_webapp.editorial_flags import (
        detect_breaking,
        detect_featured,
        reconcile_after_publish,
        resolve_post_id,
    )

    empty = {
        "published": False,
        "featured": False,
        "public_url": "",
        "post_id": "",
        "response": None,
        "error": None,
        "retryable": False,
        "terminal": False,
        "next_retry_at": None,
    }

    context_bundle = _build_editorial_context_bundle(noticia)
    noticia_for_editorial = (
        {**noticia, "_editorial_context_bundle": context_bundle} if context_bundle else noticia
    )
    editorial = prepare_editorial(noticia_for_editorial)
    fallback_decision = evaluate_web_fallback(
        noticia,
        editorial.fallback_used,
        final_attempt_used=getattr(editorial, "final_attempt_used", False),
    )
    if not fallback_decision.allowed or (noticia.get("editorial_card") and editorial.fallback_used):
        logger.error(
            "No se publica por política de fallback editorial: %s",
            fallback_decision.reason,
        )
        record_queue_event(
            stage="web",
            status="dead_letter",
            reason=fallback_decision.reason or "web_fallback_blocked",
            item=noticia,
            metadata={"fallback_policy": fallback_decision.to_dict()},
        )
        return {
            **empty,
            "error": fallback_decision.reason or "web_fallback_blocked",
            "terminal": True,
        }

    media = prepare_media(noticia, editorial.title)
    if not media.ok:
        logger.error("No se publica sin imagen principal publica verificada: %s", media.warnings)
        error = "media_not_ok:" + ",".join(media.warnings)
        record_queue_event(
            stage="web",
            status="dead_letter",
            reason=error,
            item=noticia,
        )
        return {**empty, "error": error, "terminal": True}

    category_slug = category_to_slug(classify(noticia))
    is_breaking = detect_breaking(editorial.title, category_slug)
    is_featured = (
        not featured_claimed
        and not is_breaking
        and detect_featured(category_slug, editorial.quality_score)
    )

    try:
        payload = build_post_payload(
            noticia, editorial, media,
            is_breaking=is_breaking,
            is_featured=is_featured,
            story_key=str((context_bundle or {}).get("story_key") or ""),
            archive_context=(context_bundle or {}).get("archive_context") or None,
            official_sources=(context_bundle or {}).get("official_sources") or None,
        )
    except ValueError as exc:
        logger.error("No se publica por payload invalido: %s", exc)
        error = f"invalid_payload:{exc}"
        record_queue_event(
            stage="web",
            status="dead_letter",
            reason=error,
            item=noticia,
        )
        return {**empty, "error": error, "terminal": True}

    logger.info(
        "Payload listo category=%s breaking=%s featured=%s score=%.2f tags=%s fallback=%s",
        payload.get("categorySlug"),
        is_breaking,
        is_featured,
        editorial.quality_score,
        payload.get("tags", []),
        editorial.fallback_used,
    )

    operation = post_payload_detailed(payload)
    if operation.error_type == "invalid_credential":
        raise InvalidCredentialError("PRIVATE_API_KEY invalida")
    if not operation.ok:
        record_queue_event(
            stage="web",
            status="degraded" if operation.retryable else "failed",
            reason=operation.error_type or "post_payload_failed",
            item=noticia,
            metadata={"error_type": operation.error_type},
        )
        return {
            **empty,
            "error": operation.error_type or "post_payload_failed",
            "next_retry_at": operation.next_retry_at,
            "retryable": operation.retryable,
            "terminal": not operation.retryable,
        }

    response_data = operation.response
    post_id = operation.external_id or resolve_post_id(response_data)
    base_url, *_ = _webapp_config()
    public_url = operation.public_url or public_post_url(response_data, base_url)
    if not post_id and not public_url:
        logger.error("WebApp confirmó ok pero no devolvió ID, URL ni slug verificable")
        record_queue_event(
            stage="web",
            status="failed",
            reason="missing_publication_evidence",
            item=noticia,
            metadata={"evidence": False},
        )
        return {
            **empty,
            "error": "missing_publication_evidence",
            "response": response_data,
            "terminal": True,
        }

    # Los flags anteriores se desactivan sólo después de confirmar el nuevo post.
    flag_errors: list[str] = []
    if post_id:
        flag_errors = reconcile_after_publish(
            post_id=post_id,
            is_breaking=is_breaking,
            is_featured=is_featured,
        )
        for flag_error in flag_errors:
            record_queue_event(
                stage="web",
                status="degraded",
                reason="editorial_flag_reconciliation_required",
                item=noticia,
                metadata={"detail": flag_error, "post_id": post_id},
            )
    else:
        active_flags = [
            name
            for name, active in (
                ("breaking", is_breaking),
                ("featured", is_featured),
            )
            if active
        ]
        if active_flags:
            flag_error = "missing_post_id_for_editorial_flags"
            flag_errors.append(flag_error)
            logger.warning(
                "WebApp no devolvió ID del post; los flags %s requieren conciliación",
                active_flags,
            )
            record_queue_event(
                stage="web",
                status="degraded",
                reason=flag_error,
                item=noticia,
                metadata={"active_flags": active_flags, "public_url": public_url},
            )

    synced_url = sync_meta_web_link(noticia, response_data, base_url, editorial)
    public_url = synced_url or public_url
    _record_published_history(noticia, payload, public_url)
    if (operation.details or {}).get("reservation"):
        from utils.queue_events import finish_web
        finish_web(operation.details["reservation"], post_id=post_id)
    _record_archive_article(
        noticia, payload, public_url, story_key=str((context_bundle or {}).get("story_key") or "")
    )
    degradation_reasons = list(flag_errors)
    if fallback_decision.degraded:
        degradation_reasons.append(
            fallback_decision.reason or "editorial_fallback_published"
        )
        record_queue_event(
            stage="web",
            status="degraded",
            reason=fallback_decision.reason or "editorial_fallback_published",
            item=noticia,
            metadata={
                "fallback_policy": fallback_decision.to_dict(),
                "attempt_count": getattr(editorial, "attempt_count", 0),
                "warnings": editorial.warnings,
                "post_id": post_id,
                "public_url": public_url,
            },
        )
    return {
        "published": True,
        "featured": is_featured,
        "public_url": public_url,
        "post_id": post_id,
        "response": response_data,
        "error": None,
        "retryable": False,
        "terminal": True,
        "next_retry_at": None,
        "degraded": bool(degradation_reasons),
        "degraded_reason": (
            "editorial_flag_reconciliation_required"
            if flag_errors
            else (fallback_decision.reason if fallback_decision.degraded else None)
        ),
    }


def publish_one(noticia: dict, *, featured_claimed: bool = False) -> tuple[bool, bool]:
    """
    Publica una noticia en la WebApp.

    Retorna (publicado, fue_featured).
    """
    result = publish_one_detailed(noticia, featured_claimed=featured_claimed)
    return result["published"], result["featured"]


def publish_pending() -> StageResult:
    started = time.monotonic()
    try:
        noticias = load_json(INPUT, [], expected_type=list)
    except JsonStateError as exc:
        logger.error("No se pudo leer la cola web: %s", exc)
        return StageResult(
            "web",
            StageStatus.FAILED,
            failed=1,
            duration_seconds=time.monotonic() - started,
            error_type="state_read_error",
            details={"message": str(exc)},
        )
    if not noticias:
        logger.info("Sin noticias pendientes para publicar en WebApp")
        return StageResult(
            "web",
            StageStatus.NO_WORK,
            duration_seconds=time.monotonic() - started,
        )

    original_snapshot = list(noticias)
    received_count = len(original_snapshot)
    published_history = _load_published_history()
    noticias, skipped_duplicates = _filter_publish_duplicates(noticias, published_history)
    if skipped_duplicates:
        logger.info("WebApp: %s duplicados descartados antes de publicar", skipped_duplicates)
    if not noticias:
        logger.info("Sin noticias pendientes para publicar en WebApp tras deduplicar")
        original_keys = {_item_queue_key(item) for item in original_snapshot}

        def remove_duplicates(current):
            return [
                item for item in current
                if _item_queue_key(item) not in original_keys
            ]

        update_json(INPUT, remove_duplicates, [], expected_type=list)
        return StageResult(
            "web",
            StageStatus.NO_WORK,
            received=received_count,
            duration_seconds=time.monotonic() - started,
            details={"duplicates": skipped_duplicates},
        )

    # Qué se publica ya lo decidió select_publish_batch.py (mismo lote que
    # Facebook e Instagram, ver docs/DECISIONS.md) — lo no seleccionado queda
    # en cola, elegible para un próximo lote.
    diferidas = [item for item in noticias if not item.get("selected_for_publish")]
    noticias = priority_interleave(
        [item for item in noticias if item.get("selected_for_publish")]
    )
    if diferidas:
        logger.info("WebApp: %s notas todavía sin seleccionar para un lote", len(diferidas))

    publicadas: list[dict] = []
    retenidas: list[dict] = []
    terminales: list[dict] = []
    stopped_for_auth = False
    stopped_for_rate_limit = False
    batch_error_type: str | None = None
    next_retry_at = None
    attempted = 0
    published_degraded = 0
    featured_claimed = False  # solo una nota isFeatured por lote

    for index, noticia in enumerate(noticias):
        try:
            detail = publish_one_detailed(
                noticia,
                featured_claimed=featured_claimed,
            )
            attempted += 1
            if detail["published"]:
                publicadas.append(noticia)
                if detail.get("degraded"):
                    published_degraded += 1
                    batch_error_type = detail.get("degraded_reason") or "published_degraded"
                if detail["featured"]:
                    featured_claimed = True
            else:
                batch_error_type = detail.get("error") or "publication_failed"
                next_retry_at = detail.get("next_retry_at") or next_retry_at
                if detail.get("terminal"):
                    terminales.append(noticia)
                else:
                    retenidas.append(noticia)
                if batch_error_type == "rate_limit":
                    stopped_for_rate_limit = True
                    retenidas.extend(noticias[index + 1 :])
                    break
        except InvalidCredentialError:
            attempted += 1
            stopped_for_auth = True
            batch_error_type = "invalid_credential"
            retenidas.append(noticia)
            retenidas.extend(noticias[index + 1 :])
            break
        except Exception as exc:
            attempted += 1
            logger.exception("Fallo inesperado publicando noticia: %s", exc)
            batch_error_type = "unexpected_error"
            retenidas.append(noticia)

    retenidas.extend(diferidas)
    logger.info(
        "WebApp: %s publicadas, %s pendientes, %s terminales",
        len(publicadas),
        len(retenidas),
        len(terminales),
    )
    if stopped_for_auth:
        logger.error("Lote detenido por credencial invalida; las noticias restantes quedan en cola")
    if stopped_for_rate_limit:
        logger.warning("Lote detenido por rate limit; las noticias restantes quedan en cola")
    remaining_keys = {_item_queue_key(item) for item in retenidas}
    original_keys = {_item_queue_key(item) for item in original_snapshot}

    def reconcile(current):
        remaining = [
            item
            for item in current
            if _item_queue_key(item) not in original_keys
            or _item_queue_key(item) in remaining_keys
        ]
        return priority_interleave(remaining)

    try:
        update_json(INPUT, reconcile, [], expected_type=list)
    except JsonStateError as exc:
        logger.error("No se pudo reconciliar la cola web: %s", exc)
        return StageResult(
            "web",
            StageStatus.FAILED,
            received=received_count,
            selected=len(noticias),
            processed=attempted,
            succeeded=len(publicadas),
            failed=max(1, attempted - len(publicadas)),
            deferred=len(diferidas),
            duration_seconds=time.monotonic() - started,
            error_type="state_write_error",
            details={"message": str(exc)},
        )

    failed_count = max(0, attempted - len(publicadas))
    unattempted = max(0, len(noticias) - attempted)
    result = result_from_counts(
        "web",
        received=received_count,
        selected=len(noticias),
        processed=attempted,
        succeeded=len(publicadas),
        failed=failed_count,
        deferred=len(diferidas) + unattempted,
        duration_seconds=time.monotonic() - started,
        error_type=batch_error_type,
        next_retry_at=next_retry_at,
        details={
            "duplicates": skipped_duplicates,
            "terminal": len(terminales),
            "published_degraded": published_degraded,
        },
    )
    if stopped_for_auth:
        result.status = StageStatus.FAILED
        result.error_type = "invalid_credential"
    elif stopped_for_rate_limit:
        result.status = StageStatus.DEGRADED
        result.error_type = "rate_limit"
    elif published_degraded:
        result.status = StageStatus.DEGRADED
        result.error_type = batch_error_type or "published_degraded"
    return result
