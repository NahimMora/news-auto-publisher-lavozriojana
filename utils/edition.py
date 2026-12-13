"""Selección editorial explícita, sin inferir derechos por dominio."""
from datetime import datetime, timezone
from pipeline.node_webapp.import_v2 import piece_id


def permitted(rights, channel, now=None):
    try:
        until = datetime.fromisoformat(rights["expires"].replace("Z", "+00:00"))
        return bool(rights["origin"] and rights["credit"] and rights["license"] and
                    rights["evidence"] and channel in rights["scope"] and
                    rights["status"] == "verified" and until > (now or datetime.now(timezone.utc)))
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def choose(item, asset):
    spec = item["edition"]
    family = spec.get("family") or select_family(item, asset)
    value = spec.get("value", "")
    if family not in {"cultura", "registro", "agenda", "cifra", "territorio", "documento"}:
        raise ValueError("Familia desconocida")
    if family in {"agenda", "cifra", "territorio", "documento"} and (
            not value or value not in spec.get("evidence", "")):
        raise ValueError("Falta dato respaldado")
    if not spec.get("factId") or not spec.get("deck") or not spec.get("source"):
        raise ValueError("Falta evidencia o aclaración")
    if asset and not permitted(spec.get("rights"), "ig"):
        raise ValueError("Recurso sin permiso")
    if family in {"territorio", "cultura"} and not asset:
        raise ValueError("Falta el recurso autorizado")
    pid = piece_id(item["import_id"], item["revision"], "ig", "automatic", "card")
    return {"titulo":item["titulo"], "deck":spec["deck"], "pieceId":pid, "templateId":"v3/"+family,
            "edition":{"family":family,"label":spec["label"], "value":value,
            "credit":spec["rights"]["credit"] if asset else spec["source"]}}


def narrative(item, frames, asset):
    plan = item["narrative"]
    if not permitted(item.get("voice_rights"), "ig") or (asset and not permitted(item.get("rights"), "ig")):
        raise ValueError("Falta permiso audiovisual")
    if not plan["scenes"] or plan["scenes"][0]["from"] != 0 or not plan["cues"]:
        raise ValueError("Plan incompleto")
    for group in ("scenes", "cues"):
        times = [c["from"] for c in plan[group]]
        if times != sorted(set(times)) or min(times) < 0 or max(times) >= frames:
            raise ValueError("Marcas fuera de rango")
    if not all(s["value"] in item["facts"].get(s["factId"], []) for s in plan["scenes"]):
        raise ValueError("Escena sin evidencia")
    return plan


def select_family(item, asset):
    """La utilidad y la sensibilidad prevalecen sobre la rotación."""
    spec = item["edition"]
    if item.get("judicial") or item.get("breaking") or item.get("seccion")=="policiales":
        return "registro"
    signal = spec.get("signal")
    if signal in ("hora","fecha"):
        return "agenda"
    if signal in ("cifra","cita"):
        return "cifra" if signal=="cifra" else "documento"
    if asset and item.get("seccion") in ("cultura","espectaculos") and spec.get("orientation")=="portrait":
        return "cultura"
    if asset and signal=="lugar":
        return "territorio"
    return "registro"


def plan_card(item, asset, path):
    """Reservar la variante por pieza en el historial privado del renderer."""
    from utils.file_manager import update_json
    props = choose(item,asset)
    pid = props["pieceId"]
    def save(rows):
        if pid not in rows:
            recent = sorted(rows.values(),key=lambda r:r["at"])[-2:]
            spec = item["edition"]
            family = props["edition"]["family"]
            if (not spec.get("family") and family=="cultura" and
                    any(r["family"]==family for r in recent)):
                family = "registro"
            rows[pid] = dict(family=family,templateId="v3/"+family,version=3,
                             at=datetime.now(timezone.utc).isoformat(),variant=family,hook=spec.get("signal",""),
                             topic=item.get("seccion"),orientation=spec.get("orientation"))
        return rows
    record = update_json(str(path),save,{},expected_type=dict)[pid]
    if record["family"] in ("cultura","territorio") and not asset:
        raise ValueError("Falta el activo de la pieza reservada")
    if record["family"] not in ("registro", props["edition"]["family"]):
        raise ValueError("La evidencia no coincide con la variante reservada")
    props["templateId"] = record["templateId"]
    props["edition"]["family"] = record["family"]
    return props
