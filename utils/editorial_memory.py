"""Memoria local sin textos libres. Nunca envía ni consulta cuentas."""
import json
import os
import tempfile
from datetime import datetime, timedelta
from pathlib import Path


def snapshot(facts):
    period = facts["period"]
    days = period["days"]
    end = datetime.strptime(period["to"], "%Y-%m-%d %H:%M")
    start = end - timedelta(days=days)
    if type(days) is not int or days not in (7, 30, 90) or period["from"] != start.strftime("%Y-%m-%d %H:%M"):
        raise ValueError("Ventana incompatible")

    def count(group, field):
        value = facts.get(group, {}).get(field)
        return value if type(value) is int and value >= 10 else None

    return {"id": f"ops-v1-{end:%Y%m%d-%H%M}-{days}", "days": days,
            "endAR": end.isoformat() + "-03:00",
            "metrics": {**{k: count("publications", k) for k in ("instagram", "facebook", "web", "weekly_recaps")},
                        **{k: count("sources", k) for k in ("ai_calls", "ai_failed", "official_total")},
                        "ig_net": None, "ig_likes": None, "rioja": None, "wa_joins": None,
                        "render_ms": None, "revenue": None}}


def save(facts, folder):
    """Congelar sin pisar otro corte ni dejar resultados parciales."""
    row = snapshot(facts)
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    target = root / (row["id"] + ".json")
    body = json.dumps(row, sort_keys=True, indent=2).encode() + b"\n"
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(body)
    try:
        os.link(tmp, target)
    except FileExistsError:
        if target.read_bytes() != body:
            raise
    finally:
        tmp.unlink()
    return target


def collect_local(folder):
    from utils.ops_report import collect
    return [save(collect(days=days), folder) for days in (7, 30, 90)]
