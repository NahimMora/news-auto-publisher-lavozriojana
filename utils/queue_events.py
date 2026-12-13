"""Journal durable de eventos terminales y degradaciones de colas."""
from __future__ import annotations

import copy
import os
import time
import uuid

from utils.file_manager import update_json
from utils.paths import data_dir

# Texto completo de la nota: no aporta al diagnóstico de un evento y hacía que
# cada evento reescribiera un journal de ~40 MB (KNOWN_ISSUES 96). El evento
# conserva identidad (título, URLs, fuente, sección), estado y motivos.
HEAVY_ITEM_FIELDS = frozenset(
    {
        "parrafos",
        "texto_instagram",
        "caption",
        "cta",
        "deck",
        "excerpt",
        "highlight_terms",
        "titulo_original",
        "titulo_original_scrapeado",
        "imagen",
        "imagen_optimizada",
        "web_editorial",
        "editorial_card",
        "context_verified",
        "contenido",
        "html",
    }
)


def compact_item(item: dict | None) -> dict:
    """Copia de ``item`` sin los campos de texto pesado (idempotente)."""
    return {key: copy.deepcopy(value) for key, value in (item or {}).items() if key not in HEAVY_ITEM_FIELDS}


def events_path() -> str:
    configured = str(os.getenv("LVR_QUEUE_EVENTS_PATH") or "").strip()
    return configured or str(data_dir() / "queue_events.json")


def _build_event(
    *,
    stage: str,
    status: str,
    reason: str,
    item: dict | None = None,
    metadata: dict | None = None,
) -> dict:
    return {
        "event_id": uuid.uuid4().hex,
        "stage": str(stage),
        "status": str(status),
        "reason": str(reason),
        "timestamp": int(time.time()),
        "item": compact_item(item),
        "metadata": copy.deepcopy(metadata or {}),
    }


def _append_events(new_events: list[dict]) -> None:
    try:
        retention = max(100, int(os.getenv("QUEUE_EVENT_RETENTION_COUNT", "10000")))
    except ValueError:
        retention = 10000

    def append(events):
        if not isinstance(events, list):
            raise ValueError("queue_events.json debe contener una lista")
        events.extend(new_events)
        if len(events) > retention:
            # No perder reservas pendientes por rotación del journal.
            pending = [event for event in events[:-retention] if _pending_web(event)]
            events[:] = pending + events[-retention:]
        # Eventos previos a la compactación: se achican al pasar (idempotente).
        for event in events:
            item = event.get("item") if isinstance(event, dict) else None
            if isinstance(item, dict) and not HEAVY_ITEM_FIELDS.isdisjoint(item):
                event["item"] = compact_item(item)
        return events

    update_json(events_path(), append, [], expected_type=list)


def record_queue_event(
    *,
    stage: str,
    status: str,
    reason: str,
    item: dict | None = None,
    metadata: dict | None = None,
) -> dict:
    event = _build_event(
        stage=stage,
        status=status,
        reason=reason,
        item=item,
        metadata=metadata,
    )
    _append_events([event])
    return event


def record_queue_events(entries: list[dict]) -> list[dict]:
    """Registra varios eventos con una sola escritura del journal.

    Cada entrada acepta las mismas claves que ``record_queue_event``.
    """
    events = [_build_event(**entry) for entry in entries]
    if events:
        _append_events(events)
    return events


def _pending_web(event):
    return (isinstance(event, dict) and event.get("stage") == "web"
            and event.get("reason") == "cms_reserved" and event.get("status") == "processing")


def reserve_web(identity: str, fingerprint: str) -> str | None:
    """Compare y reserve bajo el mismo lock que el journal. Sin vencimiento ciego."""
    created = _build_event(stage="web", status="processing", reason="cms_reserved",
                           metadata={"identity": identity, "fingerprint": fingerprint})
    acquired = False

    def reserve(events):
        nonlocal acquired
        for event in reversed(events):
            if not isinstance(event, dict) or event.get("reason") != "cms_reserved":
                continue
            if event.get("metadata", {}).get("identity") == identity and event.get("status") != "released":
                return events
        events.append(created)
        acquired = True
        return events

    update_json(events_path(), reserve, [], expected_type=list)
    return created["event_id"] if acquired else None


def finish_web(event_id: str, *, post_id=None, refused=False):
    """Sólo liberar rechazo inequívoco o confirmar tras historial persistido."""
    if not event_id or bool(post_id) == bool(refused):
        raise ValueError("Se requiere confirmación o rechazo inequívoco")

    def finish(events):
        for event in reversed(events):
            if _pending_web(event) and event["event_id"] == event_id:
                event["status"] = "released" if refused else "completed"
                if post_id:
                    event["metadata"]["post_id"] = str(post_id)
                event["metadata"]["closed_at"] = int(time.time())
                return events
        raise ValueError("Reserva CMS ausente")

    update_json(events_path(), finish, [], expected_type=list)


def confirm_web_identity(identity, fingerprint, post_id):
    """Confirmar incluso si el propietario original cayó después del commit."""
    if not post_id:
        raise ValueError("Falta la identidad web")

    def confirm(events):
        for event in reversed(events):
            if not isinstance(event, dict) or event.get("reason") != "cms_reserved":
                continue
            meta = event.get("metadata") or {}
            if meta.get("identity") != identity:
                continue
            if meta.get("fingerprint") != fingerprint:
                raise ValueError("La reserva web corresponde a otro contenido")
            if _pending_web(event):
                event["status"] = "completed"
                meta.update(post_id=str(post_id), closed_at=int(time.time()))
                return events
            if event.get("status") == "completed" and meta.get("post_id") == str(post_id):
                return events
            raise ValueError("Confirmación web incompatible con la reserva")
        raise ValueError("Reserva CMS ausente")

    update_json(events_path(), confirm, [], expected_type=list)
