"""Etapa estructurada: recolecta estadísticas de Instagram (reach,
total_interactions) de publicaciones recientes y agrega tasa de interacción
por categoría, para que el router editorial pueda promover candidatas de
buen rendimiento en vez de esperar revisión manual siempre (ver
docs/DECISIONS.md, IG_STATS_PROMOTION_ENABLED). Solo lee de Graph API; nunca
publica ni modifica colas productivas.
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv

load_dotenv()

import requests

from meta.ig_client import GRAPH_API, IG_ACCESS_TOKEN, IG_ACCOUNT_ID
from utils.editorial_priority import normalize_category
from utils.file_manager import JsonStateError, load_json, save_json
from utils.logging_setup import setup_logger
from utils.paths import data_dir
from utils.growth_measurement import growth_metrics_enabled
from utils.kpis import MEDIA_INSIGHTS_PATH, record_followers_snapshot, record_media_insights
from utils.stage_result import StageResult, StageStatus, emit_stage_result, result_from_counts

logger = setup_logger("ig_insights", "ig_insights.log")

IG_STATE_PATH = str(data_dir() / "ig_posted.json")
PERFORMANCE_PATH = str(data_dir() / "ig_category_performance.json")
MAX_POSTS_PER_RUN = int(os.getenv("IG_STATS_MAX_POSTS_PER_RUN", "30"))
REQUEST_TIMEOUT = int(os.getenv("IG_REQUEST_TIMEOUT_SECONDS", "30"))
# Tope de lecturas extra por ciclo para cohortes (sólo con GROWTH_METRICS_ENABLED).
COHORT_MAX_PER_RUN = int(os.getenv("GROWTH_COHORT_MAX_PER_RUN", "6"))


def _enabled() -> bool:
    return str(os.getenv("IG_STATS_ENABLED", "false")).strip().lower() in {
        "1", "true", "yes", "on", "si", "sí",
    }


def _recent_posted_items() -> list[dict]:
    state = load_json(IG_STATE_PATH, {"posted": {}}, expected_type=dict)
    posted = state.get("posted", {})
    if not isinstance(posted, dict):
        return []
    items = [value for value in posted.values() if isinstance(value, dict) and value.get("external_id")]
    items.sort(key=lambda item: int(item.get("posted_at") or 0), reverse=True)
    return items[:MAX_POSTS_PER_RUN]


def _fetch_insights(media_id: str) -> dict | None:
    try:
        response = requests.get(
            f"{GRAPH_API}/{media_id}/insights",
            params={"metric": ("reach,total_interactions,likes,saved,shares" if
                    os.getenv("IG_EXTENDED_INSIGHTS") == "true" else "reach,total_interactions"),
                    "access_token": IG_ACCESS_TOKEN},
            allow_redirects=False,
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as exc:
        logger.info("Insights: error de red %s", type(exc).__name__)
        return None
    if response.status_code != 200:
        return None
    try:
        data = response.json()
    except ValueError:
        return None
    values: dict = {}
    for entry in data.get("data") or []:
        name = entry.get("name")
        entry_values = entry.get("values") or []
        if name and entry_values and isinstance(entry_values[0], dict):
            values[name] = entry_values[0].get("value")
    return values or None


def _followers_count(url: str, token: str) -> int | None:
    if not token:
        return None
    try:
        response = requests.get(url, params={"fields": "followers_count", "access_token": token}, timeout=REQUEST_TIMEOUT, allow_redirects=False)
        value = response.json().get("followers_count") if response.status_code == 200 else None
    except (requests.RequestException, ValueError) as exc:
        logger.info("KPIs: no se pudo leer seguidores: %s", type(exc).__name__)
        return None
    return int(value) if isinstance(value, (int, float)) else None


def _facebook_followers() -> int | None:
    from meta.fb_client import GRAPH_API as FB_GRAPH_API, PAGE_ID
    from meta.facebook_token_manager import get_page_token

    if not PAGE_ID or PAGE_ID == "PENDIENTE":
        return None
    try:
        token = get_page_token()
    except (ValueError, OSError):
        return None
    return _followers_count(f"{FB_GRAPH_API}/{PAGE_ID}", token)


def _record_kpis(entries: list[dict]) -> None:
    """Mediciones semanales (LVR-NOTE-0001): nunca cambian el resultado de la etapa."""
    try:
        record_media_insights(entries)
        record_followers_snapshot(
            {
                "instagram": lambda: _followers_count(f"{GRAPH_API}/{IG_ACCOUNT_ID}", IG_ACCESS_TOKEN),
                "facebook": _facebook_followers,
            }
        )
    except JsonStateError as exc:
        logger.warning("KPIs: no se pudo guardar el estado de mediciones: %s", exc)
    except Exception:  # noqa: BLE001 - medir nunca puede romper la etapa
        logger.exception("KPIs: falla inesperada registrando mediciones")


def _engagement_rate(bucket: dict) -> float | None:
    reach_sum = bucket.get("reach_sum") or 0
    if reach_sum <= 0:
        return None
    return bucket["interactions_sum"] / reach_sum


def main() -> StageResult:
    started = time.monotonic()
    if not _enabled():
        return StageResult("instagram_insights", StageStatus.NO_WORK, details={"disabled": True})
    if (
        not IG_ACCOUNT_ID
        or IG_ACCOUNT_ID == "PENDIENTE"
        or not IG_ACCESS_TOKEN
        or IG_ACCESS_TOKEN == "PENDIENTE"
    ):
        return StageResult(
            "instagram_insights",
            StageStatus.FAILED,
            failed=1,
            error_type="missing_configuration",
            duration_seconds=time.monotonic() - started,
        )

    try:
        items = _recent_posted_items()
    except JsonStateError as exc:
        logger.error("No se pudo leer ig_posted.json: %s", exc)
        return StageResult(
            "instagram_insights",
            StageStatus.FAILED,
            failed=1,
            error_type="state_read_error",
            duration_seconds=time.monotonic() - started,
        )

    if not items:
        return StageResult(
            "instagram_insights", StageStatus.NO_WORK, received=0,
            duration_seconds=time.monotonic() - started,
        )

    category_sums: dict[str, dict[str, float]] = {}
    overall = {"reach_sum": 0.0, "interactions_sum": 0.0, "sample_size": 0}
    succeeded = failed = 0
    kpi_entries: list[dict] = []

    for item in items:
        media_id = str(item.get("external_id") or "")
        category = normalize_category(item.get("seccion") or "desconocido")
        values = _fetch_insights(media_id) if media_id else None
        reach = values.get("reach") if values else None
        interactions = values.get("total_interactions") if values else None
        if reach is None or interactions is None:
            failed += 1
            continue
        succeeded += 1
        kpi_entries.append(
            {
                "media_id": media_id,
                "posted_at": item.get("posted_at"),
                "seccion": category,
                "reach": reach,
                "interactions": interactions,
            **{k:values[k] for k in ("likes","saved","shares") if type(values.get(k)) is int and values[k]>=0},
            }
        )
        bucket = category_sums.setdefault(
            category, {"reach_sum": 0.0, "interactions_sum": 0.0, "sample_size": 0}
        )
        bucket["reach_sum"] += float(reach)
        bucket["interactions_sum"] += float(interactions)
        bucket["sample_size"] += 1
        overall["reach_sum"] += float(reach)
        overall["interactions_sum"] += float(interactions)
        overall["sample_size"] += 1

    categories_out = {
        category: {**bucket, "engagement_rate": _engagement_rate(bucket)}
        for category, bucket in category_sums.items()
    }
    overall_out = {**overall, "engagement_rate": _engagement_rate(overall)}

    snapshot = {
        "updated_at": int(time.time()),
        "overall": overall_out,
        "categories": categories_out,
    }
    try:
        save_json(PERFORMANCE_PATH, snapshot)
    except JsonStateError as exc:
        logger.error("No se pudo guardar %s: %s", PERFORMANCE_PATH, exc)
        return StageResult(
            "instagram_insights",
            StageStatus.FAILED,
            failed=1,
            error_type="state_write_error",
            duration_seconds=time.monotonic() - started,
        )

    cohort_stats = _cohort_entries({str(item.get("external_id")) for item in items}) if growth_metrics_enabled() else {}
    kpi_entries.extend(cohort_stats.pop("entries", []))
    _record_kpis(kpi_entries)
    logger.info(
        "Insights actualizados: %s posts consultados, %s ok, %s fallidos, %s categorías",
        len(items), succeeded, failed, len(categories_out),
    )
    return result_from_counts(
        "instagram_insights",
        received=len(items),
        selected=len(items),
        processed=len(items),
        succeeded=succeeded,
        failed=failed,
        duration_seconds=time.monotonic() - started,
        details={"categories": len(categories_out), **({"cohorts": cohort_stats} if cohort_stats else {})},
    )


def _cohort_entries(already_fetched: set[str]) -> dict:
    """T01: lecturas extra a 24 h / 72 h / 7 d de TODOS los workflows (Reels,
    premium, formatos sociales), deduplicadas por media_id y acotadas por
    ciclo. No entran al rendimiento por categoría del router (su universo no
    cambia) ni al resultado de la etapa: medir nunca la rompe."""
    from utils.growth_measurement import due_for_cohort, load_inventory

    try:
        media = load_json(MEDIA_INSIGHTS_PATH, {"media": {}}, expected_type=dict).get("media") or {}
        due = due_for_cohort(load_inventory(), media, now=time.time(), exclude=already_fetched, limit=COHORT_MAX_PER_RUN)
    except JsonStateError as exc:
        logger.warning("Cohortes: no se pudo leer el inventario: %s", exc)
        return {"due": 0, "measured": 0, "missing": 0}
    entries = []
    for item in due:
        values = _fetch_insights(item["media_id"])
        reach = values.get("reach") if values else None
        interactions = values.get("total_interactions") if values else None
        if reach is None or interactions is None:
            continue
        entries.append({
            "media_id": item["media_id"],
            "posted_at": item["posted_at"],
            "seccion": item.get("category") or "",
            "reach": reach,
            "interactions": interactions,
            **{k:values[k] for k in ("likes","saved","shares") if type(values.get(k)) is int and values[k]>=0},
        })
    return {"due": len(due), "measured": len(entries), "missing": len(due) - len(entries), "entries": entries}


if __name__ == "__main__":
    raise SystemExit(emit_stage_result(main()))
