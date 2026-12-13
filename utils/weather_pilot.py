"""Borrador local de cobertura por estación. No contacta al CMS ni a redes."""
import hashlib
import json
import re
from urllib.parse import urlsplit
from datetime import datetime, timezone
from datetime import date, timedelta
from math import isfinite


def resumen(rows, station, start, days):
    if days <= 0:
        raise ValueError("Período inválido")
    series = {start + timedelta(days=n): set() for n in range(days)}
    for key, day, value in rows:
        if key != station or day not in series or value is None:
            continue
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError("Medición inválida")
        series[day].add(value)
    values = [next(iter(v)) for v in series.values() if len(v) == 1]
    return {"validos": len(values), "esperados": days,
            "conflictos": sum(len(v) > 1 for v in series.values()),
            "media_maximas_c": sum(values) / days if len(values) == days else None}


def draft(rows, *, station, start, days, source_url, accessed_at, dataset, image, author_slug):
    """Retorna el borrador y una huella privada de la entrada."""
    if type(days) is not int or not 1 <= days <= 366 or type(start) is not date:
        raise ValueError("Ventana inválida")
    if not re.fullmatch(r"[A-Za-z0-9-]{1,32}", station) or not re.fullmatch(r"[a-z0-9-]{1,80}", author_slug):
        raise ValueError("Identificación inválida")
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,70}@[A-Za-z0-9._-]{1,40}", dataset):
        raise ValueError("Falta versión de la serie")
    for value in (source_url, image["url"]):
        url = urlsplit(value)
        if (url.scheme != "https" or not url.hostname or url.username is not None
                or url.query or url.fragment or len(value) > 500):
            raise ValueError("URL de evidencia inválida")
    end = start + timedelta(days=days-1)
    if (not accessed_at.tzinfo or accessed_at > datetime.now(timezone.utc)
            or accessed_at.date() <= end):
        raise ValueError("Esperar el cierre de la serie")
    rows = list(rows)
    if any(type(day) is not date for _, day, _ in rows):
        raise ValueError("Se esperan días civiles")
    stats = resumen(rows, station, start, days)
    valid = stats["validos"]
    if not valid:
        raise ValueError("Sin registro utilizable")
    method = "Un registro por día civil. Se unifican repeticiones idénticas y se excluyen días con máximas contradictorias."
    limits = (f"Se excluyeron {stats['conflictos']} días por conflicto. "
              "Una estación no representa a toda la provincia.")
    title = f"La estación {station} tiene máximas válidas para {valid} de {days} días"
    excerpt = f"Entre el {start:%d/%m/%Y} y el {end:%d/%m/%Y} se verificó la cobertura de la serie {dataset}."
    text = ("No se calculó la media porque la serie está incompleta." if valid != days else
            f"La media de máximas fue de {stats['media_maximas_c']:.1f} °C.".replace(".", ",", 1))
    source = {"name": dataset, "url": source_url, "type": "DOCUMENTO"}
    key = f"daily-max:{station}:{start}:{days}"
    meta = {"kind":"data", "origin":"analysis", "contribution":"Cobertura diaria por estación",
            "accessedAt":accessed_at.astimezone(timezone.utc).isoformat(), "dataset":dataset,
            "method":method, "unit":"días", "numerator":valid, "denominator":days, "limits":limits}
    body = {"title":title, "excerpt":excerpt, "authorSlug":author_slug, "categorySlug":"sociedad",
            "status":"draft", "storyKey":"event:"+key, "sourceName":dataset, "sourceUrl":source_url,
            "sources":[source], "metadata":{"externalId": key, "editorialV1":meta},
            "mainImage":{"url":image["url"],"alt":image["alt"],"width":image["width"],"height":image["height"]},
            "contentHtml":"".join(f"<p>{p}</p>" for p in (excerpt,text,method,limits))}
    raw = json.dumps(rows, default=str, separators=(",",":"), allow_nan=False)
    return body, hashlib.sha256(raw.encode()).hexdigest()
