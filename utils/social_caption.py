"""Construcción compartida del caption usado por Instagram y Facebook."""
from __future__ import annotations

import os
import re


_SECTION_TAGS = {
    "policiales": "#PoliciaLaRioja #Seguridad",
    "deportes": "#DeportesRioja #Deportes",
    "cultura": "#CulturaRioja #Cultura",
    "espectaculos": "#Espectaculos #Famosos",
    "politica": "#PoliticaRioja #LaRiojaGobierna",
    "economia": "#EconomiaRioja #Economia",
    "salud": "#SaludRioja #Salud",
    "educacion": "#EducacionRioja #Educacion",
    "interior": "#InteriorRioja #LaRioja",
    "sociedad": "#LaRiojaHoy #Sociedad",
}

# Sin vínculo riojano verificable (videos virales, nacionales,
# internacionales) los hashtags no ubican el hecho en La Rioja.
_NEUTRAL_SECTION_TAGS = {
    "policiales": "#Policiales #Seguridad",
    "deportes": "#Deportes",
    "cultura": "#Cultura",
    "espectaculos": "#Espectaculos #Famosos",
    "politica": "#Politica",
    "economia": "#Economia",
    "salud": "#Salud",
    "educacion": "#Educacion",
    "interior": "#Interior",
    "sociedad": "#Sociedad #Actualidad",
}


_SECTION_OPENERS = {
    "policiales": "🚨",
    "deportes": "⚽",
    "cultura": "🎭",
    "espectaculos": "🎬",
    "politica": "🏛️",
    "economia": "💰",
    "salud": "🩺",
    "educacion": "📚",
    "interior": "📍",
    "sociedad": "📰",
}
_WEB_BODY_MAX_CHARS = 1800


def _caption_from_web_enabled() -> bool:
    return os.getenv("IG_CAPTION_FROM_WEB_ENABLED", "false").strip().lower() in {
        "1", "true", "yes", "on", "si", "sí",
    }


_LEAD_MAX_CHARS = 600
# Un "punto clave" de la web suele ser un chip de ≤32 caracteres (tag, nombre
# propio o categoría: "Policiales", "La Rioja"). En el caption sólo se listan
# los que son una oración con contenido propio.
_KEY_POINT_MIN_WORDS = 4
_TRUNCATION_MARKS = ("...", "…")
_CLOSING_LINE = "📲 Nota completa en lavozriojana.com"


def _is_truncated(text: str) -> bool:
    return text.endswith(_TRUNCATION_MARKS)


def _whole_sentences(text: str, max_chars: int) -> str:
    """Recorta a oraciones completas; nunca deja una palabra cortada con "...".

    ``clean_text`` de la web corta el lead con "..." en mitad de una palabra;
    en el caption se vuelve a la última oración terminada.
    """
    text = " ".join(str(text or "").split())
    truncated = _is_truncated(text)
    if truncated:
        text = text.rstrip(".… ")
    elif len(text) <= max_chars:
        return text
    # Fin de oración = signo seguido de espacio. Si el texto llegó truncado,
    # su final no cuenta: la última "oración" quedó cortada.
    window = text[: max_chars + 1]
    end = max(window.rfind(mark) for mark in (". ", "! ", "? "))
    if end > 0:
        return window[: end + 1]
    # Sin oración completa dentro del límite: corte en palabra entera.
    return text[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def _words(text: str) -> set[str]:
    return {word.casefold() for word in re.findall(r"\w+", text) if len(word) > 2}


def _sentence_points(web: dict, lead: str) -> list[str]:
    """Puntos con contenido propio; la lista sólo vale con dos o más."""
    lead_words = _words(lead)
    points: list[str] = []
    for raw in web.get("key_points") or []:
        point = " ".join(str(raw or "").split())
        words = _words(point)
        if (
            len(point.split()) < _KEY_POINT_MIN_WORDS
            or _is_truncated(point)
            or not words
            # Repite lo que ya dice el lead ("272 aniversario de Chepes").
            or len(words & lead_words) >= 0.8 * len(words)
        ):
            continue
        points.append(point)
    return points[:3] if len(points) >= 2 else []


from utils import editorial_intent as intent


def _verified_web(item):
    web = item.get("web_editorial") or {}
    card = item["editorial_card"]
    if (not isinstance(web, dict) or web.get("source_fallback") or not web.get("validated")
            or web.get("proof") != intent.version(card) or item.get("revision") != card["revision"]
            or item.get("import_id") != card["articleId"]):
        return None
    title = web.get("social_title") or web.get("title")
    lead = web.get("lead")
    if (not isinstance(title, str) or not isinstance(lead, str) or not lead.strip()
            or len(lead) > 420 or _is_truncated(lead) or intent.warnings(item, title)
            or intent.warnings(item, lead, headline=False)):
        return None
    # La bajada puede contener plazos o condiciones que no entraron en el copete.
    # No concatenar variantes SEO ni completar fragmentos por cuenta propia.
    excerpt = web.get("excerpt")
    if excerpt:
        if not isinstance(excerpt, str) or len(excerpt) > 240 or _is_truncated(excerpt):
            return None
        combined = lead + "\n\n" + excerpt.strip()
        if intent.warnings(item, combined, headline=False):
            return None
        tokens = _words(excerpt)
        novel = tokens - _words(lead)
        details = set(re.findall(r"\b(?:\d+(?::\d+)?|sin|no|hasta|excepto)\b",excerpt.casefold()))
        existing = set(re.findall(r"\b\w+(?::\d+)?\b", lead.casefold()))
        if (excerpt.strip().casefold() not in lead.casefold() and
                (len(novel) > .25 * len(tokens) or details - existing)):
            lead = combined
    return title, lead


def _similar_opening(title, body):
    tokens = _words(title)
    return bool(tokens) and len(tokens & _words(body.splitlines()[0])) >= 0.7 * len(tokens)


def body_for(item, channel):
    from utils.cost_controls import ensure_caption
    from openIA.caption_generator import caption_errors
    card = item["editorial_card"]
    if card["editorialIntent"] == "investigacion":
        raise ValueError("Requiere revisión humana antes de distribuir")
    if item.get("revision") != card["revision"] or item.get("import_id") != card["articleId"]:
        raise ValueError("Revisión social incompatible")
    web = _verified_web(item) if _caption_from_web_enabled() else None
    if web:
        title, lead = web
        if channel == "ig" or _similar_opening(title,lead):
            return lead
        return "\n\n".join(dict.fromkeys((title, lead)))
    if not item.get("texto_instagram"):
        ensure_caption(item)
    if caption_errors(item, item):
        raise ValueError("Texto social sin validar")
    body = item["texto_instagram"]
    cta = item.get("cta")
    parts = [body]
    if channel == "fb" and not _similar_opening(card["headline"],body):
        parts.insert(0,card["headline"])
    if cta and cta not in body:
        parts.append(cta)
    return "\n\n".join(parts)


def _normalize_question(cta: str) -> str:
    cta = " ".join(str(cta or "").split()).lstrip("❓💬 ")
    if cta.endswith("?") and not cta.startswith("¿"):
        cta = f"¿{cta}"
    return cta


def _caption_from_web(noticia: dict) -> str:
    """Caption armado con la versión editorial final de la web (sin llamar a IA).

    Reutiliza lo que ya produjo la redacción web —título social y lead
    verificados— para que Instagram/Facebook reflejen esas mejoras en vez del
    caption generado antes sobre el texto scrapeado (LVR-IMPROVEMENT-0001).

    Si la web publicó el fallback con el texto original (todas las revisiones
    rechazadas), devuelve vacío: ese lead es el primer párrafo crudo de la
    fuente y puede no tener relación con el título.
    """
    if intent.active(noticia):
        return body_for(noticia, "ig") if _verified_web(noticia) else ""
    web = noticia.get("web_editorial")
    if not isinstance(web, dict) or web.get("source_fallback"):
        return ""
    title = str(web.get("social_title") or web.get("title") or "").strip()
    raw_lead = str(web.get("lead") or web.get("excerpt") or web.get("social_description") or "")
    lead = _whole_sentences(raw_lead, _LEAD_MAX_CHARS)
    if not title or not lead:
        return ""
    seccion = str(noticia.get("seccion") or "").lower()
    opener = _SECTION_OPENERS.get(seccion, "📰")
    parts = [f"{opener} {title}", lead]
    points = _sentence_points(web, lead)
    if points:
        parts.append("\n".join(f"▪️ {point}" for point in points))
    cta = _normalize_question(noticia.get("cta") or "")
    if cta:
        parts.append(f"💬 {cta}")
    parts.append(_CLOSING_LINE)
    return "\n\n".join(parts)[:_WEB_BODY_MAX_CHARS].rstrip()


# Medios riojanos: sus notas conservan las etiquetas locales aunque el
# texto no nombre una localidad (salvo su sección internacional).
_RIOJAN_SOURCE_PREFIXES = ("nuevarioja", "tiempopopular", "fenix", "mediosrioja", "judicial_")


def _has_riojan_link(noticia: dict) -> bool:
    if intent.active(noticia):
        return bool(noticia["editorial_card"]["eventPlaces"])
    from utils.editorial_router import detect_riojan_link

    if str(noticia.get("locality") or "").strip():
        return True
    source = str(noticia.get("source") or "").strip().lower()
    if source.startswith(_RIOJAN_SOURCE_PREFIXES) and "internacional" not in source:
        return True
    linked, _reason = detect_riojan_link(noticia)
    return linked


def _hashtags(noticia: dict) -> str:
    """Hashtags sin repetir (``hashtag_localidad`` suele ser ``#LaRioja``).

    Las etiquetas riojanas sólo van si la nota tiene un vínculo riojano
    verificable; si no, se usan las neutras de la sección."""
    seccion = str(noticia.get("seccion") or "").lower()
    if intent.active(noticia):
        card = noticia["editorial_card"]
        tag = noticia.get("hashtag_localidad") if len(card["eventPlaces"]) == 1 else ""
        return (tag or "") if card["editorialIntent"] != "judicial" else ""
    if _has_riojan_link(noticia):
        parts = (
            str(noticia.get("hashtag_localidad") or "").strip(),
            _SECTION_TAGS.get(seccion, "#RiojaHoy"),
            "#LaVozRiojana #LaRioja #Noticias",
        )
    else:
        parts = (_NEUTRAL_SECTION_TAGS.get(seccion, "#Actualidad"), "#LaVozRiojana #Noticias")
    raw = " ".join(parts)
    tags: list[str] = []
    seen: set[str] = set()
    for tag in raw.split():
        key = tag.casefold()
        if tag.startswith("#") and key not in seen:
            seen.add(key)
            tags.append(tag)
    return " ".join(tags)


def build_instagram_caption(noticia: dict) -> str:
    if intent.active(noticia):
        return "\n\n".join(filter(None,(body_for(noticia,"ig"), _hashtags(noticia))))
    cuerpo = _caption_from_web(noticia) if _caption_from_web_enabled() else ""
    if not cuerpo and noticia.get("caption_deferred") and not str(noticia.get("texto_instagram") or "").strip():
        # Caption diferido (utils/cost_controls.py): se genera recién acá,
        # sólo para las notas que una red publica sin texto de la web.
        from utils.cost_controls import ensure_caption

        ensure_caption(noticia)
    if not cuerpo:
        cuerpo = str(noticia.get("texto_instagram") or "").strip()
    if not cuerpo:
        parrafos = noticia.get("parrafos") or []
        primero = noticia.get("excerpt") or (parrafos[0] if parrafos else "")
        cuerpo = f"{noticia.get('titulo', '')}\n\n{primero}"
    if noticia.get("show_update"):
        # Actualización de un hecho que ya salió en esta red (utils/same_event.py).
        cuerpo = f"🔄 ACTUALIZACIÓN\n\n{cuerpo}"
    if noticia.get("caption_complete"):
        # Texto ya cerrado con sus propios hashtags (Noticiero V5): no se
        # agrega un segundo bloque de etiquetas.
        return cuerpo[:2200]
    return f"{cuerpo}\n\n{_hashtags(noticia)}"[:2200]
