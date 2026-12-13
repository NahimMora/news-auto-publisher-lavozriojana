"""Cliente tipado de Instagram Graph API."""
from __future__ import annotations

import os
import tempfile
import time
import uuid
from urllib.parse import urlparse

import requests

from utils import gov_tags, ig_location, r2_storage
from utils.file_manager import JsonStateError, load_json, update_json
from utils.logging_setup import setup_logger
from utils.news_dedup import find_duplicate
from utils.operation_result import OperationResult
from utils.delivery_policy import channel_guard
from utils.paths import data_dir
from utils.same_event import original_published
from utils.social_caption import build_instagram_caption
from utils.stage_result import StageStatus
from utils.url_normalization import url_hash

logger = setup_logger("ig_client", "ig_client.log")

IG_STATE_PATH = str(data_dir() / "ig_posted.json")
IG_RATE_LIMIT_PATH = str(data_dir() / "ig_rate_limit.json")
GRAPH_API = os.getenv("META_GRAPH_API", "https://graph.facebook.com/v19.0").rstrip("/")

IG_ACCOUNT_ID = os.getenv("IG_ACCOUNT_ID", "")
IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN", "")
IG_RATE_LIMIT_BACKOFF_SECONDS = int(os.getenv("IG_RATE_LIMIT_BACKOFF_SECONDS", "10800"))
IG_VIDEO_PROCESSING_TIMEOUT_SECONDS = int(
    os.getenv("IG_VIDEO_PROCESSING_TIMEOUT_SECONDS", "300")
)
IG_VIDEO_PROCESSING_POLL_SECONDS = int(os.getenv("IG_VIDEO_PROCESSING_POLL_SECONDS", "10"))
PREMIUM_IG_CONTAINER_PROCESSING_TIMEOUT_SECONDS = int(
    os.getenv("PREMIUM_IG_CONTAINER_PROCESSING_TIMEOUT_SECONDS", "90")
)
PREMIUM_IG_CONTAINER_PROCESSING_POLL_SECONDS = int(
    os.getenv("PREMIUM_IG_CONTAINER_PROCESSING_POLL_SECONDS", "2")
)
IG_POSTED_DEDUP_THRESHOLD = float(
    os.getenv(
        "IG_POSTED_DEDUP_THRESHOLD",
        os.getenv("DEDUP_SIMILARITY_THRESHOLD", "0.5"),
    )
)
# 0 = sin ventana (comportamiento histórico: compara contra todo ig_posted.json).
IG_POSTED_DEDUP_WINDOW_HOURS = float(os.getenv("IG_POSTED_DEDUP_WINDOW_HOURS", "0"))


class IGRateLimitError(Exception):
    """Compatibilidad: indica backoff activo de Instagram."""


def _load_rate_limit() -> dict:
    return load_json(IG_RATE_LIMIT_PATH, {}, expected_type=dict)


def rate_limit_until() -> int:
    return int(_load_rate_limit().get("blocked_until", 0) or 0)


def is_rate_limited() -> bool:
    until = rate_limit_until()
    if time.time() < until:
        remaining = max(0, int(until - time.time()))
        logger.warning("IG rate limit activo: faltan %ss", remaining)
        return True
    return False


def _set_rate_limit_backoff(data: dict | None = None, status_code: int | None = None) -> int:
    blocked_until = int(time.time()) + IG_RATE_LIMIT_BACKOFF_SECONDS
    update_json(
        IG_RATE_LIMIT_PATH,
        lambda current: {
            **current,
            "blocked_until": max(
                int(current.get("blocked_until", 0) or 0),
                blocked_until,
            ),
            "set_at": int(time.time()),
        },
        {},
        expected_type=dict,
    )
    error = (data or {}).get("error") if isinstance((data or {}).get("error"), dict) else {}
    # code 9/2207042 = tope de 100 publicaciones por 24 h; 4/32/613 = límite de
    # llamadas de la app o de la cuenta (lecturas incluidas).
    logger.error(
        "IG rate limit detectado (http=%s code=%s subcode=%s); backoff hasta %s",
        status_code,
        error.get("code"),
        error.get("error_subcode"),
        blocked_until,
    )
    return blocked_until


def _is_rate_limit_error(data: dict, status_code: int | None = None) -> bool:
    error = data.get("error") if isinstance(data.get("error"), dict) else {}
    # code 9 / subcode 2207042: tope de publicaciones por 24 h de la cuenta.
    # Meta rechaza el media_publish (no publica), así que es límite, no un
    # outcome ambiguo: el ítem vuelve a pendiente y se respeta el backoff.
    return (
        status_code == 429
        or int(error.get("code") or 0) in {4, 9, 32, 613}
        or int(error.get("error_subcode") or 0) == 2207042
    )


def _is_credential_error(data: dict, status_code: int | None = None) -> bool:
    error = data.get("error") if isinstance(data.get("error"), dict) else {}
    return status_code == 401 or int(error.get("code") or 0) == 190


def _load_state() -> dict:
    return load_json(IG_STATE_PATH, {"posted": {}}, expected_type=dict)


def _mark_posted(dedup_key: str, noticia: dict, external_id: str) -> None:
    def mutate(state):
        record = {
            "posted_at": int(time.time()),
            "dedup_key": dedup_key,
            "external_id": external_id,
        }
        for field in (
            "titulo",
            "titulo_instagram",
            "texto_instagram",
            "url",
            "canonical_url",
            "meta_queue_key",
            "web_queue_key",
            "seccion",
            "source",
            "media_type",
            "gov_tags",
            # T01: motor/plantilla del render, sólo con GROWTH_METRICS_ENABLED.
            "growth_render",
        ):
            if noticia.get(field):
                record[field] = noticia[field]
        state.setdefault("posted", {})[dedup_key] = record
        return state

    update_json(IG_STATE_PATH, mutate, {"posted": {}}, expected_type=dict)


def _posted_records(state: dict) -> list[dict]:
    posted = state.get("posted", {})
    if not isinstance(posted, dict):
        return []
    records = []
    for key, value in posted.items():
        if isinstance(value, dict):
            item = dict(value)
            item.setdefault("dedup_key", key)
            records.append(item)
    return records


def _within_dedup_window(record: dict) -> bool:
    if IG_POSTED_DEDUP_WINDOW_HOURS <= 0:
        return True
    try:
        posted_at = float(record.get("posted_at"))
    except (TypeError, ValueError):
        # Sin fecha durable no se puede descartar: se sigue comparando.
        return True
    return posted_at >= time.time() - IG_POSTED_DEDUP_WINDOW_HOURS * 3600


def _posted_duplicate_reason(state: dict, noticia: dict) -> str | None:
    # La similitud de título sólo se compara dentro de la ventana: temas
    # recurrentes (cortes de luz, fechas deportivas) no son la misma noticia
    # semanas después. La coincidencia exacta por clave/URL no tiene ventana.
    match = find_duplicate(
        noticia,
        _posted_records(state),
        key_fields=(
            "dedup_key",
            "meta_queue_key",
            "web_queue_key",
            "canonical_url",
            "url",
        ),
        threshold=IG_POSTED_DEDUP_THRESHOLD,
        similarity_filter=_within_dedup_window,
    )
    if not match:
        return None
    reason, existing = match
    logger.info(
        "Duplicado de Instagram (%s): '%s' coincide con '%s' (posted_at=%s)",
        reason,
        str(noticia.get("titulo") or "")[:90],
        str(existing.get("titulo") or existing.get("titulo_instagram") or "")[:90],
        existing.get("posted_at"),
    )
    return reason


def _is_http_url(value: object) -> bool:
    parsed = urlparse(str(value or "").strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_video_item(noticia: dict) -> bool:
    return str(noticia.get("media_type") or "").lower() == "video" or bool(
        noticia.get("video_url")
    )


def _video_url(noticia: dict) -> str:
    for field in ("video_url", "direct_video_url", "mp4_url"):
        value = str(noticia.get(field) or "").strip()
        if _is_http_url(value):
            return value
    return ""


def _build_caption(noticia: dict) -> str:
    caption = build_instagram_caption(noticia)
    tags = noticia.get("gov_tags") or []
    if not tags:
        return caption
    # Menciones sólo en Instagram: Facebook arma su texto sin ellas.
    line = gov_tags.caption_line(tags)
    return f"{caption[: 2200 - len(line) - 2]}\n\n{line}"


def _gov_tags_for(noticia: dict, state: dict | None = None) -> list[str]:
    """Etiquetas del Gobierno para la nota (ver ``utils/gov_tags.py``)."""
    if not gov_tags.enabled():
        return []
    try:
        state = state if state is not None else _load_state()
    except JsonStateError:
        return []  # sin poder contar el tope diario, no se etiqueta
    used = gov_tags.tags_used_last_24h(_posted_records(state))
    tags = gov_tags.select_tags(noticia, used_last_24h=used)
    if tags:
        logger.info("Etiquetas del Gobierno: %s", gov_tags.caption_line(tags))
    return tags


def _create_container_with_extras(payload: dict, extras: dict) -> tuple[OperationResult, dict]:
    """Crea el contenedor con etiquetas/ubicación; si Meta rechaza el pedido
    (cuenta que no se puede etiquetar, ubicación inválida) reintenta una vez
    sin ellas. Es seguro: un contenedor rechazado no se publicó."""
    if not extras:
        return _create_container(payload), {}
    created = _create_container({**payload, **extras})
    if created.ok or created.error_type != "request_rejected":
        return created, extras if created.ok else {}
    error = (created.response or {}).get("error") or {}
    logger.warning(
        "Meta rechazó etiquetas/ubicación (code=%s subcode=%s %s); se publica sin ellas",
        error.get("code"),
        error.get("error_subcode"),
        sorted(extras),
    )
    return _create_container(payload), {}


def _safe_json(response) -> dict:
    try:
        data = response.json()
    except (TypeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _error_result(response, *, outcome: str = "not_published") -> OperationResult:
    data = _safe_json(response)
    if _is_credential_error(data, response.status_code):
        return OperationResult(
            StageStatus.FAILED,
            error_type="invalid_credential",
            error_code=response.status_code,
            response=data or None,
        )
    if _is_rate_limit_error(data, response.status_code):
        until = _set_rate_limit_backoff(data, response.status_code)
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="rate_limit",
            error_code=response.status_code,
            retryable=True,
            next_retry_at=until,
            response=data or None,
        )
    if response.status_code >= 500:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="server_error",
            error_code=response.status_code,
            retryable=True,
            response=data or None,
            details={"publication_outcome": outcome},
        )
    return OperationResult(
        StageStatus.FAILED,
        error_type="request_rejected" if data else "invalid_response",
        error_code=response.status_code,
        response=data or None,
        details={"publication_outcome": outcome},
    )


def _wait_video_container(container_id: str) -> OperationResult:
    deadline = time.time() + IG_VIDEO_PROCESSING_TIMEOUT_SECONDS
    while time.time() < deadline:
        try:
            response = requests.get(
                f"{GRAPH_API}/{container_id}",
                params={
                    "fields": "status_code,status",
                    "access_token": IG_ACCESS_TOKEN,
                },
                timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30")),
            )
        except requests.RequestException as exc:
            logger.warning("Error consultando procesamiento de Reel: %s", exc)
            time.sleep(IG_VIDEO_PROCESSING_POLL_SECONDS)
            continue
        data = _safe_json(response)
        if _is_rate_limit_error(data, response.status_code):
            until = _set_rate_limit_backoff(data, response.status_code)
            return OperationResult(
                StageStatus.DEGRADED,
                error_type="rate_limit",
                retryable=True,
                next_retry_at=until,
            )
        if _is_credential_error(data, response.status_code):
            return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
        status = str(data.get("status_code") or "").upper()
        if status in {"FINISHED", "PUBLISHED"}:
            return OperationResult(StageStatus.SUCCESS, external_id=container_id)
        if status == "ERROR":
            return OperationResult(
                StageStatus.FAILED,
                error_type="media_processing_error",
                response=data,
            )
        time.sleep(IG_VIDEO_PROCESSING_POLL_SECONDS)
    return OperationResult(
        StageStatus.DEGRADED,
        error_type="media_processing_timeout",
        retryable=True,
        details={"container_id": container_id, "publication_outcome": "not_published"},
    )


def _publish_container(container_id: str) -> OperationResult:
    try:
        response = requests.post(
            f"{GRAPH_API}/{IG_ACCOUNT_ID}/media_publish",
            data={"creation_id": container_id, "access_token": IG_ACCESS_TOKEN},
            timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30")),
        )
    except requests.RequestException as exc:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="network_error",
            error_code=type(exc).__name__,
            retryable=True,
            details={
                "container_id": container_id,
                "publication_outcome": "unknown",
            },
        )
    data = _safe_json(response)
    external_id = str(data.get("id") or "")
    if response.status_code in {200, 201} and external_id:
        return OperationResult(
            StageStatus.SUCCESS,
            external_id=external_id,
            response=data,
        )
    return _error_result(response, outcome="unknown")


def _create_container(payload: dict) -> OperationResult:
    try:
        response = requests.post(
            f"{GRAPH_API}/{IG_ACCOUNT_ID}/media",
            data=payload,
            timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "60")),
        )
    except requests.RequestException as exc:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="network_error",
            error_code=type(exc).__name__,
            retryable=True,
            details={"publication_outcome": "not_published"},
        )
    data = _safe_json(response)
    container_id = str(data.get("id") or "")
    if response.status_code in {200, 201} and container_id:
        return OperationResult(
            StageStatus.SUCCESS,
            external_id=container_id,
            response=data,
        )
    return _error_result(response)


def _prepare_image(noticia: dict) -> tuple[OperationResult, str, str | None]:
    original_url = str(noticia.get("imagen_url") or "").strip()
    if not r2_storage.is_configured():
        allow_original = str(
            os.getenv("IG_ALLOW_ORIGINAL_IMAGE_FALLBACK", "false")
        ).lower() in {"1", "true", "yes", "si", "sí"}
        if not allow_original:
            return (
                OperationResult(
                    StageStatus.FAILED,
                    error_type="missing_r2_configuration",
                    details={"fallback_allowed": False},
                ),
                "",
                None,
            )
        if not _is_http_url(original_url):
            return OperationResult(StageStatus.FAILED, error_type="missing_public_image"), "", None
        return (
            OperationResult(
                StageStatus.SUCCESS,
                public_url=original_url,
                details={"image_source": "original", "fallback_used": True},
            ),
            original_url,
            None,
        )

    tmp_path = ""
    step = "render"
    try:
        from layout.image_generator import generate_instagram_with_engine

        # Localidad/bajada diferidas por LOCALITY_DECK_LAZY_ENABLED: se piden
        # recién acá, sólo para notas que efectivamente renderizan la card.
        try:
            from openIA.caption_generator import ensure_locality_and_deck

            ensure_locality_and_deck(noticia)
        except Exception as exc:
            logger.warning("Localidad/bajada diferidas no disponibles (%s); card sin bajada", type(exc).__name__)

        local_image = str(noticia.get("imagen") or noticia.get("imagen_optimizada") or "")
        if local_image and os.path.isfile(local_image):
            from PIL import Image

            with Image.open(local_image) as source:
                jpeg_bytes, _engine_used = generate_instagram_with_engine(
                    noticia, preloaded_img=source.convert("RGBA"),
                )
        else:
            jpeg_bytes, _engine_used = generate_instagram_with_engine(noticia)
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as handle:
            tmp_path = handle.name
            handle.write(jpeg_bytes)
        step = "r2"
        public_url, key = r2_storage.upload_temp(tmp_path, ttl_hint="ig")
        return (
            OperationResult(
                StageStatus.SUCCESS,
                public_url=public_url,
                details={"image_source": "r2", "fallback_used": False},
            ),
            public_url,
            key,
        )
    except Exception as exc:
        # Antes todo se informaba como falla de R2 aunque fallara el render.
        error_type = "r2_upload_error" if step == "r2" else "image_render_error"
        logger.error(
            "Imagen de Instagram no disponible (%s): %s: %s",
            "falló la subida a R2" if step == "r2" else "falló el render de la placa",
            type(exc).__name__,
            str(exc)[:300],
        )
        allow = str(os.getenv("IG_ALLOW_ORIGINAL_IMAGE_FALLBACK", "false")).lower() in {
            "1", "true", "yes", "si", "sí",
        }
        if allow and _is_http_url(original_url):
            logger.warning(
                "Imagen propia no disponible (%s); fallback original habilitado explícitamente",
                type(exc).__name__,
            )
            return (
                OperationResult(
                    StageStatus.SUCCESS,
                    public_url=original_url,
                    details={
                        "image_source": "original",
                        "fallback_used": True,
                        "fallback_reason": "r2_error" if step == "r2" else "render_error",
                    },
                ),
                original_url,
                None,
            )
        return (
            OperationResult(
                StageStatus.FAILED,
                error_type=error_type,
                details={"fallback_allowed": allow},
            ),
            "",
            None,
        )
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except FileNotFoundError:
                pass


@channel_guard("instagram")
def post_to_instagram_detailed(noticia: dict) -> OperationResult:
    if not IG_ACCOUNT_ID or IG_ACCOUNT_ID == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="missing_configuration")
    if not IG_ACCESS_TOKEN or IG_ACCESS_TOKEN == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
    try:
        until = rate_limit_until()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    if time.time() < until:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="rate_limit",
            retryable=True,
            next_retry_at=until,
        )
    try:
        state = _load_state()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")

    dedup_key = str(
        noticia.get("dedup_key")
        or f"link:{url_hash(noticia.get('canonical_url') or noticia.get('url', ''))}"
    )
    existing = state.get("posted", {}).get(dedup_key)
    if existing is not None:
        external_id = str(existing.get("external_id") or "") if isinstance(existing, dict) else ""
        return OperationResult(
            StageStatus.SUCCESS,
            external_id=external_id,
            deduplicated=True,
        )
    duplicate = _posted_duplicate_reason(state, noticia)
    if duplicate:
        logger.warning("Instagram omitido por publicación similar previa: %s", duplicate)
        return OperationResult(
            StageStatus.SUCCESS,
            deduplicated=True,
            details={"duplicate_reason": duplicate},
        )

    if original_published(noticia, "instagram"):
        noticia = {**noticia, "show_update": True}
    tags = _gov_tags_for(noticia, state)
    if tags:
        noticia = {**noticia, "gov_tags": tags}

    r2_key: str | None = None
    image_details: dict = {}
    if _is_video_item(noticia):
        video_url = _video_url(noticia)
        if not video_url:
            return OperationResult(StageStatus.FAILED, error_type="invalid_video_url")
        payload = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": _build_caption(noticia),
            "access_token": IG_ACCESS_TOKEN,
        }
        if str(noticia.get("share_to_feed", True)).lower() not in {
            "0", "false", "no", "off",
        }:
            payload["share_to_feed"] = "true"
        cover_url = str(noticia.get("cover_url") or noticia.get("imagen_url") or "").strip()
        if _is_http_url(cover_url):
            payload["cover_url"] = cover_url
        extras = {"user_tags": gov_tags.reel_user_tags(tags)} if tags else {}
    else:
        prepared, image_url, r2_key = _prepare_image(noticia)
        if not prepared.ok:
            return prepared
        image_details = prepared.details
        payload = {
            "image_url": image_url,
            "caption": _build_caption(noticia),
            "access_token": IG_ACCESS_TOKEN,
        }
        extras = {"user_tags": gov_tags.image_user_tags(tags)} if tags else {}
    # La localidad puede completarse recién al preparar la imagen.
    location_id = ig_location.location_id_for(noticia)
    if location_id:
        extras["location_id"] = location_id

    created, applied = _create_container_with_extras(payload, extras)
    if not created.ok:
        if r2_key:
            r2_storage.delete(r2_key)
        return created
    container_id = created.external_id

    # Una vez creado el contenedor, Instagram ya descargó la imagen.
    if r2_key:
        r2_storage.delete(r2_key)
    if _is_video_item(noticia):
        ready = _wait_video_container(container_id)
        if not ready.ok:
            return ready
    else:
        delay = float(os.getenv("IG_IMAGE_CONTAINER_WAIT_SECONDS", "5"))
        if delay > 0:
            time.sleep(delay)

    published = _publish_container(container_id)
    if not published.ok:
        return published
    try:
        _mark_posted(dedup_key, noticia, published.external_id)
    except JsonStateError as exc:
        logger.error("Instagram publicó pero no se persistió la evidencia: %s", exc)
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="published_state_write_error",
            external_id=published.external_id,
            response=published.response,
            details={"publication_outcome": "confirmed", "container_id": container_id},
        )
    published.details.update(image_details)
    published.details.update({"gov_tags": tags, "user_tags_applied": "user_tags" in applied, "location_id": applied.get("location_id", "")})
    logger.info("Publicado en Instagram: %s", str(noticia.get("titulo") or "")[:70])
    return published


def post_to_instagram(noticia: dict) -> bool:
    """Wrapper booleano histórico; mantiene IGRateLimitError para callers antiguos."""
    result = post_to_instagram_detailed(noticia)
    if result.error_type == "rate_limit":
        raise IGRateLimitError("IG en período de backoff por rate limit")
    return result.ok


# ── Reel independiente de paparazzi (video solo, sin carrusel) ────────────
# Publica un video ya hosteado en R2 como Reel. A diferencia de
# post_to_instagram_detailed, no hace dedup propio ni chequea publicaciones
# similares previas: el llamador (utils/paparazzi_reels.py) es dueño de la
# idempotencia con su propio estado, a propósito, porque esta publicación es
# intencionalmente una segunda publicación de la misma nota (distinto
# formato) y no debe chocar con el dedup del carrusel/post estándar.


@channel_guard("instagram")
def post_reel_video_to_instagram(item: dict) -> OperationResult:
    if not IG_ACCOUNT_ID or IG_ACCOUNT_ID == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="missing_configuration")
    if not IG_ACCESS_TOKEN or IG_ACCESS_TOKEN == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
    try:
        until = rate_limit_until()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    if time.time() < until:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="rate_limit",
            retryable=True,
            next_retry_at=until,
        )

    video_url = _video_url(item)
    if not video_url:
        return OperationResult(StageStatus.FAILED, error_type="invalid_video_url")
    tags = _gov_tags_for(item)
    if tags:
        item = {**item, "gov_tags": tags}
    payload = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": _build_caption(item),
        "access_token": IG_ACCESS_TOKEN,
    }
    if str(item.get("share_to_feed", True)).lower() not in {"0", "false", "no", "off"}:
        payload["share_to_feed"] = "true"
    # cover_url tiene prioridad sobre thumb_offset si ambos están presentes
    # (ver docs de Meta) — por eso sólo cae a la foto original de la noticia
    # cuando no hay un offset de frame del video explícito.
    cover_url = str(item.get("cover_url") or "").strip()
    thumb_offset_ms = item.get("thumb_offset_ms")
    if _is_http_url(cover_url):
        payload["cover_url"] = cover_url
    elif thumb_offset_ms is not None:
        payload["thumb_offset"] = str(int(thumb_offset_ms))
    else:
        fallback_cover = str(item.get("imagen_url") or "").strip()
        if _is_http_url(fallback_cover):
            payload["cover_url"] = fallback_cover

    extras = {"user_tags": gov_tags.reel_user_tags(tags)} if tags else {}
    location_id = ig_location.location_id_for(item)
    if location_id:
        extras["location_id"] = location_id
    created, applied = _create_container_with_extras(payload, extras)
    if not created.ok:
        return created
    ready = _wait_video_container(created.external_id)
    if not ready.ok:
        return ready
    published = _publish_container(created.external_id)
    if published.ok:
        published.details.update({"gov_tags": tags, "user_tags_applied": "user_tags" in applied, "location_id": applied.get("location_id", "")})
        logger.info(
            "Reel de paparazzi publicado en Instagram: %s",
            str(item.get("titulo_reel") or item.get("titulo") or "")[:70],
        )
    return published


# ── Carrusel premium (Fase 3): flujo social-only, dedup y cola propias ────
# Reutiliza el mismo backoff de rate limit (misma cuenta de Meta), pero un
# estado de publicados independiente de ``ig_posted.json`` para no mezclar
# el dedup del lote automático con el de publicaciones premium manuales.
PREMIUM_IG_STATE_PATH = str(data_dir() / "premium_ig_posted.json")
PREMIUM_CAROUSEL_MIN_SLIDES = 2
PREMIUM_CAROUSEL_MAX_SLIDES = 10


def _premium_failure_context(
    result: OperationResult,
    *,
    stage: str,
    container_index: int | None = None,
    label: str = "premium",
) -> OperationResult:
    """Agrega contexto seguro y logueable a un fallo del carrusel."""
    if result.ok:
        return result
    result.details.setdefault("stage", stage)
    if container_index is not None:
        result.details.setdefault("container_index", container_index)
    # message/fbtrace_id de Graph no traen secretos y son lo único que explica
    # un rechazo (relación de aspecto, descarga fallida, etc.).
    error = (result.response or {}).get("error") if isinstance(result.response, dict) else None
    error = error if isinstance(error, dict) else {}
    logger.error(
        "Carrusel %s de Instagram rechazado stage=%s item=%s metadata=%s message=%r fbtrace_id=%s",
        label,
        stage,
        container_index if container_index is not None else "-",
        result.failure_metadata(),
        str(error.get("error_user_msg") or error.get("message") or "")[:200],
        str(error.get("fbtrace_id") or "-")[:40],
    )
    return result


def _wait_premium_container(
    container_id: str,
    *,
    stage: str,
    container_index: int | None = None,
    label: str = "premium",
) -> OperationResult:
    """Espera que Meta termine de procesar un contenedor del carrusel."""
    timeout_seconds = max(1, PREMIUM_IG_CONTAINER_PROCESSING_TIMEOUT_SECONDS)
    poll_seconds = max(1, PREMIUM_IG_CONTAINER_PROCESSING_POLL_SECONDS)
    deadline = time.time() + timeout_seconds
    last_network_error = ""

    while time.time() < deadline:
        try:
            response = requests.get(
                f"{GRAPH_API}/{container_id}",
                params={
                    "fields": "status_code,status",
                    "access_token": IG_ACCESS_TOKEN,
                },
                timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30")),
            )
        except requests.RequestException as exc:
            last_network_error = type(exc).__name__
            time.sleep(poll_seconds)
            continue

        data = _safe_json(response)
        if response.status_code not in {200, 201}:
            return _premium_failure_context(
                _error_result(response, outcome="not_published"),
                stage=stage,
                container_index=container_index,
                label=label,
            )
        status = str(data.get("status_code") or "").upper()
        if status in {"FINISHED", "PUBLISHED"}:
            return OperationResult(
                StageStatus.SUCCESS,
                external_id=container_id,
                response=data,
                details={"stage": stage, "container_index": container_index},
            )
        if status in {"ERROR", "EXPIRED"}:
            return _premium_failure_context(
                OperationResult(
                    StageStatus.FAILED,
                    error_type="media_processing_error",
                    response=data,
                    details={
                        "publication_outcome": "not_published",
                        "container_status": status,
                    },
                ),
                stage=stage,
                container_index=container_index,
                label=label,
            )
        time.sleep(poll_seconds)

    return _premium_failure_context(
        OperationResult(
            StageStatus.DEGRADED,
            error_type="media_processing_timeout",
            error_code=last_network_error or None,
            retryable=True,
            details={"publication_outcome": "not_published"},
        ),
        stage=stage,
        container_index=container_index,
        label=label,
    )


def _load_premium_state() -> dict:
    return load_json(PREMIUM_IG_STATE_PATH, {"posted": {}}, expected_type=dict)


def _mark_premium_posted(dedup_key: str, package: dict, external_id: str) -> None:
    def mutate(state):
        state.setdefault("posted", {})[dedup_key] = {
            "posted_at": int(time.time()),
            "dedup_key": dedup_key,
            "external_id": external_id,
            "package_id": package.get("id"),
            "titulo": package.get("title"),
        }
        return state

    update_json(PREMIUM_IG_STATE_PATH, mutate, {"posted": {}}, expected_type=dict)


def premium_dedup_key(package: dict) -> str:
    explicit = str(package.get("premium_dedup_key") or "").strip()
    if explicit:
        return explicit
    basis = str(package.get("id") or package.get("title") or "")
    return f"premium:{url_hash(basis) if basis else uuid.uuid4().hex}"


def premium_carousel_already_posted(package: dict) -> str | None:
    """Devuelve el external_id ya publicado para este paquete, si existe."""
    try:
        state = _load_premium_state()
    except JsonStateError:
        return None
    record = state.get("posted", {}).get(premium_dedup_key(package))
    if isinstance(record, dict):
        return str(record.get("external_id") or "") or None
    return None


@channel_guard("instagram")
def post_premium_carousel_to_instagram(package: dict, slide_images: list[bytes]) -> OperationResult:
    """Publica un carrusel premium social-only (sin artículo web, sin CMS).

    ``slide_images`` son los bytes ya renderizados de cada slide (mismo
    renderer que el preview del Estudio Premium), en el orden final.
    """
    if not IG_ACCOUNT_ID or IG_ACCOUNT_ID == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="missing_configuration")
    if not IG_ACCESS_TOKEN or IG_ACCESS_TOKEN == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
    count = len(slide_images)
    if not (PREMIUM_CAROUSEL_MIN_SLIDES <= count <= PREMIUM_CAROUSEL_MAX_SLIDES):
        return OperationResult(
            StageStatus.FAILED,
            error_type="invalid_slide_count",
            details={"count": count},
        )

    try:
        until = rate_limit_until()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    if time.time() < until:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="rate_limit",
            retryable=True,
            next_retry_at=until,
        )

    dedup_key = premium_dedup_key(package)
    try:
        state = _load_premium_state()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    existing = state.get("posted", {}).get(dedup_key)
    if existing is not None:
        return OperationResult(
            StageStatus.SUCCESS,
            external_id=str(existing.get("external_id") or ""),
            deduplicated=True,
        )

    uploaded: list[tuple[str, str]] = []
    try:
        for image_bytes in slide_images:
            tmp_path = ""
            try:
                with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as handle:
                    tmp_path = handle.name
                    handle.write(image_bytes)
                public_url, key = r2_storage.upload_temp(tmp_path, ttl_hint="ig")
                uploaded.append((public_url, key))
            finally:
                if tmp_path:
                    try:
                        os.unlink(tmp_path)
                    except FileNotFoundError:
                        pass
    except Exception as exc:
        for _, key in uploaded:
            r2_storage.delete(key)
        return OperationResult(
            StageStatus.FAILED,
            error_type="r2_upload_error",
            details={"message": type(exc).__name__},
        )

    child_ids: list[str] = []
    for container_index, (public_url, _) in enumerate(uploaded, start=1):
        created = _create_container(
            {
                "image_url": public_url,
                "is_carousel_item": "true",
                "access_token": IG_ACCESS_TOKEN,
            }
        )
        if not created.ok:
            for _, key in uploaded:
                r2_storage.delete(key)
            return _premium_failure_context(
                created,
                stage="carousel_child_create",
                container_index=container_index,
            )
        ready = _wait_premium_container(
            created.external_id,
            stage="carousel_child_processing",
            container_index=container_index,
        )
        if not ready.ok:
            for _, key in uploaded:
                r2_storage.delete(key)
            return ready
        child_ids.append(created.external_id)

    # FINISHED confirma que Instagram descargó y procesó cada imagen.
    for _, key in uploaded:
        r2_storage.delete(key)

    parent = _create_container(
        {
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": str(package.get("caption") or ""),
            "access_token": IG_ACCESS_TOKEN,
        }
    )
    if not parent.ok:
        return _premium_failure_context(parent, stage="carousel_parent_create")

    parent_ready = _wait_premium_container(
        parent.external_id,
        stage="carousel_parent_processing",
    )
    if not parent_ready.ok:
        return parent_ready

    published = _publish_container(parent.external_id)
    if not published.ok:
        return _premium_failure_context(published, stage="carousel_publish")
    try:
        _mark_premium_posted(dedup_key, package, published.external_id)
    except JsonStateError as exc:
        logger.error("Carrusel premium publicado pero no se persistió la evidencia: %s", exc)
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="published_state_write_error",
            external_id=published.external_id,
            details={"publication_outcome": "confirmed", "container_id": parent.external_id},
        )
    logger.info("Carrusel premium publicado en Instagram: %s", str(package.get("title") or "")[:70])
    return published


# ── Carrusel paparazzi (fuente automática, imagen+video) ──────────────────
# A diferencia del carrusel premium (manual, social-only, estado propio), las
# notas de paparazzi.com.ar SÍ pasan por la cola social estándar
# (utils/social_queue.py) igual que el resto de fuentes automáticas — por eso
# reutiliza el mismo estado ig_posted.json y el mismo dedup que
# post_to_instagram_detailed en vez de PREMIUM_IG_STATE_PATH.


@channel_guard("instagram")
def post_paparazzi_carousel_to_instagram(noticia: dict) -> OperationResult:
    """Publica una nota de paparazzi.com.ar.

    Si hay un video fuente utilizable (recortado y editado por
    ``utils.video_renderer.render_paparazzi_clips`` — nunca la entrevista
    completa sin recortar), publica un carrusel: portada + 1 o 2 slides de
    video (hasta 120s reales del video fuente, divididos en partes de máximo
    60s cada una — límite de Instagram para video en hijos de carrusel). Si
    no hay video, o el recorte falla, cae al post estándar de imagen sola
    (``post_to_instagram_detailed``), nunca fuerza un carrusel.
    """
    if not IG_ACCOUNT_ID or IG_ACCOUNT_ID == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="missing_configuration")
    if not IG_ACCESS_TOKEN or IG_ACCESS_TOKEN == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
    try:
        until = rate_limit_until()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    if time.time() < until:
        return OperationResult(
            StageStatus.DEGRADED,
            error_type="rate_limit",
            retryable=True,
            next_retry_at=until,
        )
    try:
        state = _load_state()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")

    dedup_key = str(
        noticia.get("dedup_key")
        or f"link:{url_hash(noticia.get('canonical_url') or noticia.get('url', ''))}"
    )
    existing = state.get("posted", {}).get(dedup_key)
    if existing is not None:
        external_id = str(existing.get("external_id") or "") if isinstance(existing, dict) else ""
        return OperationResult(StageStatus.SUCCESS, external_id=external_id, deduplicated=True)
    duplicate = _posted_duplicate_reason(state, noticia)
    if duplicate:
        logger.warning("Instagram (paparazzi) omitido por publicación similar previa: %s", duplicate)
        return OperationResult(
            StageStatus.SUCCESS,
            deduplicated=True,
            details={"duplicate_reason": duplicate},
        )

    def _as_image_only() -> OperationResult:
        image_only = {
            key: value
            for key, value in noticia.items()
            if key not in ("video_url", "video_duration_seconds", "media_type")
        }
        return post_to_instagram_detailed(image_only)

    if not noticia.get("video_url"):
        return _as_image_only()

    from utils.video_renderer import render_paparazzi_clips

    clip_paths, clip_info = render_paparazzi_clips(noticia)
    if not clip_paths:
        logger.info(
            "Sin clip de video utilizable para paparazzi (%s); publicando solo imagen",
            clip_info.get("error_type"),
        )
        return _as_image_only()

    r2_image_key: str | None = None
    r2_video_keys: list[str] = []
    try:
        prepared, image_url, r2_image_key = _prepare_image(noticia)
        if not prepared.ok:
            return prepared

        video_urls: list[str] = []
        try:
            for clip_path in clip_paths:
                video_url, r2_video_key = r2_storage.upload_temp(clip_path, ttl_hint="ig")
                video_urls.append(video_url)
                r2_video_keys.append(r2_video_key)
        except RuntimeError as exc:
            return OperationResult(
                StageStatus.FAILED,
                error_type="r2_upload_error",
                details={"message": str(exc)},
            )

        img_child = _create_container(
            {"image_url": image_url, "is_carousel_item": "true", "access_token": IG_ACCESS_TOKEN}
        )
        if not img_child.ok:
            return img_child

        child_ids = [img_child.external_id]
        for part_index, video_url in enumerate(video_urls, start=1):
            vid_child = _create_container(
                {
                    "video_url": video_url,
                    "media_type": "VIDEO",
                    "is_carousel_item": "true",
                    "access_token": IG_ACCESS_TOKEN,
                }
            )
            if not vid_child.ok:
                return vid_child
            vid_ready = _wait_premium_container(
                vid_child.external_id,
                stage="paparazzi_video_processing",
                container_index=part_index,
            )
            if not vid_ready.ok:
                return vid_ready
            child_ids.append(vid_child.external_id)

        parent = _create_container(
            {
                "media_type": "CAROUSEL",
                "children": ",".join(child_ids),
                "caption": _build_caption(noticia),
                "access_token": IG_ACCESS_TOKEN,
            }
        )
        if not parent.ok:
            return parent
        parent_ready = _wait_premium_container(
            parent.external_id, stage="paparazzi_carousel_processing"
        )
        if not parent_ready.ok:
            return parent_ready

        published = _publish_container(parent.external_id)
        if not published.ok:
            return published
        try:
            _mark_posted(dedup_key, noticia, published.external_id)
        except JsonStateError as exc:
            logger.error(
                "Instagram (paparazzi) publicó pero no se persistió la evidencia: %s", exc
            )
            return OperationResult(
                StageStatus.DEGRADED,
                error_type="published_state_write_error",
                external_id=published.external_id,
                response=published.response,
                details={"publication_outcome": "confirmed", "container_id": parent.external_id},
            )
        logger.info(
            "Carrusel paparazzi publicado en Instagram (%s partes de video): %s",
            len(video_urls),
            str(noticia.get("titulo") or "")[:70],
        )
        return published
    finally:
        if r2_image_key:
            r2_storage.delete(r2_image_key)
        for r2_video_key in r2_video_keys:
            r2_storage.delete(r2_video_key)
        for clip_path in clip_paths:
            try:
                os.unlink(clip_path)
            except OSError:
                pass


# ── Formatos sociales: historias, carrusel diario, comentarios ────────────
# Sin dedup propio: cada llamador (utils/story_publisher.py,
# utils/morning_brief.py, utils/comment_replies.py, ...) es dueño de su
# estado e idempotencia. Comparten el backoff de rate limit de la cuenta.
def _guard() -> OperationResult | None:
    if not IG_ACCOUNT_ID or IG_ACCOUNT_ID == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="missing_configuration")
    if not IG_ACCESS_TOKEN or IG_ACCESS_TOKEN == "PENDIENTE":
        return OperationResult(StageStatus.FAILED, error_type="invalid_credential")
    try:
        until = rate_limit_until()
    except JsonStateError:
        return OperationResult(StageStatus.FAILED, error_type="state_read_error")
    if time.time() < until:
        return OperationResult(StageStatus.DEGRADED, error_type="rate_limit", retryable=True, next_retry_at=until)
    return None


@channel_guard("instagram")
def post_story_image(image_url: str) -> OperationResult:
    """Historia de imagen (``media_type=STORIES``). La API no admite stickers
    de link ni compartir un post propio: la pieza lleva su propio llamado."""
    blocked = _guard()
    if blocked:
        return blocked
    if not _is_http_url(image_url):
        return OperationResult(StageStatus.FAILED, error_type="missing_public_image")
    created = _create_container({"image_url": image_url, "media_type": "STORIES", "access_token": IG_ACCESS_TOKEN})
    if not created.ok:
        return created
    delay = float(os.getenv("IG_IMAGE_CONTAINER_WAIT_SECONDS", "5"))
    if delay > 0:
        time.sleep(delay)
    published = _publish_container(created.external_id)
    if published.ok:
        logger.info("Historia publicada en Instagram: %s", published.external_id)
    return published


@channel_guard("instagram")
def post_single_image(image_url: str, caption: str) -> OperationResult:
    """Post de una imagen ya hosteada con su caption (placas de servicio)."""
    blocked = _guard()
    if blocked:
        return blocked
    if not _is_http_url(image_url):
        return OperationResult(StageStatus.FAILED, error_type="missing_public_image")
    created = _create_container({"image_url": image_url, "caption": caption, "access_token": IG_ACCESS_TOKEN})
    if not created.ok:
        return created
    delay = float(os.getenv("IG_IMAGE_CONTAINER_WAIT_SECONDS", "5"))
    if delay > 0:
        time.sleep(delay)
    published = _publish_container(created.external_id)
    if published.ok:
        logger.info("Placa publicada en Instagram: %s", published.external_id)
    return published


@channel_guard("instagram")
def post_image_carousel(image_urls: list[str], caption: str) -> OperationResult:
    """Carrusel de 2 a 10 imágenes ya hosteadas (carrusel de la mañana)."""
    blocked = _guard()
    if blocked:
        return blocked
    if not 2 <= len(image_urls) <= 10 or not all(_is_http_url(u) for u in image_urls):
        return OperationResult(StageStatus.FAILED, error_type="invalid_slide_count")
    # Cada lámina tiene que quedar FINISHED antes de armar el padre: con una
    # espera fija, Meta rechaza el carrusel si todavía procesa alguna imagen.
    children: list[str] = []
    for index, url in enumerate(image_urls, start=1):
        child = _create_container({"image_url": url, "is_carousel_item": "true", "access_token": IG_ACCESS_TOKEN})
        if not child.ok:
            return _premium_failure_context(child, stage="carousel_child_create", container_index=index, label="de la mañana")
        ready = _wait_premium_container(
            child.external_id, stage="carousel_child_processing", container_index=index, label="de la mañana"
        )
        if not ready.ok:
            return ready
        children.append(child.external_id)
    parent = _create_container({
        "media_type": "CAROUSEL",
        "children": ",".join(children),
        "caption": caption,
        "access_token": IG_ACCESS_TOKEN,
    })
    if not parent.ok:
        return _premium_failure_context(parent, stage="carousel_parent_create", label="de la mañana")
    ready = _wait_premium_container(parent.external_id, stage="carousel_parent_processing", label="de la mañana")
    if not ready.ok:
        return ready
    published = _publish_container(parent.external_id)
    if not published.ok:
        return _premium_failure_context(published, stage="carousel_publish", label="de la mañana")
    logger.info("Carrusel publicado en Instagram: %s (%s láminas)", published.external_id, len(children))
    return published


def _graph_post(path: str, data: dict) -> OperationResult:
    blocked = _guard()
    if blocked:
        return blocked
    try:
        response = requests.post(
            f"{GRAPH_API}/{path}",
            data={**data, "access_token": IG_ACCESS_TOKEN},
            timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30")),
        )
    except requests.RequestException as exc:
        return OperationResult(StageStatus.DEGRADED, error_type="network_error", error_code=type(exc).__name__, retryable=True, details={"publication_outcome": "unknown"})
    payload = _safe_json(response)
    external_id = str(payload.get("id") or "")
    if response.status_code in {200, 201} and external_id:
        return OperationResult(StageStatus.SUCCESS, external_id=external_id, response=payload)
    return _error_result(response, outcome="unknown")


def comment_on_media(media_id: str, message: str) -> OperationResult:
    """Comentario de la cuenta en una publicación propia (actualizaciones)."""
    return _graph_post(f"{media_id}/comments", {"message": message})


def reply_to_comment(comment_id: str, message: str) -> OperationResult:
    return _graph_post(f"{comment_id}/replies", {"message": message})


def graph_get(path: str, params: dict) -> dict | None:
    """Lectura simple (sin efectos). ``None`` si falla."""
    try:
        response = requests.get(
            f"{GRAPH_API}/{path}",
            params={**params, "access_token": IG_ACCESS_TOKEN},
            timeout=int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30")),
        )
    except requests.RequestException as exc:
        logger.warning("Lectura de Instagram fallida: %s", type(exc).__name__)
        return None
    data = _safe_json(response)
    if response.status_code != 200:
        if _is_rate_limit_error(data, response.status_code):
            _set_rate_limit_backoff(data, response.status_code)
        logger.warning("Lectura de Instagram rechazada: http %s", response.status_code)
        return None
    return data


def media_info(media_id: str) -> dict | None:
    return graph_get(media_id, {"fields": "id,media_type,media_product_type,media_url,thumbnail_url,permalink,timestamp"})


def media_comments(media_id: str, limit: int = 50) -> list[dict]:
    data = graph_get(f"{media_id}/comments", {"fields": "id,text,timestamp,username,like_count,replies{id,username}", "limit": limit})
    return list((data or {}).get("data") or [])


def account_username() -> str:
    data = graph_get(IG_ACCOUNT_ID, {"fields": "username"}) if IG_ACCOUNT_ID else None
    return str((data or {}).get("username") or "")
