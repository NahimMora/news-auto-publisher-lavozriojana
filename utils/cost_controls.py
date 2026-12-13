"""Controles de costo de IA (plan del 2026-11-14, decisiones del responsable).

* **Paparazzi por puntaje heurístico** (``PAPARAZZI_HEURISTIC_ENABLED``): antes
  de cualquier llamada a la IA, cada nota de farándula recibe un puntaje 0–10
  sin IA (figuras de primer nivel, hechos fuertes, relleno). Debajo de
  ``PAPARAZZI_HEURISTIC_MIN`` (5) o pasado ``PAPARAZZI_DAILY_MAX`` (10) por día
  no se procesa. Paparazzi sigue saliendo en la web: sólo baja el volumen.
* **Nacionales fuera de la web** (``NATIONAL_WEB_SKIP_ENABLED``): las notas
  nacionales o internacionales sin vínculo riojano (Infobae, internacionales,
  y las de Nueva Rioja que no nombran La Rioja ni una localidad riojana) no
  pasan por la redacción web; siguen compitiendo por Instagram. Paparazzi no
  entra en esta regla.
* **Caption bajo demanda** (``CAPTION_LAZY_ENABLED``): el caption con IA ya no
  se genera al reescribir cada nota; con ``IG_CAPTION_FROM_WEB_ENABLED`` casi
  siempre sale de la nota web sin IA. Se genera sólo si una red lo necesita y
  queda en ``data/caption_cache.json`` para que Instagram y Facebook no lo
  generen dos veces. Las notas con video lo siguen generando al reescribir
  (los Reels usan ese texto).

Todos apagados por defecto: el comportamiento no cambia hasta activarlos.
"""
from __future__ import annotations

from contextlib import contextmanager
import math
import os
import re
import time
import unicodedata

from utils.file_manager import load_json, update_json
from utils.logging_setup import setup_logger
from utils.paths import data_dir
from utils.social_time import now_ar

logger = setup_logger("cost_controls", "cost_controls.log")

_TRUE = {"1", "true", "yes", "on", "si", "sí"}


def _flag(name: str) -> bool:
    return os.getenv(name, "false").strip().lower() in _TRUE


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def fold(text: object) -> str:
    raw = unicodedata.normalize("NFD", str(text or "").lower())
    return " " + re.sub(r"[^a-z0-9ñ ]+", " ", "".join(c for c in raw if unicodedata.category(c) != "Mn")) + " "


def _has(text: str, terms) -> list[str]:
    return [t for t in terms if f" {t} " in text or (t.endswith("*") and f" {t[:-1]}" in text)]


# ── Paparazzi: puntaje heurístico ────────────────────────────────────────
TOP_FIGURES = (
    "wanda nara", "icardi", "china suarez", "l gante", "tini", "lali", "susana gimenez", "mirtha legrand", "tinelli",
    "messi", "antonela roccuzzo", "pampita", "nicole neumann", "jorge rial", "moria casan", "yanina latorre",
    "angel de brito", "marley", "benjamin vicuna", "flor pena", "graciela alfano", "guillermina valdes", "cris morena",
    "shakira", "bizarrap", "emilia mernes", "duki", "nicki nicole", "charlotte caniggia", "mariana nannis", "darin",
    "francella", "juana viale", "luisana lopilato", "jimena baron", "fatima florez", "yuyito gonzalez", "milei",
    "karina la princesita", "maradona", "dalma maradona", "gianinna maradona", "furia", "gran hermano", "wos",
    "maria becerra", "rodrigo de paul", "la joaqui", "barby franco", "cinthia fernandez", "ricardo fort", "evangelina anderson",
    "martin demichelis", "zaira nara", "paula chaves", "pedro alfonso", "marcelo gallardo", "carmen barbieri", "mauro caiazza",
)
STRONG_EVENTS = (
    "murio", "fallecio", "muerte", "internado", "internada", "internacion", "accidente", "detenido", "detenida", "denuncia",
    "denuncio", "femicidio", "violencia", "juicio", "demanda", "escandalo", "allanaron", "allanamiento", "imputado",
    "separacion", "separaron", "se separo", "divorcio", "ruptura", "infidelidad", "engano", "embarazo", "embarazada",
    "boda", "casamiento", "se caso", "nacio", "bebe", "romance", "confirmo", "blanqueo", "pelea", "cruce", "polemica",
)
FILLER = (
    "horoscopo", "signos", "signo", "recomend*", "serie", "series", "pelicula", "peliculas", "que ver", "estrenos",
    "cartelera", "rating", "receta", "look", "outfit", "vestido", "moda", "tendencia", "tips", "en fotos", "fotos de",
    "cumpleanos", "aniversario", "sorteo", "programacion",
)


def paparazzi_score(noticia: dict) -> int:
    """Puntaje 0–10 sin IA para una nota de farándula."""
    title = fold(noticia.get("titulo"))
    body = fold(" ".join(str(p) for p in (noticia.get("parrafos") or [])[:3]))
    text = title + body
    score = 3
    figures = _has(text, TOP_FIGURES)
    if figures:
        score += 2 if len(figures) == 1 else 3
    events = _has(title, STRONG_EVENTS) or _has(body, STRONG_EVENTS)
    if events:
        score += 3 if _has(title, STRONG_EVENTS) else 1
    if _has(title, FILLER):
        score -= 3
    if noticia.get("video_url") or noticia.get("video_embed_url"):
        score += 1
    return max(0, min(10, score))


def paparazzi_enabled() -> bool:
    return _flag("PAPARAZZI_HEURISTIC_ENABLED")


def state_path() -> str:
    return str(data_dir() / "cost_controls.json")


def paparazzi_gate(noticia: dict, *, now=None) -> tuple[bool, str, int]:
    """(pasa, motivo, puntaje). Si pasa, suma al contador del día."""
    score = paparazzi_score(noticia)
    noticia["paparazzi_heuristic_score"] = score
    minimum = _int("PAPARAZZI_HEURISTIC_MIN", 5)
    if score < minimum:
        return False, f"paparazzi_low_heuristic:{score}", score
    current = now_ar(now)
    day = current.date().isoformat()
    cap = _int("PAPARAZZI_DAILY_MAX", 10)
    allowance = paparazzi_paced_allowance(cap, current)
    result = {"ok": False}
    source = (noticia.get("canonical_url") or noticia.get("url")) if _flag("PAPARAZZI_RESERVE_ENABLED") else None
    import hashlib
    key = hashlib.sha256(source.encode()).hexdigest() if isinstance(source, str) and source else ""

    def mutate(state):
        days = state.setdefault("paparazzi_daily", {})
        for old in [d for d in days if d < day][:-7]:
            days.pop(old, None)
        # El cupo mide entradas únicas. El mismo trabajo recuperado no gasta otra plaza.
        reservations = state.setdefault("paparazzi_reserved", {}) if key else {}
        if key and key in reservations.get(day, []):
            result["ok"] = True
            return state
        for previous in list(reservations):
            if previous not in days:
                reservations.pop(previous)
        if days.get(day, 0) < min(cap, allowance):
            if key:
                reservations.setdefault(day, []).append(key)
            days[day] = days.get(day, 0) + 1
            result["ok"] = True
        return state

    update_json(state_path(), mutate, {}, expected_type=dict)
    if not result["ok"]:
        return False, "paparazzi_daily_cap" if allowance >= cap else "paparazzi_pacing", score
    return True, "", score


def paparazzi_paced_allowance(cap: int, current) -> int:
    """Cuántas notas de paparazzi pueden haber entrado hasta ``current``.

    Con ``PAPARAZZI_PACING_HOURS`` (ej. ``"8-24"``) el tope diario se habilita de a
    partes iguales por hora de esa franja y lo no usado se acumula: el tope no se
    llena apenas empieza el día. Fuera de la franja, antes: nada; después: todo.
    Sin la variable (default) no hay reparto: el tope entero desde las 0 h.
    """
    raw = os.getenv("PAPARAZZI_PACING_HOURS", "").strip()
    try:
        start, end = (int(x) for x in raw.split("-", 1))
    except ValueError:
        return cap
    if not 0 <= start < end <= 24:
        return cap
    hour = current.hour + current.minute / 60
    if hour < start:
        return 0
    elapsed = min(end - start, int(hour - start) + 1)  # la hora en curso ya cuenta
    return min(cap, math.ceil(cap * elapsed / (end - start)))


# ── Nacionales fuera de la web ───────────────────────────────────────────
def national_web_skip_enabled() -> bool:
    return _flag("NATIONAL_WEB_SKIP_ENABLED")


_ALWAYS_LOCAL_SUFFIXES = ("_locales", "_interior")


def _riojan_places() -> set[str]:
    try:
        from utils.newscast_v5 import _geo

        geo = _geo()
        names = set((geo.get("places") or {}).keys()) | set((geo.get("aliases") or {}).keys())
        return {n for n in names if n and len(n) >= 4 and n not in {"capital", "la capital"}}
    except Exception:  # noqa: BLE001 — sin nomenclador, sólo cuentan las demás señales
        return set()


def is_national(noticia: dict) -> bool:
    """True sólo con evidencia de que la nota NO es riojana (conservador:
    ante cualquier señal riojana, es local). Paparazzi nunca es "nacional" acá."""
    source = str(noticia.get("source") or "").strip().lower()
    if source.startswith("paparazzi") or source.endswith(_ALWAYS_LOCAL_SUFFIXES) or source.startswith(("judicial_", "fenix", "mediosrioja", "tiempopopular")):
        return False
    always_national = source.startswith("infobae") or "internacional" in source
    if not always_national and not source.startswith("nuevarioja"):
        return False
    try:
        from utils.editorial_router import detect_riojan_link

        if detect_riojan_link(noticia)[0] and not always_national:
            return False
    except Exception:  # noqa: BLE001
        return False
    text = fold(" ".join([str(noticia.get("titulo") or ""), str(noticia.get("titulo_original") or ""),
                          " ".join(str(p) for p in (noticia.get("parrafos") or []))]))
    if " la rioja " in text or " riojan" in text:
        return False
    if any(f" {place} " in text for place in _riojan_places()):
        return False
    return True


# ── Caption bajo demanda ─────────────────────────────────────────────────
def lazy_caption_enabled() -> bool:
    return _flag("CAPTION_LAZY_ENABLED")


CAPTION_FIELDS = ("titulo_instagram", "texto_instagram", "cta")


def caption_cache_path() -> str:
    return str(data_dir() / "caption_cache.json")


def _caption_key(noticia: dict) -> str:
    import hashlib
    import json

    from utils import editorial_intent as intent
    if intent.active(noticia):
        from openIA.caption_generator import social_prompt
        card = noticia["editorial_card"]
        return "caption-v3:"+intent.digest([intent.VERSION, social_prompt(card), card, "ig-fb", 0.6, 700,
            os.getenv("GEMINI_MODEL","gemini-3.1-flash-lite"), now_ar().date().isoformat(),
            noticia.get("rights"), noticia.get("license"), noticia.get("editorial_context")])
    fields = ("canonical_url", "url", "titulo", "parrafos", "seccion", "fecha", "event_update",
              "source", "sources", "judicial", "revision", "license", "locality", "editorial_context",
              "rights", "caption_policy", "language", "channel", "prompt_version", "validator_version")
    raw = json.dumps([os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"), now_ar().date().isoformat(), {k: noticia.get(k) for k in fields}],
                     sort_keys=True, default=str)
    return "caption-v3:" + hashlib.sha256(raw.encode()).hexdigest()


@contextmanager
def generation_slot(path, key, required, ttl):
    """Reserva v3 compartida. La generación y la validación ocurren sin lock."""
    from uuid import uuid4
    from utils.file_manager import FileLock, JsonLockTimeout

    leases = path + ".leases.json"
    guard = path + ".reservation"
    owner = uuid4().hex
    deadline = time.monotonic() + 60

    def active(state):
        lease = state.get(key) or {}
        return lease.get("owner") if 0 < float(lease.get("until", 0)) - time.time() <= 300 else None

    def reserve(state):
        now = time.time()
        pending = {k: v for k, v in state.items() if 0 < float(v["until"]) - now <= 300}
        pending[key] = {"owner": owner, "until": now + 300}
        return pending

    def release(state):
        if (state.get(key) or {}).get("owner") == owner:
            state.pop(key, None)
        return state

    while True:
        with FileLock(guard):
            cached = load_json(path, {}, expected_type=dict).get(key) or {}
            if cached.get(required) and 0 <= time.time() - float(cached.get("at") or 0) < ttl:
                break
            if not active(load_json(leases, {}, expected_type=dict)):
                cached = None
                update_json(leases, reserve, {}, expected_type=dict)
                break
        if time.monotonic() >= deadline:
            raise JsonLockTimeout("Pieza en generación por otro proceso")
        time.sleep(0.2)

    if cached is not None:
        yield cached, None, None
        return

    def commit(data):
        def mutate(state):
            now = time.time()
            for k in [k for k, v in state.items() if now - float(v.get("at") or 0) >= ttl]:
                state.pop(k, None)
            state[key] = {**data, "at": int(now)}
            return state

        with FileLock(guard):
            if active(load_json(leases, {}, expected_type=dict)) != owner:
                raise JsonLockTimeout("Venció la reserva de la pieza")
            update_json(path, mutate, {}, expected_type=dict)

    try:
        yield None, owner, commit
    finally:
        with FileLock(guard):
            update_json(leases, release, {}, expected_type=dict)


def ensure_caption(noticia: dict, *, generator=None) -> dict:
    """Completa el caption de una nota diferida: primero el caché, si no la IA
    (una sola vez por nota). Devuelve la nota (modificada en el lugar)."""
    if not noticia.get("caption_deferred") or str(noticia.get("texto_instagram") or "").strip():
        return noticia
    key = _caption_key(noticia)
    with generation_slot(caption_cache_path(), key, "texto_instagram", 86400) as (cached, owner, commit):
        if cached is not None:
            from utils import editorial_intent as intent
            if intent.active(noticia):
                from openIA.caption_generator import caption_errors
                if caption_errors(noticia, cached):
                    raise ValueError("Caption guardado sin respaldo")
            noticia.update({k: cached[k] for k in CAPTION_FIELDS if k in cached})
            return noticia
        if generator is None:
            from openIA.caption_generator import generate_caption as generator
        from utils.ai_client import article_context
        from utils.editorial_card import identity
        from editorial_context.instrumentation import job_context, piece_context
        from pipeline.node_webapp.import_v2 import piece_id
        uid = identity(noticia)
        token = article_context.set(uid)
        job = job_context.set(owner)
        piece = piece_context.set(piece_id(uid, noticia.get("revision", 1), "ig", "automatic", "caption"))
        try:
            data = generator(noticia) or {}
        finally:
            article_context.reset(token)
            job_context.reset(job)
            piece_context.reset(piece)
        if data.get("texto_instagram") and not data.get("caption_fallback_used"):
            commit({k: data[k] for k in CAPTION_FIELDS if k in data})
        noticia.update(data)
        return noticia
