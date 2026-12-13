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

    def net(delta):
        days_map = facts.get("daily", {})
        def followers(when):
            row = days_map.get(when.date().isoformat()) or {}
            return (row.get("followers") or {}).get("instagram")
        a, b = followers(start - delta), followers(end - delta)
        if all(type(x) is int and x >= 10 for x in (a, b)):
            return b - a
        return None

    return {"id": f"ops-v1-{end:%Y%m%d-%H%M}-{days}", "days": days,
            "endAR": end.isoformat() + "-03:00",
            "metrics": {**{k: count("publications", k) for k in ("instagram", "facebook", "web", "weekly_recaps")},
                        **{k: count("sources", k) for k in ("ai_calls", "ai_failed", "official_total")},
                        "ig_net": net(timedelta()), "ig_previous": net(timedelta(days=days)),
                        "ig_likes": None, "rioja": None, "wa_joins": None,
                        "render_ms": None, "revenue": None}}


def save(facts, folder):
    """Congelar sin pisar otro corte ni dejar resultados parciales."""
    row = snapshot(facts)
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    target = root / (row["id"] + ".json")
    body = json.dumps(row, sort_keys=True, indent=2).encode() + b"\n"
    _freeze(target, body)
    return target


def _freeze(target, body):
    root = target.parent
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
    from utils.file_manager import load_json
    from utils.kpis import KPI_DAILY_PATH
    daily = load_json(KPI_DAILY_PATH, {}, expected_type=dict).get("days", {})
    return report([{**collect(days=days), "daily": daily} for days in (7, 30, 90)], folder)


def report(windows, folder):
    rows = [snapshot(facts) for facts in windows]
    if [row["days"] for row in rows] != [7, 30, 90] or len({row["endAR"] for row in rows}) != 1:
        raise ValueError("Faltan ventanas con el mismo corte")
    paths = [save(facts, folder) for facts in windows]
    lines = ["# Informe privado · " + rows[0]["endAR"], "",
             "Ventana móvil en días | 7 | 30 | 90", "---|---:|---:|---:"]
    for key in rows[0]["metrics"]:
        values = [row["metrics"][key] for row in rows]
        lines.append(key + " | " + " | ".join("ND" if v is None else str(v) for v in values))
    lines += ["", "Saldo IG entre fechas exactas. La columna anterior de cada serie usa el mismo plazo.",
              "ND indica falta de evidencia o supresión. Las ventanas se superponen.", ""]
    _freeze(paths[0].with_suffix(".md"), "\n".join(lines).encode())
    return paths
