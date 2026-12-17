"""Plan determinista de la placa de Instagram del laboratorio (``IgCardLab``).

Misma regla que el planificador de video: semántica de la nota → familia de diseño, sin
reglas por ID ni por título. Todo dato que se muestra sale del titular o de la bajada que
ya validó producción; nada se inventa.

Familias:
    duro       policiales y notas sensibles: foto sobria, cinta de sección, sin emojis.
    dato       el titular trae una cifra (monto, porcentaje, cantidad o fecha): la cifra es
               el protagonista gráfico, con su unidad tal como la dice el titular.
    servicio   información útil (salud, educación, sociedad, Dato útil): papel claro,
               foto en polaroid, ícono 3D y rótulo "Tomá nota".
    portada    el resto: tapa de revista a foto completa con la identidad de la sección.
"""
from __future__ import annotations

import hashlib
import re

from lab.motion import style
from lab.motion.planner import complete_word, fold, tags_of

VERSION = "ig-lab/1"
SERVICE_SECTIONS = {"salud", "educacion", "sociedad"}
NUM_WORDS = {"dos": 2,  # "un/una" son artículos, no cantidades
             "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10,
             "once": 11, "doce": 12, "quince": 15, "veinte": 20, "cien": 100}
MONTHS = "enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre"
# Números que no son el dato de la nota: rutas, kilómetros, artículos, números de orden, años.
NOT_A_FIGURE = re.compile(r"(?:ruta|km|kilometro|articulo|art\.|n°|nro\.?|numero|calle|barrio|lote|manzana)\s*(?:nacional\s*)?$", re.I)
STOP = {"de", "del", "la", "el", "los", "las", "en", "y", "a", "al", "para", "por", "con", "que", "se", "su", "sus"}


def _words_after(text: str, end: int, limit: int) -> str:
    out = []
    for w in text[end:].split():
        bare = re.sub(r"[^\wáéíóúñü%$]", "", w, flags=re.I)
        if not bare or (out and fold(bare) in STOP and len(out) >= 1):
            break
        out.append(bare)
        if re.search(r"[,.;:]$", w) or len(out) >= limit:
            break
    while out and fold(out[-1]) in STOP:
        out.pop()
    return " ".join(out)


def figure_in(title: str) -> dict | None:
    """Cifra protagonista del titular, con su unidad tal como la escribe el titular.
    Prioridad: monto > porcentaje > fecha > cantidad de algo."""
    t = str(title or "")
    m = re.search(r"\$\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?(\s?(?:mil|millones?))?", t, re.I)
    if m:
        return {"type": "money", "value": "$" + m.group(1) + (m.group(2) or ""), "unit": _words_after(t, m.end(), 4), "span": [m.start(), m.end()]}
    m = re.search(r"(\d+(?:,\d+)?)\s?%", t)
    if m:
        before = t[:m.start()].split()
        verb = before[-1] if before and re.search(r"(?:o|aron|ó)$", before[-1]) else ""
        return {"type": "percent", "value": m.group(1) + "%", "unit": verb.lower(), "trend": "down" if re.search(r"cay|baj|redu", fold(verb)) else
                "up" if re.search(r"sub|aument|crec", fold(verb)) else None, "span": [m.start(), m.end()]}
    m = re.search(r"\b(\d{1,2}) de (" + MONTHS + r")\b", t, re.I)
    if m:
        return {"type": "date", "value": m.group(1), "unit": m.group(2).lower(), "span": [m.start(), m.end()]}
    count_rx = (r"\b(\d{1,3}(?:\.\d{3})*|" + "|".join(NUM_WORDS) + r")\s+(mil\s+)?((?:nuev[oa]s\s+|grandes\s+)?[A-Za-zÁÉÍÓÚáéíóúñÑ]{4,})"
                r"(\s+(?:(?:resultaron|quedaron|fueron|resultan)\s+)?[a-záéíóúñ]+(?:ad[oa]s|id[oa]s))?")
    for m in re.finditer(count_rx, t, re.I):
        raw = m.group(1)
        if NOT_A_FIGURE.search(t[:m.start()]) or (raw.isdigit() and len(raw) == 4 and raw.startswith(("19", "20"))):
            continue
        noun = m.group(3).strip()
        if fold(noun) in STOP or re.fullmatch(MONTHS, fold(noun)):
            continue
        value = str(NUM_WORDS.get(fold(raw), raw)) + (" mil" if m.group(2) else "")
        if re.fullmatch(r"pesos|dolares", fold(noun)):  # "500 mil pesos" es un monto
            return {"type": "money", "value": "$" + value, "unit": "", "span": [m.start(), m.end(3)]}
        participle = (m.group(4) or "").split()[-1] if m.group(4) else ""
        return {"type": "count", "value": value, "unit": (noun + (" " + participle if participle else "")).lower(), "span": [m.start(), m.end()]}
    return None


PAST_WEATHER = re.compile(r"\b(?:tras|despues de|luego de|por)\s+(?:las?\s+|los?\s+)?(?:intensas\s+|fuertes\s+)?(?:tormentas?|lluvias?|temporal(?:es)?|granizadas?)\b")


def emoji_for(text: str) -> dict | None:
    # "tras las tormentas": el clima ya pasó, no es el tema de la placa.
    t = PAST_WEATHER.sub(" ", fold(text))
    for rx, code, name in style.STICKERS:
        if re.search(rx, t + " "):
            return {"file": f"lab/_emoji/{code}.webp", "name": name}
    return None


def build(article: dict, before: dict) -> dict:
    """Props de ``IgCardLab``. ``before`` son los props de producción: mismo titular, bajada,
    destacados, localidad y foto (sólo cambia el diseño)."""
    from utils.newscast_v5 import locate

    title = str(before.get("titulo") or "")
    section = fold(article.get("seccion") or "")
    body = " ".join(article.get("parrafos") or [])
    note_tags = tags_of(title + " " + body[:3000])
    sensitive = "tragic" in note_tags and "police" in note_tags
    urgent = sensitive or bool({"police", "fire"} & tags_of(title)) or fold(section) == "policiales"
    theme = style.theme_for(section, "neutral", None, sensitive, urgent)
    if not urgent:
        theme.update(style.topic_theme(title) or {})  # el tema manda sobre la sección (agua = azul)
    figure = figure_in(title)
    if section == "policiales" or sensitive:
        kind = "duro"
    elif figure:
        kind = "dato"
    elif section in SERVICE_SECTIONS or article.get("_kind") == "du":
        kind = "servicio"
    else:
        kind = "portada"
    emoji = None if kind == "duro" else emoji_for(title)  # sólo del titular: la bajada trae palabras de contexto ("predio")
    place = None
    locality = str(before.get("locality") or "")
    for name in [p.strip() for p in locality.split("·") if p.strip()]:
        found = locate(name)
        if found and "x" in found:
            place = {"label": found.get("label") or name, "x": float(found["x"]), "y": float(found["y"])}
            break
    if not place and article.get("_place"):
        place = article["_place"]
    return {
        "version": VERSION, "kind": kind, "titulo": title, "seccion": str(before.get("seccion") or article.get("seccion") or ""),
        "assetFile": before.get("assetFile") or "", "assetFocusY": float(before.get("assetFocusY", 50)),
        "highlightTerms": list(before.get("highlightTerms") or []), "locality": locality,
        # La bajada de producción a veces llega cortada a mitad de palabra ("y el Poli"): misma reparación que los rótulos del video.
        "deck": complete_word(str(before.get("deck") or ""), body),
        # La cifra sale del titular: en "duro" no se repite en una cinta; en "dato" el titular se parte
        # alrededor de ella (antes / CIFRA / después), así se lee una sola vez y en grande.
        "figure": figure if kind == "dato" else None,
        "split": {"pre": title[:figure["span"][0]].strip(" :,"), "post": title[figure["span"][1]:].strip(" :,")} if kind == "dato" else None,
        # La localidad no se repite en un chip si el titular ya la nombra.
        "showLocality": bool(locality) and not all(fold(p.strip()) in fold(title) for p in locality.split("·") if p.strip()), "emoji": emoji, "place": place, "sensitive": sensitive,
        "theme": {k: theme[k] for k in ("accent", "second", "base", "pattern")},
        "tag": ("Agenda" if figure and figure["type"] == "date" else "Tomá nota") if kind == "servicio" else "",
        # Variante estable por nota (como la rotación T02): evita que todas las de servicio sean iguales.
        "variant": int(hashlib.sha1(str(article.get("canonical_url") or title).encode("utf-8")).hexdigest()[:8], 16) % 2,
    }
