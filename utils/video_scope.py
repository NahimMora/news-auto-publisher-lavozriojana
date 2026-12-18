"""Cercanía de un video con La Rioja: qué videos automáticos salen como Reel.

Criterio del responsable (2026-12-18): salen siempre las noticias informativas sobre
La Rioja y las policiales; se restringen los videos ambiguos o lejanos (farándula
porteña, notas de otras provincias o países, posts de X de otras provincias).

Una sola regla para todos los flujos de video automáticos (Reels de formato, notas
con video de paparazzi/Infobae/medios locales y videos de X):

* ``riojana``  el título/la bajada nombran La Rioja, "riojano/a" o una localidad del
               nomenclador riojano, o la nota es de un medio riojano; y el título no la
               ubica en otra provincia o país. En un medio riojano, una nota de tema
               nacional o publicitario que no nombra La Rioja es ambigua.
* ``policial`` sección policiales (o, sin sección, un hecho policial en el título).
               Con ``VIDEO_SCOPE_POLICIALES=riojanas`` también tienen que ser riojanas.
* ``lejana``   todo lo demás: se restringe (no sale como Reel).

Interruptor: ``VIDEO_SCOPE_ENABLED`` (apagado por defecto = comportamiento anterior).
"""
from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass

RIOJAN_SOURCES = ("nuevarioja", "tiempopopular", "fenix", "mediosrioja", "judicial_", "lavozriojana")

# Nombres del nomenclador que también son de otros lugares o palabras comunes: no alcanzan solos.
AMBIGUOUS_PLACES = {
    "capital", "la capital", "castelli", "chanar", "la cuadra", "la puntilla", "las talas", "loma blanca", "los molinos",
    "los palacios", "los robles", "milagro", "miranda", "plaza vieja", "polco", "portezuelo", "san antonio", "san blas",
    "san miguel", "san nicolas", "san pedro", "santa clara", "santa cruz", "santo domingo", "tama", "campanas", "amana",
    "santa florentina", "olpas", "mazan", "san jose",
}

OTHER_PLACES = re.compile(
    r"\b(?:buenos aires|bonaerense|porten[oa]s?|caba|conurbano|catamarca|chaco|chubut|cordoba|cordobes[a]?|corrientes|"
    r"entre rios|formosa|jujuy|la pampa|mendoza|mendocin[oa]s?|misiones|neuquen|rio negro|salta|saltenn?[oa]s?|san juan|"
    r"sanjuanin[oa]s?|san luis|santa fe|santafesin[oa]s?|rosario|santiago del estero|tierra del fuego|tucuman|tucuman[oa]s?|"
    r"mar del plata|la plata|bahia blanca|quilmes|avellaneda|lanus|lomas de zamora|la matanza|moron|merlo|moreno|pilar|tigre|"
    r"san isidro|san fernando|recoleta|palermo|wilde|castelar|ushuaia|bariloche|"
    r"uruguay|chile|brasil|paraguay|bolivia|peru|espana|estados unidos|eeuu|mexico|colombia|venezuela|israel|ucrania|rusia|"
    r"italia|francia|alemania|inglaterra|miami|madrid|europa)\b"
)

NATIONAL_OR_PROMO = re.compile(
    r"\b(?:indec|caputo|milei|casa rosada|gobierno nacional|nacion|congreso|senado de la nacion|diputados de la nacion|"
    r"banco central|bcra|reservas|dolar|inflacion|reforma laboral|anses|pami|uca|"
    r"cuotas sin interes|ofrece|promocion|descuentos?|oferta|entrega inmediata|a que edad|consejos?|tips)\b"
)

POLICE_WORDS = re.compile(
    r"\b(?:detenid[oa]s?|detuvieron|arrest\w+|aprehendid\w+|robo|robaron|asalt\w+|homicidio|crimen|asesin\w+|femicidio|"
    r"apunal\w+|balead\w+|disparo|tiroteo|choque|chocaron|choco|accidente|vuelco|volco|atropell\w+|incendio|policia\w*|"
    r"allanamiento|droga|narco\w*|secuestr\w+|estafa\w*|abuso|denuncia\w*|fiscal\w*|imputad\w+|prision|preventiva)\b"
)


def _fold(text: object) -> str:
    raw = unicodedata.normalize("NFD", str(text or "").lower())
    raw = "".join(c for c in raw if unicodedata.category(c) != "Mn")
    return " " + re.sub(r"[^a-z0-9 ]+", " ", raw.replace("ñ", "n")) + " "


def enabled() -> bool:
    return str(os.getenv("VIDEO_SCOPE_ENABLED", "false")).strip().lower() in {"1", "true", "yes", "on", "si", "sí"}


def _police_policy() -> str:
    return str(os.getenv("VIDEO_SCOPE_POLICIALES", "todas")).strip().lower()


_PLACES: set[str] | None = None


def _riojan_places() -> set[str]:
    global _PLACES
    if _PLACES is None:
        try:
            from utils.newscast_v5 import _geo

            geo = _geo()
            names = set((geo.get("places") or {}).keys()) | set((geo.get("aliases") or {}).keys())
        except Exception:  # noqa: BLE001 — sin nomenclador vale sólo "La Rioja"/"riojano"
            names = set()
        _PLACES = {n for n in names if n and len(n) >= 4 and n not in AMBIGUOUS_PLACES}
    return _PLACES


@dataclass(frozen=True)
class Scope:
    verdict: str  # riojana | policial | lejana
    reason: str

    @property
    def allowed(self) -> bool:
        return self.verdict in {"riojana", "policial"}


def placed_elsewhere(title: str) -> str:
    """Lugar de otra provincia o país que nombra el título sin nombrar La Rioja ("" si no hay)."""
    t = _fold(title)
    found = OTHER_PLACES.search(t)
    return found.group(0) if found and " rioj" not in t else ""


def classify(*, title: str, text: str = "", section: str = "", source: str = "", localities: list[str] | None = None) -> Scope:
    """Clasifica una nota (o post) por su cercanía con La Rioja. Sin IA, determinista."""
    t_title = _fold(title)
    t_lead = _fold(f"{title} {str(text or '')[:900]} {' '.join(localities or [])}")
    src = str(source or "").lower()
    sec = _fold(section).strip()
    names_rioja = " la rioja " in t_lead or " riojan" in t_lead
    place = next((p for p in sorted(_riojan_places(), key=len, reverse=True) if f" {p} " in t_lead), "")
    elsewhere = OTHER_PLACES.search(t_title)
    local_source = src.startswith(RIOJAN_SOURCES) and "internacional" not in src
    if elsewhere and " rioj" not in t_title:
        riojan, why = False, f"el título la ubica en {elsewhere.group(0)}"
    elif names_rioja or place:
        riojan, why = True, ("nombra La Rioja" if names_rioja else f"nombra {place}")
    elif local_source and (topic := NATIONAL_OR_PROMO.search(t_title)):
        # Medio riojano con una nota de tema nacional o publicitaria que no nombra La Rioja
        # (INDEC, el ministro de Economía, una promoción en cuotas): ambigua.
        riojan, why = False, f"medio riojano, pero tema nacional o publicitario ({topic.group(0).strip()})"
    elif local_source:
        riojan, why = True, "medio riojano"
    else:
        riojan, why = False, "no nombra La Rioja ni una localidad riojana"
    police = sec == "policiales" or (not sec and bool(POLICE_WORDS.search(t_title)))
    if police and (riojan or _police_policy() != "riojanas"):
        return Scope("policial", "policial" + (f" ({why})" if riojan else ""))
    if riojan:
        return Scope("riojana", why)
    return Scope("lejana", why)


def classify_item(item: dict) -> Scope:
    """Nota del pipeline (``noticias_meta.json`` o snapshot de un job de video)."""
    body = item.get("excerpt") or " ".join(str(p) for p in (item.get("parrafos") or [])[:3]) or item.get("texto_instagram") or ""
    loc = item.get("locality")
    return classify(title=str(item.get("titulo") or ""), text=str(body), section=str(item.get("seccion") or ""),
                    source=str(item.get("source") or ""), localities=[str(loc)] if loc else [])


def video_allowed(item: dict) -> bool:
    """True si la nota puede salir como Reel (o si el filtro está apagado)."""
    return (not enabled()) or classify_item(item).allowed
