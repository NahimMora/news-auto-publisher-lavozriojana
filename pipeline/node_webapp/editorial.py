from __future__ import annotations

import html
import json
import os
import random
import re
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import date, timedelta
from difflib import SequenceMatcher
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from utils.judicial_sources import JUDICIAL_RULES, is_judicial

from utils.logging_setup import setup_logger
from utils.social_time import DIAS, today_ar

logger = setup_logger("node_webapp.editorial", "publish_web.log")


CATEGORY_SLUGS = {
    "politica": "politica",
    "policiales": "policiales",
    "interior": "interior",
    "sociedad": "sociedad",
    "economia": "economia",
    "salud": "salud",
    "educacion": "educacion",
    "deportes": "deportes",
    "cultura": "cultura",
    "espectaculos": "espectaculos",
}

CATEGORY_NAMES = {
    "politica": "Política",
    "policiales": "Policiales",
    "interior": "Interior",
    "sociedad": "Sociedad",
    "economia": "Economía",
    "salud": "Salud",
    "educacion": "Educación",
    "deportes": "Deportes",
    "cultura": "Cultura",
    "espectaculos": "Espectáculos",
}

_SOURCE_LABELS = {
    "tiempopopular": "Tiempo Popular",
    "tiempopopular.com.ar": "Tiempo Popular",
    "fenix": "Fénix 95.1",
    "fenix951.com.ar": "Fénix 95.1",
    "mediosrioja": "Medios Rioja",
    "mediosrioja.com.ar": "Medios Rioja",
    "judicial_mpf": "Ministerio Público Fiscal de La Rioja",
    "judicial_justicia": "Función Judicial de La Rioja",
}

_CATEGORY_TAGS = {
    "politica": "Politica",
    "policiales": "Policiales",
    "interior": "Interior",
    "sociedad": "Sociedad",
    "economia": "Economia",
    "salud": "Salud",
    "educacion": "Educacion",
    "deportes": "Deportes",
    "cultura": "Cultura",
    "espectaculos": "Espectaculos",
}

_TOPIC_TAGS = (
    "La Rioja",
    "Chilecito",
    "Aimogasta",
    "Famatina",
    "Vinchina",
    "Arauco",
    "Chamical",
    "Chepes",
    "Villa Union",
    "Educacion",
    "Salud",
    "Vialidad Provincial",
    "Gobierno de La Rioja",
    "Seleccion Argentina",
    "Mundial 2026",
    "Futbol",
    "Copa del Mundo",
    "Tenis",
    "Atletismo",
    "Seguridad vial",
    "Obras viales",
    "Consumos problematicos",
)

_LOW_QUALITY_TAGS = {
    "noticia",
    "noticias",
    "actualidad",
    "informacion",
    "hecho",
    "hechos",
    "general",
}

_ALLOWED_TAGS = {"p", "div", "span", "h2", "ul", "ol", "li", "strong", "em"}
_ALLOWED_CLASS_ATTRS = {
    "p": {"lr-lead", "lr-source"},
    "div": {"lr-key-points"},
}

_MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "setiembre",
    "octubre",
    "noviembre",
    "diciembre",
)

_DATE_RE = re.compile(
    r"\b(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?|\d{4}-\d{2}-\d{2}|"
    r"\d{1,2}\s+de\s+(?:"
    + "|".join(_MONTHS)
    + r")|(?:lunes|martes|miercoles|mi[e\u00e9]rcoles|jueves|viernes|sabado|s[a\u00e1]bado|domingo)\s+\d{1,2}\s+de\s+(?:"
    + "|".join(_MONTHS)
    + r"))\b",
    re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)*(?:\s?(?:%|km|kilometros|metros|anos|a\u00f1os|minutos|horas))?\b", re.IGNORECASE)
_SPANISH_NUMBER_WORDS = {
    "cero": "0",
    "uno": "1",
    "dos": "2",
    "tres": "3",
    "cuatro": "4",
    "cinco": "5",
    "seis": "6",
    "siete": "7",
    "ocho": "8",
    "nueve": "9",
    "diez": "10",
    "once": "11",
    "doce": "12",
    "trece": "13",
    "catorce": "14",
    "quince": "15",
    "dieciseis": "16",
    "diecisiete": "17",
    "dieciocho": "18",
    "diecinueve": "19",
    "veinte": "20",
    "treinta": "30",
    "cuarenta": "40",
    "cincuenta": "50",
    "sesenta": "60",
    "setenta": "70",
    "ochenta": "80",
    "noventa": "90",
    "cien": "100",
    "ciento": "100",
    "mil": "1000",
}
_CAP_WORD = r"(?:[A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1][a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00fc\u00f1]+|[A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1]{2,})"
_PROPER_RE = re.compile(
    rf"\b{_CAP_WORD}(?:[ \t]+(?:de|del|la|las|los|y|e|en|san|santa|general)?[ \t]*{_CAP_WORD})*\b"
)
_HTML_RE = re.compile(r"<[^>]+>")
_WORD_RE = re.compile(r"\b[\w\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1\u00e1\u00e9\u00ed\u00f3\u00fa\u00fc\u00f1]+\b")

_SAFE_H2 = (
    "Que se sabe",
    "Los detalles",
    "El contexto",
)

_H2_POOL: dict[str, list[str]] = {
    "politica": [
        "Qué dijo el gobierno", "La posición oficial", "Cómo afecta a La Rioja",
        "Los principales puntos", "El trasfondo político", "Qué implica la medida",
        "Reacciones y declaraciones", "El panorama actual", "Qué se viene",
    ],
    "policiales": [
        "Cómo ocurrió", "Lo que se sabe hasta ahora", "El operativo policial",
        "La investigación en curso", "Los detalles del hecho", "Qué dijo la fiscalía",
        "El estado de los implicados", "Las primeras pericias", "La secuencia de los hechos",
    ],
    "deportes": [
        "Así fue el partido", "Los goles y las jugadas", "El rendimiento del equipo",
        "Las declaraciones del DT", "Los números del encuentro", "Qué viene para el equipo",
        "El detalle del marcador", "La figura del partido", "Cómo se dio el resultado",
    ],
    "economia": [
        "Qué implica para los riojanos", "Los números clave", "El impacto económico",
        "Qué dicen los especialistas", "La situación actual", "Las principales medidas",
        "Cómo afecta al bolsillo", "El contexto económico", "Los sectores involucrados",
    ],
    "salud": [
        "Qué recomiendan los médicos", "Los síntomas a tener en cuenta", "Cómo prevenirlo",
        "El sistema de salud riojano", "La situación sanitaria", "Qué dice el ministerio",
        "Los casos registrados", "Las medidas de prevención", "A quiénes afecta más",
    ],
    "educacion": [
        "Qué cambia para los estudiantes", "Los alcances del programa", "Cómo se aplica",
        "Las instituciones involucradas", "El calendario académico", "Qué dicen los docentes",
        "Los objetivos del proyecto", "Quiénes pueden acceder", "El impacto en las escuelas",
    ],
    "cultura": [
        "De qué se trata la propuesta", "Dónde y cuándo", "Quiénes participan",
        "La propuesta cultural", "Los artistas convocados", "El programa completo",
        "Cómo sumarse", "El espíritu de la iniciativa", "La agenda cultural",
    ],
    "espectaculos": [
        "De qué se trata", "Los protagonistas", "Cuándo y dónde verlo",
        "La historia detrás", "Qué dicen los artistas", "El detrás de escena",
        "Los detalles del evento", "La propuesta artística", "Qué esperar",
    ],
    "sociedad": [
        "Qué está pasando", "El impacto en la comunidad", "Quiénes están involucrados",
        "Las causas del problema", "Qué piden los vecinos", "La situación en La Rioja",
        "Cómo afecta a la gente", "Los testimonios", "Qué se puede hacer",
    ],
    "interior": [
        "Qué ocurrió en la región", "El contexto local", "Las localidades afectadas",
        "Qué dice la autoridad local", "El impacto en la comunidad", "Cómo llegó la información",
        "Los vecinos y el hecho", "La situación en el interior", "Qué se sabe desde allí",
    ],
}


@dataclass
class EditorialSection:
    heading: str = ""
    paragraphs: list[str] = field(default_factory=list)
    items: list[str] = field(default_factory=list)


@dataclass
class EditorialResult:
    title: str
    excerpt: str
    lead: str
    source_paragraph: str
    sections: list[EditorialSection] = field(default_factory=list)
    closing_paragraph: str = ""
    key_points: list[str] = field(default_factory=list)
    seo_title: str = ""
    meta_description: str = ""
    social_title: str = ""
    social_description: str = ""
    focus_keyword: str = ""
    tags: list[str] = field(default_factory=list)
    quality_score: float = 0.0
    content_html: str = ""
    fallback_used: bool = False
    warnings: list[str] = field(default_factory=list)
    attempt_count: int = 0
    final_attempt_used: bool = False
    revision_history: list[dict] = field(default_factory=list)


def normalize(value: str) -> str:
    text = unicodedata.normalize("NFD", str(value or ""))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def strip_html(value: str) -> str:
    text = html.unescape(_HTML_RE.sub(" ", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()


def clean_text(value: object, *, max_chars: int | None = None) -> str:
    text = strip_html(str(value or ""))
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    if max_chars and len(text) > max_chars:
        cut = text[: max_chars - 1].rstrip(" ,.;:")
        text = cut + "..."
    return text


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name, "").strip()
    try:
        return int(raw) if raw else default
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name, "").strip()
    try:
        return float(raw) if raw else default
    except ValueError:
        return default


def get_original_paragraphs(noticia: dict) -> list[str]:
    paragraphs: list[str] = []
    for item in noticia.get("parrafos") or []:
        if isinstance(item, str):
            text = clean_text(item)
            if text:
                paragraphs.append(text)
        elif isinstance(item, dict):
            for child in item.get("items") or item.get("paragraphs") or []:
                text = clean_text(child)
                if text:
                    paragraphs.append(text)
    return paragraphs


def category_to_slug(category: str) -> str:
    slug = normalize(category)
    return CATEGORY_SLUGS.get(slug, "sociedad")


def category_to_name(slug: str) -> str:
    return CATEGORY_NAMES.get(slug, "Sociedad")


def news_category(noticia: dict) -> str:
    return clean_text(noticia.get("categoria") or noticia.get("seccion") or "")


def source_display_name(noticia: dict) -> str:
    for raw in (noticia.get("source"), noticia.get("fuente")):
        if raw:
            norm = normalize(str(raw)).replace(" ", "")
            for key, label in _SOURCE_LABELS.items():
                if key.replace(".", "") in norm:
                    return label
            return clean_text(str(raw)).replace("_", " ").title()

    url = str(noticia.get("canonical_url") or noticia.get("url") or "").strip()
    host = urlparse(url).netloc.lower().replace("www.", "")
    if host:
        return _SOURCE_LABELS.get(host, host)
    return "la fuente original"


def _context_bundle_factual_text(noticia: dict) -> str:
    """Texto de respaldo del EditorialContextBundle (Parte 34), si lo hay.

    Estos fragmentos ya tienen provenance propia (archivo propio o fuente
    oficial, ver ``editorial_context/bundle.py``): números/fechas/nombres que
    aparezcan ahí no deben marcarse ``invented_*`` sólo por no estar en el
    scrapeo original.
    """
    bundle = noticia.get("_editorial_context_bundle")
    if not bundle:
        return ""
    return str(bundle.get("factual_basis_text") or "")


def _original_text(noticia: dict) -> str:
    parts = [
        str(noticia.get("titulo") or ""),
        str(noticia.get("titulo_original") or ""),
        news_category(noticia),
        source_display_name(noticia),
    ]
    parts.extend(get_original_paragraphs(noticia))
    context_text = _context_bundle_factual_text(noticia)
    if context_text:
        parts.append(context_text)
    return "\n".join(p for p in parts if p)


def _result_text(result: EditorialResult, *, include_seo: bool = True) -> str:
    parts = [
        result.title,
        result.excerpt,
        result.lead,
        result.source_paragraph,
        result.closing_paragraph,
    ]
    for section in result.sections:
        parts.append(section.heading)
        parts.extend(section.paragraphs)
        parts.extend(section.items)
    if include_seo:
        parts.extend(
            [
                result.seo_title,
                result.meta_description,
                result.social_title,
                result.social_description,
                result.focus_keyword,
                "\n".join(result.tags),
            ]
        )
    return "\n".join(p for p in parts if p)


def _result_factual_text(result: EditorialResult) -> str:
    """Body text where facts must trace back to the source.

    Excludes headings, tags, key_points, and SEO/social fields: those are
    editorial framing the AI is meant to phrase freely, not verbatim claims,
    so checking them for invented numbers/dates/proper nouns only produces
    false positives against creative (but accurate) wording.
    """
    parts = [
        result.title,
        result.excerpt,
        result.lead,
        result.source_paragraph,
        result.closing_paragraph,
    ]
    for section in result.sections:
        parts.extend(section.paragraphs)
        parts.extend(section.items)
    return "\n".join(p for p in parts if p)


def _extract_numbers(text: str, *, include_uno: bool = True) -> set[str]:
    numbers = {
        re.sub(r"\s+", "", m.group(0)).lower()
        for m in _NUMBER_RE.finditer(text or "")
    }
    # El modelo puede expresar "tres autos" como "3 autos". Ambos representan
    # el mismo dato factual y no deben disparar reintentos editoriales falsos.
    # En el texto generado, "uno" casi siempre es pronombre ("uno de los
    # conductores", "cada uno"), no una cifra: con include_uno=False no cuenta.
    normalized_words = re.findall(r"\b[a-z]+\b", normalize(text or ""))
    numbers.update(
        _SPANISH_NUMBER_WORDS[word]
        for word in normalized_words
        if word in _SPANISH_NUMBER_WORDS and (include_uno or word != "uno")
    )
    return numbers


def _extract_dates(text: str) -> set[str]:
    return {normalize(m.group(0)) for m in _DATE_RE.finditer(text or "")}


_CONNECTOR_SPLIT_RE = re.compile(
    r"\s+(?:de|del|la|las|los|y|e|en|san|santa|general)\s+", re.IGNORECASE
)
_ACRONYM_RE = re.compile(r"\b[A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00dc\u00d1]{2,}\b")

_PROPER_NOUN_STOPWORDS = {
    "El",
    "La",
    "Los",
    "Las",
    "Un",
    "Una",
    "En",
    "De",
    "Del",
    "Segun",
    "Seg\u00fan",
    "Que",
    "Qu\u00e9",
    "Como",
    "Con",
    "Para",
    "Por",
    "Este",
    "Esta",
    "Tambien",
    "Tambi\u00e9n",
    "Ademas",
    "Adem\u00e1s",
    "Ambos",
    "Ante",
    "Durante",
    "Detencion",
    "Detenci\u00f3n",
    "Fallecimiento",
    "Tragico",
    "Tr\u00e1gico",
}
_PROPER_NOUN_MONTHS = {m.title() for m in _MONTHS}
_ACRONYM_STOPWORDS = {
    "de",
    "del",
    "la",
    "las",
    "los",
    "y",
    "e",
    "en",
    "san",
    "santa",
    "general",
    "el",
}


def _extract_proper_nouns(text: str) -> set[str]:
    out: set[str] = set()
    for match in _PROPER_RE.finditer(text or ""):
        # Split on connector words so a generic word glued to a real entity
        # (e.g. "Funcionamiento de RIOJA BUS") is judged as two candidates
        # instead of one phrase that must match the source verbatim.
        for chunk in _CONNECTOR_SPLIT_RE.split(match.group(0)):
            candidate = clean_text(chunk).strip(" .,:;")
            if not candidate or candidate in _PROPER_NOUN_STOPWORDS or candidate in _PROPER_NOUN_MONTHS:
                continue
            if len(candidate) <= 2:
                continue
            out.add(candidate)
    return out


def _strip_leading_proper_stopwords(value: str) -> str:
    words = value.split()
    while len(words) > 1 and words[0] in _PROPER_NOUN_STOPWORDS:
        words.pop(0)
    return " ".join(words)


def _acronyms_in(text: str) -> set[str]:
    return {normalize(m.group(0)).replace(" ", "").upper() for m in _ACRONYM_RE.finditer(text or "")}


def _acronym_expansion_matches(candidate: str, acronyms: set[str]) -> bool:
    if not acronyms:
        return False
    words = [w for w in re.split(r"\s+", candidate) if w]
    meaningful = [w for w in words if normalize(w) not in _ACRONYM_STOPWORDS]
    if len(meaningful) < 2:
        return False
    initials = normalize("".join(w[0] for w in meaningful)).replace(" ", "").upper()
    if not initials:
        return False
    return any(acronym.startswith(initials) or initials.startswith(acronym) for acronym in acronyms)


def _is_present(candidate: str, original: str) -> bool:
    candidate_norm = normalize(candidate)
    original_norm = normalize(original)
    return bool(candidate_norm and candidate_norm in original_norm)


_SENTENCE_OPENERS = "¿¡\"'«“‘"


def _match_starts_sentence(text: str, match: re.Match) -> bool:
    # Signos de apertura (¿ ¡ « " “) que preceden a la palabra no cambian si
    # está al comienzo de la oración: se saltean antes de mirar el límite.
    prefix = text[: match.start()].rstrip(" \t").rstrip(_SENTENCE_OPENERS)
    # Un salto de línea separa campos o ítems (título, bajada, viñetas) aunque
    # la línea anterior no termine en punto; se evalúa antes de recortarlo.
    if not prefix or prefix[-1] == "\n":
        return True
    prefix = prefix.rstrip()
    return not prefix or prefix[-1] in ".!?\n"


def _html_warnings(content_html: str) -> list[str]:
    warnings: list[str] = []
    soup = BeautifulSoup(content_html or "", "html.parser")
    for tag in soup.find_all(True):
        if tag.name not in _ALLOWED_TAGS:
            warnings.append(f"disallowed_html_tag:{tag.name}")
            continue
        attrs = dict(tag.attrs)
        classes = attrs.pop("class", [])
        if isinstance(classes, str):
            classes = [classes]
        allowed_classes = _ALLOWED_CLASS_ATTRS.get(tag.name, set())
        for class_name in classes:
            if class_name not in allowed_classes:
                warnings.append(f"disallowed_html_class:{tag.name}.{class_name}")
        for attr in attrs:
            warnings.append(f"disallowed_html_attr:{tag.name}.{attr}")
    return warnings


def _similarity_warnings(result: EditorialResult, noticia: dict) -> list[str]:
    original_paragraphs = [normalize(p) for p in get_original_paragraphs(noticia) if len(p) >= 80]
    output_paragraphs: list[str] = []
    if result.lead:
        output_paragraphs.append(result.lead)
    for section in result.sections:
        output_paragraphs.extend(section.paragraphs)
    if result.closing_paragraph:
        output_paragraphs.append(result.closing_paragraph)

    warnings: list[str] = []
    for paragraph in output_paragraphs:
        norm = normalize(paragraph)
        if len(norm) < 80:
            continue
        if any(SequenceMatcher(None, norm, original).ratio() >= 0.965 for original in original_paragraphs):
            warnings.append("linear_paraphrase_detected")
            break

    original = normalize(" ".join(get_original_paragraphs(noticia)))[:7000]
    output = normalize(" ".join(output_paragraphs))[:7000]
    if len(original) >= 250 and len(output) >= 250:
        ratio = SequenceMatcher(None, output, original).ratio()
        if ratio >= 0.92:
            warnings.append(f"copy_paste_similarity:{ratio:.2f}")
    return warnings


def _judicial_warnings(result: EditorialResult, noticia: dict) -> list[str]:
    category = category_to_slug(news_category(noticia))
    original = normalize(_original_text(noticia))
    output = normalize(_result_text(result))
    if category != "policiales" and not any(
        marker in original
        for marker in ("denuncia", "investigacion", "investigacion judicial", "imputacion", "fiscalia")
    ):
        return []

    risky_claims = (
        "es culpable",
        "fue culpable",
        "autor del hecho",
        "autora del hecho",
        "cometio el delito",
        "cometio el crimen",
        "asesino a",
        "robo a",
    )
    return [
        f"unsafe_judicial_claim:{claim}"
        for claim in risky_claims
        if claim in output and claim not in original
    ]


# ── Referencias temporales (caso Anguinán, 13/11/2026: la fuente decía "este
# viernes" y la nota publicó "este domingo") ────────────────────────────────
# Distingue la fecha de publicación de la fuente (``fecha``) de la fecha de
# redacción (hoy, hora argentina). Un día de la semana sólo se acepta si está
# en la fuente o se deduce de su fecha; "hoy"/"ayer"/"anoche" sólo si la fuente
# los usa y se redacta el mismo día en que se publicó la fuente.
_WEEKDAY_KEYS = tuple(normalize(d) for d in DIAS)
_WEEKDAY_RE = re.compile(r"\b(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\b", re.IGNORECASE)
_RELATIVE_DAY_RE = re.compile(
    r"\b(hoy|ayer|anteayer|anoche|antenoche|esta\s+(?:ma[nñ]ana|tarde|noche|madrugada))\b", re.IGNORECASE
)
_ABS_DAY_MONTH_RE = re.compile(r"\b(\d{1,2})\s+de\s+(" + "|".join(_MONTHS) + r")\b", re.IGNORECASE)
_MONTH_NUMBER = {name: i + 1 for i, name in enumerate(
    ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre")
)}
_MONTH_NUMBER["setiembre"] = 9
_RELATIVE_OFFSET = {"hoy": 0, "esta manana": 0, "esta tarde": 0, "esta noche": 0, "esta madrugada": 0,
                    "ayer": 1, "anoche": 1, "anteayer": 2, "antenoche": 2}


def _source_date(noticia: dict) -> date | None:
    """Fecha de publicación de la fuente (``YYYY-MM-DD``); ``None`` si no se sabe."""
    raw = str(noticia.get("fecha") or "").strip()[:10]
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


def _relative_key(match_text: str) -> str:
    return normalize(match_text)


def _allowed_weekdays(original: str, source_day: date | None) -> set[str]:
    allowed = {normalize(m.group(1)) for m in _WEEKDAY_RE.finditer(original)}
    if source_day is None:
        return allowed
    for m in _RELATIVE_DAY_RE.finditer(original):
        offset = _RELATIVE_OFFSET.get(_relative_key(m.group(1)))
        if offset is not None:
            allowed.add(_WEEKDAY_KEYS[(source_day - timedelta(days=offset)).weekday()])
    for m in _ABS_DAY_MONTH_RE.finditer(original):
        month = _MONTH_NUMBER[normalize(m.group(2))]
        try:
            day = date(source_day.year, month, int(m.group(1)))
        except ValueError:
            continue
        if day - source_day > timedelta(days=200):  # "28 de diciembre" en una nota de enero
            day = date(source_day.year - 1, month, day.day)
        allowed.add(_WEEKDAY_KEYS[day.weekday()])
    return allowed


def temporal_context(noticia: dict, *, today: date | None = None) -> dict | None:
    """Fechas explícitas para la redacción: publicación de la fuente y redacción."""
    source_day = _source_date(noticia)
    if source_day is None:
        return None
    today = today or today_ar()
    return {
        "fecha_publicacion_fuente": f"{DIAS[source_day.weekday()]} {source_day:%d/%m/%Y}",
        "fecha_redaccion": f"{DIAS[today.weekday()]} {today:%d/%m/%Y}",
        "zona_horaria": "America/Argentina/Buenos_Aires (UTC-3)",
    }


def _temporal_warnings(result: EditorialResult, noticia: dict, *, today: date | None = None) -> list[str]:
    original = _original_text(noticia)
    output = _result_factual_text(result)
    source_day = _source_date(noticia)
    today = today or today_ar()
    warnings: list[str] = []
    allowed = _allowed_weekdays(original, source_day)
    for weekday in sorted({normalize(m.group(1)) for m in _WEEKDAY_RE.finditer(output)}):
        if weekday not in allowed:
            warnings.append(f"invented_weekday:{weekday}")
    original_relative = {_relative_key(m.group(1)) for m in _RELATIVE_DAY_RE.finditer(original)}
    for rel in sorted({_relative_key(m.group(1)) for m in _RELATIVE_DAY_RE.finditer(output)}):
        if rel not in original_relative:
            warnings.append(f"invented_relative_day:{rel}")
        elif source_day is not None and source_day != today:
            warnings.append(f"stale_relative_day:{rel}")
    return warnings


def validate_editorial_result(
    result: EditorialResult,
    noticia: dict,
    *,
    check_similarity: bool = True,
) -> list[str]:
    original = _original_text(noticia)
    output = _result_factual_text(result)
    warnings: list[str] = []
    if intent.active(noticia):
        original = intent.source_text(noticia)
        output = _result_text(result) + "\n" + "\n".join(result.key_points)
        for field in (result.title, result.social_title, result.seo_title):
            warnings.extend("evidence:" + issue for issue in intent.warnings(noticia, field))
        warnings.extend("evidence:" + issue for issue in intent.warnings(noticia, output, headline=False))

    original_numbers = _extract_numbers(original)
    for number in sorted(_extract_numbers(output, include_uno=False)):
        if number not in original_numbers:
            warnings.append(f"invented_number:{number}")

    original_dates = _extract_dates(original)
    for date in sorted(_extract_dates(output)):
        if date not in original_dates:
            warnings.append(f"invented_date:{date}")

    allowed_names = {
        source_display_name(noticia),
        "La Voz Riojana",
        "Redaccion La Voz Riojana",
        "Redacci\u00f3n La Voz Riojana",
    }

    def _name_is_allowed(name: str, acronyms: set[str]) -> bool:
        if _is_present(name, original):
            return True
        if any(_is_present(name, allowed) or _is_present(allowed, name) for allowed in allowed_names):
            return True
        # A name that just spells out an acronym already present in the
        # source (e.g. "Agencia Estatal de Meteorolog\u00eda" for "AEMET") is a
        # clarification, not an invented fact.
        return _acronym_expansion_matches(name, acronyms)

    original_acronyms = _acronyms_in(original)
    seen_warnings: set[str] = set()
    for match in _PROPER_RE.finditer(output):
        whole = clean_text(match.group(0)).strip(" .,:;")
        # Una sola palabra con mayúscula al comienzo de oración puede ser un
        # verbo o sustantivo editorial ("Avanza", "Están", "Fallecimiento").
        # Los nombres de varias palabras, acrónimos y entidades dentro de la
        # oración continúan sujetos a la validación factual.
        if (
            len(whole.split()) == 1
            and not whole.isupper()
            and _match_starts_sentence(output, match)
        ):
            continue
        if whole and _name_is_allowed(whole, original_acronyms):
            continue
        for chunk in _CONNECTOR_SPLIT_RE.split(match.group(0)):
            name = _strip_leading_proper_stopwords(
                clean_text(chunk).strip(" .,:;")
            )
            if not name or name in _PROPER_NOUN_STOPWORDS or name in _PROPER_NOUN_MONTHS:
                continue
            if len(name) <= 2 or name in seen_warnings:
                continue
            if _name_is_allowed(name, original_acronyms):
                continue
            seen_warnings.add(name)
            warnings.append(f"invented_proper_noun:{name}")

    warnings.extend(_temporal_warnings(result, noticia))
    warnings.extend(_judicial_warnings(result, noticia))
    warnings.extend(_html_warnings(result.content_html))
    if check_similarity:
        warnings.extend(_similarity_warnings(result, noticia))
    return warnings


def _paragraph_excerpt(paragraphs: list[str], title: str, *, max_chars: int = 210) -> str:
    source = paragraphs[0] if paragraphs else title
    return clean_text(source, max_chars=max_chars)


def _source_paragraph(noticia: dict, paragraphs: list[str]) -> str:
    source = source_display_name(noticia)
    detail = clean_text(paragraphs[0] if paragraphs else noticia.get("titulo", ""), max_chars=180)
    if detail:
        return f"Seg\u00fan public\u00f3 {source}, {detail}"
    return f"Seg\u00fan public\u00f3 {source}, la informacion surge de la publicacion original."


def _pick_h2(seccion: str, used: set[str]) -> str:
    pool = _H2_POOL.get(normalize(seccion), []) + list(_SAFE_H2)
    available = [h for h in pool if h not in used]
    if not available:
        available = pool or list(_SAFE_H2)
    choice = random.choice(available)
    used.add(choice)
    return choice


def _group_sections(paragraphs: list[str], seccion: str = "") -> list[EditorialSection]:
    if not paragraphs:
        return []
    body = paragraphs[1:] if len(paragraphs) > 1 else paragraphs
    if not body:
        body = paragraphs
    used: set[str] = set()
    if len(body) <= 3:
        return [EditorialSection(heading=_pick_h2(seccion, used), paragraphs=body)]
    sections: list[EditorialSection] = []
    chunk_size = max(2, (len(body) + 1) // 2)
    for index in range(0, len(body), chunk_size):
        chunk = body[index : index + chunk_size]
        if chunk:
            sections.append(EditorialSection(heading=_pick_h2(seccion, used), paragraphs=chunk))
    return sections


def _derive_key_points(noticia: dict, tags: list[str]) -> list[str]:
    candidates: list[str] = []
    for tag in tags:
        if len(tag.split()) <= 3:
            candidates.append(tag)
    hashtag = str(noticia.get("hashtag_localidad") or "").replace("#", "").strip()
    if hashtag:
        candidates.append(hashtag)
    category_tag = _CATEGORY_TAGS.get(category_to_slug(news_category(noticia)))
    if category_tag:
        candidates.append(category_tag)
    for name in sorted(_extract_proper_nouns(_original_text(noticia))):
        if 1 <= len(name.split()) <= 3:
            candidates.append(name)

    out: list[str] = []
    seen: set[str] = set()
    for candidate in candidates:
        clean = clean_text(candidate, max_chars=32).strip(" #.,;:")
        norm = normalize(clean)
        if not norm or norm in seen or norm in _LOW_QUALITY_TAGS:
            continue
        seen.add(norm)
        out.append(clean)
        if len(out) >= 4:
            break
    return out


def _clean_tags(candidates: list[str], noticia: dict, *, max_tags: int = 6) -> list[str]:
    evidence = normalize(_original_text(noticia))
    category_slug = category_to_slug(news_category(noticia))
    out: list[str] = []
    seen: set[str] = set()

    def add(tag: str, *, require_evidence: bool = True) -> None:
        clean = clean_text(tag, max_chars=40).strip(" #.,;:")
        norm = normalize(clean)
        if not norm or norm in seen or norm in _LOW_QUALITY_TAGS:
            return
        if require_evidence and norm not in evidence:
            return
        seen.add(norm)
        out.append(clean)

    for tag in candidates:
        add(tag)
        if len(out) >= max_tags:
            return out[:max_tags]

    category_tag = _CATEGORY_TAGS.get(category_slug)
    if category_tag:
        add(category_tag, require_evidence=False)

    hashtag = str(noticia.get("hashtag_localidad") or "").replace("#", "").strip()
    if hashtag:
        add(hashtag, require_evidence=False)

    for tag in _TOPIC_TAGS:
        add(tag)
        if len(out) >= max_tags:
            break
    return out[:max_tags]


def render_editorial_html(result: EditorialResult) -> str:
    blocks: list[str] = []

    def esc(value: str) -> str:
        text = re.sub(r"\s+", " ", str(value or "")).strip()
        return html.escape(text, quote=True)

    if result.lead:
        blocks.append(f'<p class="lr-lead">{esc(result.lead)}</p>')
    if result.source_paragraph:
        blocks.append(f'<p class="lr-source">{esc(result.source_paragraph)}</p>')
    if result.key_points:
        chips = "".join(f"<span>{esc(point)}</span>" for point in result.key_points[:4] if clean_text(point))
        if chips:
            blocks.append(f'<div class="lr-key-points">{chips}</div>')
    for section in result.sections:
        if section.heading:
            blocks.append(f"<h2>{esc(section.heading)}</h2>")
        for paragraph in section.paragraphs:
            if paragraph:
                blocks.append(f"<p>{esc(paragraph)}</p>")
        if section.items:
            items = "".join(f"<li>{esc(item)}</li>" for item in section.items if clean_text(item))
            if items:
                blocks.append(f"<ul>{items}</ul>")
    if result.closing_paragraph:
        blocks.append(f"<p>{esc(result.closing_paragraph)}</p>")

    result.content_html = "\n".join(blocks)
    return result.content_html


def build_fallback_editorial(noticia: dict, warnings: list[str] | None = None) -> EditorialResult:
    paragraphs = get_original_paragraphs(noticia)
    title = clean_text(noticia.get("titulo") or noticia.get("titulo_original") or "Noticia", max_chars=150)
    tags = _clean_tags([], noticia)
    result = EditorialResult(
        title=title,
        excerpt=_paragraph_excerpt(paragraphs, title),
        lead=paragraphs[0] if paragraphs else title,
        source_paragraph=_source_paragraph(noticia, paragraphs),
        sections=_group_sections(paragraphs, noticia.get("seccion", "")),
        closing_paragraph="",
        key_points=[],
        seo_title=clean_text(title, max_chars=70),
        meta_description=_paragraph_excerpt(paragraphs, title, max_chars=160),
        social_title=clean_text(title, max_chars=90),
        social_description=_paragraph_excerpt(paragraphs, title, max_chars=160),
        focus_keyword=tags[0] if tags else clean_text(title.split(":")[0], max_chars=40),
        tags=tags,
        quality_score=0.0,
        fallback_used=True,
        warnings=list(warnings or []),
    )
    result.key_points = _derive_key_points(noticia, result.tags)
    if intent.active(noticia):
        result.sections = []
        result.key_points = []
        result.title = noticia["editorial_card"]["headline"]
        result.lead = result.title
        result.source_paragraph = ""
    render_editorial_html(result)
    return result


def _normalize_sections(raw_sections: object) -> list[EditorialSection]:
    sections: list[EditorialSection] = []
    if not isinstance(raw_sections, list):
        return sections
    for raw in raw_sections:
        if isinstance(raw, str):
            text = clean_text(raw)
            if text:
                sections.append(EditorialSection(paragraphs=[text]))
            continue
        if not isinstance(raw, dict):
            continue
        paragraphs = [clean_text(p) for p in raw.get("paragraphs") or raw.get("parrafos") or []]
        items = [clean_text(i) for i in raw.get("items") or raw.get("bullets") or []]
        section = EditorialSection(
            heading=clean_text(raw.get("heading") or raw.get("title") or raw.get("titulo"), max_chars=90),
            paragraphs=[p for p in paragraphs if p],
            items=[i for i in items if i],
        )
        if section.heading or section.paragraphs or section.items:
            sections.append(section)
    return sections


def _quality_score(value: object) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.0
    if score > 1.0:
        score = score / 10.0
    return max(0.0, min(1.0, score))


def _distribute_closing(data: dict) -> dict:
    """Reubicar oraciones completas en el cuerpo sin acortar ni saltear validaciones."""
    closing = data.get("closing_paragraph")
    sections = data.get("sections", [])
    if (not isinstance(closing, str) or not 420 < len(closing) <= 840 or
            not isinstance(sections, list) or "<" in closing):
        return data
    for boundary in re.finditer(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡])", closing):
        body, end = closing[:boundary.start()], closing[boundary.end():]
        if len(body) <= 420 and len(end) <= 420:
            return dict(data, sections=[*sections, {"paragraphs":[body]}], closing_paragraph=end)
    return data


def _result_from_ai_payload(data: dict, noticia: dict) -> EditorialResult:
    if intent.active(noticia):
        data = _distribute_closing(data)
        limits = dict(title=100, excerpt=240, lead=420, source_paragraph=260, closing_paragraph=420,
                      seo_title=90, meta_description=180, social_title=80, social_description=180, focus_keyword=50)
        for k, n in limits.items():
            value = data.get(k, "")
            if not isinstance(value, str) or len(value) > n or "<" in value:
                raise ValueError("Campo web inválido")
        if len(data.get("excerpt","").strip()) < 20 or not data.get("lead","").strip() or not data.get("title","").strip():
            raise ValueError("Falta información para la nota")
        if not data.get("social_title") and len(data["title"]) > 80:
            raise ValueError("Falta título gráfico")
        if not data.get("seo_title") and len(data["title"]) > 90:
            raise ValueError("Falta título SEO")
        for key in ("tags","key_points","sections"):
            if not isinstance(data.get(key, []), list):
                raise ValueError("Lista inválida")
        if any(not isinstance(x,str) or len(x)>32 for x in data.get("key_points",[])) or any(
                not isinstance(x,str) for x in data.get("tags",[])):
            raise ValueError("Etiqueta inválida")
        for section in data.get("sections",[]):
            if (not isinstance(section,dict) or not (section.get("paragraphs") or section.get("items"))
                    or not isinstance(section.get("heading",""),str)
                    or len(section.get("heading",""))>90
                    or any(not isinstance(section.get(k,[]),list) or
                           any(not isinstance(x,str) for x in section.get(k,[])) for k in ("paragraphs","items"))):
                raise ValueError("Sección inválida")
    paragraphs = get_original_paragraphs(noticia)
    title = clean_text(data.get("title") or noticia.get("titulo") or "", max_chars=150)
    tags = _clean_tags([str(t) for t in data.get("tags") or []], noticia)
    result = EditorialResult(
        title=title,
        excerpt=clean_text(data.get("excerpt") or _paragraph_excerpt(paragraphs, title), max_chars=240),
        lead=clean_text(data.get("lead") or (paragraphs[0] if paragraphs else title), max_chars=420),
        source_paragraph=clean_text(data.get("source_paragraph") or "", max_chars=260),
        sections=_normalize_sections(data.get("sections")),
        closing_paragraph=clean_text(data.get("closing_paragraph") or "", max_chars=420),
        key_points=[clean_text(kp, max_chars=32) for kp in data.get("key_points") or [] if clean_text(kp)],
        seo_title=clean_text(data.get("seo_title") or title, max_chars=90),
        meta_description=clean_text(data.get("meta_description") or data.get("seo_description") or "", max_chars=180),
        social_title=clean_text(data.get("social_title") or data.get("og_title") or title, max_chars=120),
        social_description=clean_text(
            data.get("social_description") or data.get("og_description") or "", max_chars=180
        ),
        focus_keyword=clean_text(data.get("focus_keyword") or "", max_chars=50),
        tags=tags,
        quality_score=_quality_score(data.get("quality_score")),
    )
    if not result.source_paragraph and not intent.active(noticia):
        result.source_paragraph = _source_paragraph(noticia, paragraphs)
    if not result.sections and not intent.active(noticia):
        result.sections = _group_sections(paragraphs, noticia.get("seccion", ""))
    if not result.meta_description and intent.active(noticia):
        result.meta_description = result.excerpt if len(result.excerpt) <= 180 else result.title
    if not result.meta_description:
        result.meta_description = _paragraph_excerpt(paragraphs, title, max_chars=160)
    if not result.social_description:
        result.social_description = result.meta_description
    if not result.focus_keyword:
        result.focus_keyword = tags[0] if tags else clean_text(title.split(":")[0], max_chars=40)
    repaired_points = _derive_key_points(noticia, result.tags)
    result.key_points = [kp for kp in result.key_points if normalize(kp) in normalize(_original_text(noticia))]
    if len(result.key_points) < 2 and not intent.active(noticia):
        result.key_points = repaired_points
    render_editorial_html(result)
    return result


from utils import editorial_intent as intent

_SYSTEM_PROMPT = intent.CORE + """
El cuerpo debe entenderse sin bajada ni metadatos. Abrí con sujeto, acción y alcance.
Desarrollá en el cuerpo los demás hechos útiles, incluidos requisitos, excepciones, plazos
y qué queda pendiente. Si hay varios aspectos, agrupá el desarrollo en párrafos y secciones
según la pregunta que resuelven, con transiciones naturales. No encierres información clave
solo en tags, puntos clave, bajada o SEO. Reservá la breve para fuentes de un solo dato.
Una fecha de publicación no prueba la fecha del hecho. No atribuyas declaraciones al medio.
El título comunica lo nuevo, la bajada amplía y el lead precisa. Omití cierres repetidos.
Solo agregá secciones con función concreta y subtítulos específicos. No uses títulos de
relleno como Qué se sabe o El contexto. Puntos clave solo si permiten actuar o comparar.
Antecedentes imprescindibles pueden ocupar una sección completa con fecha, atribución,
vínculo explícito y límites. El archivo no confirma hechos actuales ni vigencia. No uses
contexto sin verificar o sin relación. No atribuyas trabajo propio a una reescritura.
Datos requieren fuente primaria, período, método, unidad, denominador y límites. La revisión
de investigaciones es humana. SEO y redes conservan hechos, reservas y rectificaciones.
Devolvé solo JSON. Cadenas title (8-100), excerpt (20-240), lead (hasta 420),
source_paragraph (hasta 260), closing_paragraph (420), seo_title (90), meta_description (180),
social_title (80), social_description (180), focus_keyword (50). Listas de cadenas tags,
key_points (opcional, hasta tres palabras por punto y 32 caracteres), sections (objetos con heading hasta 90 y listas de cadenas
paragraphs e items). Usá listas o cadenas vacías en los campos opcionales sin evidencia.
Dejá source_paragraph vacío salvo que exista una atribución explícita en los párrafos.
En notas sin una lista imprescindible, usá key_points vacío. En excerpt contá un detalle
concreto que complemente el lead para quien lee en redes. No uses frases promocionales.
No agregues fechas de redacción ni de publicación a la salida. Ante material breve
preferí campos opcionales vacíos a repetir datos. Texto plano. No te asignes una nota de calidad."""
_LEGACY_SYSTEM_PROMPT = """
Sos editor web de La Voz Riojana. Devolve solo JSON valido, sin markdown.
No escribas HTML. No inventes cifras, fechas, nombres, instituciones, lugares ni contexto.
Si el texto habla de denuncias, investigacion, imputacion o causa judicial, no afirmes culpabilidad.
En title y social_title, el lector ya sabe que la noticia es de La Rioja: no agregues
"de La Rioja", "riojano/a" ni "en la provincia" salvo que haga falta para distinguirla
de un hecho nacional. Titulo directo y llamativo: el hecho mas fuerte primero, verbo
en voz activa, lenguaje de todos los dias, sin formulas de expediente ("abrio un
sumario administrativo", "se llevo a cabo", "en el marco de") y sin sensacionalismo.

Campos obligatorios:
title, excerpt, lead, source_paragraph, sections, closing_paragraph, key_points,
seo_title, meta_description, social_title, social_description, focus_keyword,
quality_score, tags.

sections debe ser una lista de objetos con heading, paragraphs y opcionalmente items.
Los headings deben ser concretos y estar basados en la noticia.
key_points y tags deben salir de datos visibles en la noticia.

Si el mensaje incluye "archive_context" y/o "official_context", son antecedentes
reales ya verificados (archivo propio de La Voz Riojana o una fuente oficial),
no los inventaste vos. Podes usarlos SOLO si ayudan a entender el hecho actual
de hoy, con una mencion breve (una oracion, no un parrafo largo) y atribuida
cuando corresponda (por ejemplo "segun informo la Policia..." o "en junio se
habia anunciado..."). La noticia actual siempre es el centro: nunca empieces
la nota por el antecedente ni conviertas la nota en un resumen historico. Si
"archive_context"/"official_context" no aportan nada util a este hecho
puntual, ignoralos por completo. Nunca agregues menciones a organismos,
ministerios o al gobierno provincial que no figuren en la noticia original:
"official_context" solo se usa si habla del mismo hecho o del mismo organismo
que ya aparece en la noticia. "enrichment_hints" (si viene) son datos
puntuales ya verificados (cifras, proximos pasos): podes citarlos tal cual
estan si suman, nunca los reformules inventando numeros nuevos. No repitas
subtitulos tecnicos como "CONTEXTO"/"IMPACTO"/"DATOS": si agregas una seccion
de antecedente, dale un titulo editorial normal (por ejemplo "Antecedentes").

Fechas: "contexto_temporal" trae la fecha de publicacion de la fuente y la de
hoy (hora argentina). No son la fecha del hecho. Usa solo las referencias
temporales de la fuente ("este viernes", "el martes 10"). No agregues dias de
la semana, "hoy", "ayer" ni "anoche" que no esten en la fuente. Si la fuente
dice "hoy" o "ayer" y hoy es otro dia, cambialo por el dia de la semana que
corresponde a la fecha de publicacion de la fuente. Si la fuente no dice cuando
paso, no lo inventes. Un "official_context" rotulado como antecedente nunca
confirma el hecho actual.

Si el mensaje incluye "source_rules", son reglas de la fuente y tienen prioridad
sobre el estilo general.
""".strip()


def _feedback_for_warnings(warnings: list[str], *, min_score: float) -> str:
    directives: list[str] = []
    factual_prefixes = ("invented_number", "invented_date", "invented_proper_noun")

    if any(w.startswith(factual_prefixes) for w in warnings):
        invented = ", ".join(
            warning.split(":", 1)[1]
            for warning in warnings
            if warning.startswith(factual_prefixes) and ":" in warning
        )
        directives.append(
            "Elimina o reemplaza estos datos no comprobados por expresiones literales de la fuente: "
            f"{invented}."
        )
    if any("linear_paraphrase" in w or "copy_paste_similarity" in w for w in warnings):
        directives.append(
            "Reorganiza el contenido por ejes, cambia el orden y la estructura de las oraciones, "
            "y condensa repeticiones sin alterar los hechos."
        )
    temporal_prefixes = ("invented_weekday", "invented_relative_day", "stale_relative_day")
    if any(w.startswith(temporal_prefixes) for w in warnings):
        directives.append(
            "Corregi las referencias temporales senaladas: usa solo dias que figuren en la fuente o que "
            "se deduzcan de contexto_temporal.fecha_publicacion_fuente (si la fuente dice 'ayer' y se "
            "publico el viernes, el hecho fue el jueves). Si la fecha de redaccion es distinta a la de "
            "la fuente, no uses 'hoy', 'ayer' ni 'anoche': escribi el dia de la semana. Si no se sabe "
            "cuando ocurrio, no lo indiques."
        )
    if any(w.startswith("quality_score_below_threshold") for w in warnings):
        directives.append(
            f"Mejora claridad, estructura, SEO y precision hasta superar {min_score:.2f}, "
            "sin agregar datos."
        )
    if any(w.startswith("disallowed_html_") for w in warnings):
        directives.append("Devuelve texto JSON sin HTML, atributos, scripts ni etiquetas.")
    if any(w.startswith("unsafe_judicial_claim") for w in warnings):
        directives.append(
            "No afirmes culpabilidad: atribui denuncias e investigaciones y usa lenguaje condicional."
        )
    if "revision_no_material_change" in warnings:
        directives.append(
            "El intento anterior no tuvo cambios materiales: modifica de forma visible los campos "
            "observados, en especial titulo, lead, secciones y metadatos señalados."
        )
    if not directives:
        directives.append("Corregi todos los puntos observados sin inventar datos.")

    return " ".join(directives) + f" Warnings exactos: {'; '.join(warnings)}"


def _quality_warnings(result: EditorialResult, *, min_score: float, item=None) -> list[str]:
    if item and intent.active(item):
        blocks = [result.lead, result.excerpt, result.closing_paragraph, result.source_paragraph]
        for section in result.sections:
            if normalize(section.heading) in {"que se sabe", "el contexto", "mas detalles"}:
                return ["evidence:generic_heading"]
            blocks += section.paragraphs + section.items
        blocks = [normalize(s).rstrip(".") for s in blocks if s]
        return ["evidence:duplicate_block"] if len(set(blocks)) != len(blocks) else []
    if result.quality_score < min_score:
        return [f"quality_score_below_threshold:{result.quality_score:.2f}"]
    return []


def _editorial_feedback_snapshot(result: EditorialResult) -> dict:
    return {
        "title": result.title,
        "excerpt": result.excerpt,
        "lead": result.lead,
        "source_paragraph": result.source_paragraph,
        "sections": [
            {
                "heading": section.heading,
                "paragraphs": list(section.paragraphs),
                "items": list(section.items),
            }
            for section in result.sections
        ],
        "closing_paragraph": result.closing_paragraph,
        "seo_title": result.seo_title,
        "meta_description": result.meta_description,
        "social_title": result.social_title,
        "social_description": result.social_description,
        "focus_keyword": result.focus_keyword,
        "quality_score": result.quality_score,
        "tags": list(result.tags),
    }


def _changed_revision_fields(previous: dict | None, current: dict) -> list[str]:
    if not previous:
        return []
    changed: list[str] = []
    for key in sorted(set(previous) | set(current)):
        before = json.dumps(previous.get(key), ensure_ascii=False, sort_keys=True)
        after = json.dumps(current.get(key), ensure_ascii=False, sort_keys=True)
        if normalize(before) != normalize(after):
            changed.append(key)
    return changed


_MATERIAL_REVISION_FIELDS = {
    "title",
    "excerpt",
    "lead",
    "source_paragraph",
    "sections",
    "closing_paragraph",
    "seo_title",
    "meta_description",
    "social_title",
    "social_description",
}


def _hard_editorial_warnings(warnings: list[str]) -> list[str]:
    prefixes = (
        "evidence:",
        "invented_number:",
        "invented_date:",
        "invented_proper_noun:",
        "invented_weekday:",
        "invented_relative_day:",
        "stale_relative_day:",
        "unsafe_judicial_claim:",
        "disallowed_html_",
    )
    return [warning for warning in warnings if warning.startswith(prefixes)]


_EDITORIAL_PAUSE = {}


def _call_ai_enricher(
    noticia: dict,
    *,
    feedback: str | None = None,
    previous_attempt: dict | None = None,
) -> dict:
    from utils.ai_client import chat_completion

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "PENDIENTE":
        raise RuntimeError("GEMINI_API_KEY no configurada")

    model = os.getenv("EDITORIAL_ENRICHER_MODEL", os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"))
    timeout = float(os.getenv("GEMINI_TIMEOUT", "60"))
    retry_count = _env_int("GEMINI_RETRY_COUNT", 3)
    retry_sleep = _env_float("GEMINI_RETRY_SLEEP", 2.0)

    user_payload = {
        "titulo": noticia.get("titulo") or noticia.get("titulo_original") or "",
        "seccion": news_category(noticia),
        "source": source_display_name(noticia),
        "url": noticia.get("canonical_url") or noticia.get("url") or "",
        "parrafos": get_original_paragraphs(noticia)[:12],
    }
    temporal = temporal_context(noticia)
    if temporal:
        user_payload["contexto_temporal"] = temporal
    if is_judicial(noticia):
        user_payload["source_rules"] = JUDICIAL_RULES
    if feedback:
        user_payload["revision_feedback"] = feedback
    if previous_attempt:
        user_payload["previous_attempt"] = previous_attempt

    context_bundle = noticia.get("_editorial_context_bundle")
    if context_bundle:
        prompt_fragment = context_bundle.get("prompt_fragment") or {}
        for key in ("archive_context", "official_context", "enrichment_hints", "context_depth"):
            if prompt_fragment.get(key):
                user_payload[key] = prompt_fragment[key]

    system = _LEGACY_SYSTEM_PROMPT
    if intent.active(noticia):
        card = noticia["editorial_card"]
        system = _SYSTEM_PROMPT + "\n" + intent.profile(card)
        user_payload["parrafos"] = [x["text"] for x in card["material"]["excerpts"]]
        user_payload["titulo"] = card["material"]["original"]
        user_payload["hechos"] = {k:card[k] for k in ("topic","eventPlaces","geographicScope","factRefs","revision")}
        user_payload["fechaFuente"] = card["material"].get("published")
        user_payload["fechaHecho"] = card["material"].get("eventDate")
        for key in ("archive_context","official_context","enrichment_hints","context_depth","contexto_temporal"):
            user_payload.pop(key,None)
        official = ((context_bundle or {}).get("prompt_fragment") or {}).get("official_context")
        if isinstance(official,str) and official and official in intent.source_text(noticia):
            user_payload["coincidencia_oficial"] = official
        if intent.background(noticia):
            user_payload["antecedente_verificado"] = intent.background(noticia)
        if feedback:
            user_payload["revision_feedback"] = "Corregí el hecho indicado, sin relleno ni cambios cosméticos. " + feedback
    article_id = str(noticia.get("web_queue_key") or noticia.get("meta_queue_key") or noticia.get("dedup_key") or "")

    bounded = os.getenv("WEB_EDITORIAL_RETRIES_V2") == "true"
    if bounded:
        if time.monotonic() < _EDITORIAL_PAUSE.get(model, 0):
            raise RuntimeError("Modelo editorial en pausa")
        retry_count = min(3, max(1, retry_count))
    last_error: Exception | None = None
    for attempt in range(1, retry_count + 1):
        try:
            content = chat_completion(
                attempt=attempt,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
                ],
                model=model,
                api_key=api_key,
                # Una revisión necesita variación estructural real. La validación
                # factual posterior sigue siendo autoritativa.
                temperature=0.55 if feedback else 0.35,
                max_tokens=1800,
                timeout=timeout,
                json_mode=True,
                stage="editorial_enricher",
                article_id=article_id,
            )
            return json.loads(content or "{}")
        except Exception as exc:
            last_error = exc
            logger.warning("Falló el intento editorial %s/%s (%s)", attempt, retry_count, type(exc).__name__)
            code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
            if str(code) in {"400", "401", "403", "404", "422"}:
                if bounded and str(code) in {"401", "403"}:
                    _EDITORIAL_PAUSE[model] = time.monotonic() + 300
                break
            if bounded:
                import random
                if str(code) not in {"429", "500", "502", "503", "504"} and not isinstance(exc, (TimeoutError, ConnectionError)):
                    break
                if attempt >= retry_count or str(code) == "429":
                    headers = getattr(getattr(exc, "response", None), "headers", {}) or {}
                    delay = str(headers.get("Retry-After", ""))
                    wait = int(delay) if delay.isdecimal() and len(delay) < 10 else 60
                    _EDITORIAL_PAUSE[model] = time.monotonic() + max(60, wait)
                    break
                time.sleep(random.uniform(0, min(30, max(0, retry_sleep) * 2 ** (attempt - 1))))
            elif attempt < retry_count:
                time.sleep(retry_sleep)
    raise RuntimeError("Falló la generación editorial") from last_error


def _web_generation_key(noticia):
    import hashlib
    from utils.social_time import now_ar

    model = os.getenv("EDITORIAL_ENRICHER_MODEL", os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"))
    settings = [os.getenv(k) for k in ("EDITORIAL_ENRICHER_MIN_SCORE", "EDITORIAL_ENRICHER_MAX_REVISIONS",
                                       "EDITORIAL_FINAL_ATTEMPT_ACTION", "EDITORIAL_TITLE_GUARD")]
    material = ["editorial_enricher:web:es-AR:v1", model, settings, 0.35, 0.55, 1800,
                _LEGACY_SYSTEM_PROMPT, JUDICIAL_RULES, now_ar().date().isoformat(), noticia]
    if intent.active(noticia):
        card = noticia["editorial_card"]
        material[-1] = {k:noticia.get(k) for k in ("editorial_card","rights","license","context_verified",
            "editorialV1","guide","fecha","event_update","_editorial_context_bundle","parrafos","source","categoria")}
        material[-1]["_editorial_context_bundle"] = ((noticia.get("_editorial_context_bundle") or {})
            .get("prompt_fragment") or {}).get("official_context")
        material[-4] = [_SYSTEM_PROMPT, intent.profile(card), intent.VERSION, "cierre-2"]
    return hashlib.sha256(json.dumps(material, sort_keys=True, default=str, allow_nan=False).encode()).hexdigest()


def prepare_editorial(noticia: dict) -> EditorialResult:
    from dataclasses import asdict
    from utils.cost_controls import generation_slot, data_dir
    from editorial_context.instrumentation import job_context, piece_context
    from utils.editorial_card import identity
    from .import_v2 import piece_id, fingerprint

    if (os.getenv("WEB_EDITORIAL_CACHE_V3") != "true" or
            os.getenv("ENABLE_EDITORIAL_NEWS_ENRICHER", "true").lower() not in {"true", "1", "on", "yes"}):
        return _prepare_uncached(noticia)
    key = _web_generation_key(noticia)
    path = str(data_dir() / "web_editorial_cache_v3.json")
    with generation_slot(path, key, "result", 600) as (cached, owner, commit):
        if cached is not None:
            data = dict(cached["result"])
            if fingerprint([key, data]) != cached.get("digest"):
                raise ValueError("Resultado editorial alterado")
            data["sections"] = [EditorialSection(**item) for item in data["sections"]]
            result = EditorialResult(**data)
            render_editorial_html(result)
            warnings = validate_editorial_result(result, noticia, check_similarity=True)
            warnings.extend(_quality_warnings(result, item=noticia, min_score=_env_float("EDITORIAL_ENRICHER_MIN_SCORE", 0.86)))
            if warnings or result.warnings or result.fallback_used or result.final_attempt_used:
                raise ValueError("Resultado editorial vencido o inválido")
            logger.info("Reutilización editorial web validada")
            return result
        job = job_context.set(owner)
        piece = piece_context.set(piece_id(identity(noticia), noticia.get("revision", 1), "web", "import", "article"))
        try:
            result = _prepare_uncached(noticia)
            if not (result.warnings or result.fallback_used or result.final_attempt_used):
                data = asdict(result)
                commit({"result": data, "digest": fingerprint([key, data])})
            return result
        finally:
            job_context.reset(job)
            piece_context.reset(piece)


def _prepare_uncached(noticia: dict) -> EditorialResult:
    enabled = os.getenv("ENABLE_EDITORIAL_NEWS_ENRICHER", "true").lower() in {"1", "true", "yes", "on"}
    if not enabled:
        result = build_fallback_editorial(noticia, ["editorial_enricher_disabled"])
        _log_diagnostics(result)
        return result

    max_revisions = max(0, _env_int("EDITORIAL_ENRICHER_MAX_REVISIONS", 1))
    min_score = _env_float("EDITORIAL_ENRICHER_MIN_SCORE", 0.86)
    attempts = 1 + max_revisions
    feedback: str | None = None
    last_warnings: list[str] = []
    previous_attempt: dict | None = None
    revision_history: list[dict] = []

    for attempt in range(1, attempts + 1):
        try:
            data = _call_ai_enricher(
                noticia,
                feedback=feedback,
                previous_attempt=previous_attempt,
            )
            result = _result_from_ai_payload(data, noticia)
        except Exception as exc:
            last_warnings = [f"editorial_ai_error:{type(exc).__name__}"]
            break

        current_attempt = _editorial_feedback_snapshot(result)
        changed_fields = _changed_revision_fields(previous_attempt, current_attempt)
        material_changed_fields = [
            field for field in changed_fields if field in _MATERIAL_REVISION_FIELDS
        ]
        warnings = validate_editorial_result(result, noticia, check_similarity=True)
        warnings.extend(_quality_warnings(result, item=noticia, min_score=min_score))
        if previous_attempt is not None and not material_changed_fields:
            warnings.append("revision_no_material_change")
        revision_history.append(
            {
                "attempt": attempt,
                "warnings": list(warnings),
                "changed_fields": changed_fields,
                "material_changed_fields": material_changed_fields,
            }
        )
        result.attempt_count = attempt
        result.revision_history = list(revision_history)
        if not warnings:
            _log_diagnostics(result)
            return result

        last_warnings = warnings
        if attempt < attempts:
            feedback = (", ".join(warnings) + " " + intent.revision_hint(warnings) if intent.active(noticia)
                        else _feedback_for_warnings(warnings, min_score=min_score))
            previous_attempt = current_attempt
            logger.warning(
                "Editorial attempt %s/%s rejected for %s: %s; retrying with feedback",
                attempt,
                attempts,
                result.title[:70],
                warnings,
            )
            continue

        final_action = os.getenv("EDITORIAL_FINAL_ATTEMPT_ACTION", "publish_last_safe").strip().lower()
        hard_warnings = _hard_editorial_warnings(warnings)
        if final_action == "publish_last_safe" and not hard_warnings:
            result.fallback_used = True
            result.final_attempt_used = True
            result.warnings = list(warnings)
            logger.warning(
                "Editorial final seguro usado para %s tras %s intentos: %s",
                result.title[:70],
                attempts,
                warnings,
            )
            _log_diagnostics(result)
            return result

        logger.warning(
            "Editorial fallback para %s tras %s intentos; bloqueos duros=%s warnings=%s",
            result.title[:70],
            attempts,
            hard_warnings,
            warnings,
        )

    result = build_fallback_editorial(noticia, last_warnings or ["editorial_enrichment_failed"])
    result.attempt_count = len(revision_history)
    result.revision_history = list(revision_history)
    _log_diagnostics(result)
    return result


def _log_diagnostics(result: EditorialResult) -> None:
    h2 = [section.heading for section in result.sections if section.heading]
    html_preview = strip_html(result.content_html)[:240]
    logger.info(
        "Editorial diagnostics fallback=%s score=%.2f warnings=%s tags=%s h2=%s source=%s chips=%s html_preview=%s",
        result.fallback_used,
        result.quality_score,
        result.warnings,
        result.tags,
        h2,
        bool(result.source_paragraph),
        result.key_points,
        html_preview,
    )
