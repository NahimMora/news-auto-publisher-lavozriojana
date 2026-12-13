"""
Genera captions estructurados para Instagram/Facebook.
Formato visual: 2 emojis + TITULO + 👇, cuerpo con emojis consistentes, sin etiquetas de texto.
"""
import json
import os
import re
import time
import unicodedata
from utils.judicial_sources import JUDICIAL_RULES, is_judicial
from utils.logging_setup import setup_logger

logger = setup_logger("caption_generator", "caption_generator.log")

from utils import editorial_intent as intent

_JSON_SCHEMA = """
{
  "titulo_instagram": "...",
  "texto_instagram": "...",
  "cta": "..."
}
""".strip()

# ── Estructura visual unificada ───────────────────────────────
#
# [EMOJI_A][EMOJI_B] TITULO EN MAYUSCULAS 👇
#
# 📌 Párrafo 1 — qué pasó
#
# 🔑 Párrafo 2 — lo relevante / impacto
#
# 💬 Párrafo 3 — cifra, cita o detalle sorpresivo
#
# ❓ Pregunta CTA
#
# Los emojis de cuerpo (📌 🔑 💬 ❓) son SIEMPRE los mismos en todas las secciones.
# Solo cambia el emoji de apertura según la sección.

_LEGACY_REGLAS_COMUNES = """
REGLAS CRÍTICAS:
- NUNCA escribas etiquetas como "TITULO:", "Lo relevante:", "El detalle:", "CTA:", "📌 ¿Qué pasó?" — los emojis ya actúan como indicadores visuales.
- titulo_instagram: el título limpio, SIN emojis, máximo 80 caracteres. Es solo para la imagen.
- texto_instagram: el caption completo con la estructura de arriba, incluyendo emojis y título con emojis.
- cta: solo la pregunta final (sin emoji, sin "CTA:", sin el ❓ — eso va dentro de texto_instagram), entre "¿" y "?", sobre este hecho puntual y no una pregunta genérica.
- Español rioplatense con voseo ("opinás", "creés"); nunca trates de "usted" al lector. Sin URLs, sin @menciones, sin hashtags dentro del texto.
- No inventes datos, cifras ni nombres que no estén en la noticia.
- Ubicación: La Voz Riojana también publica noticias nacionales, internacionales y videos virales. Mencioná La Rioja, "riojanos" o una localidad riojana SOLO si el texto original lo dice explícitamente. Si el hecho ocurre en otro lugar o no dice dónde, no lo ubiques en La Rioja, no lo presentes como local y no inventes un lugar.
- Máximo 2000 caracteres en texto_instagram.
""".strip()

# ── Prompts por sección ───────────────────────────────────────

_LEGACY_NEWS_PROMPT = f"""
Sos redactor de "La Voz Riojana", medio digital de La Rioja, Argentina. Tono directo, informativo, vecinal.

Salida obligatoria: JSON válido con exactamente estas claves:
{_JSON_SCHEMA}

ESTRUCTURA EXACTA del campo texto_instagram:

📢🗞️ TITULO EN MAYUSCULAS 👇

📌 [Quién, qué, dónde, cuándo. 2-3 oraciones concretas.]

🔑 [Contexto, impacto o dato clave. 2-3 oraciones. Hablá del impacto para La Rioja solo si el hecho ocurre en La Rioja.]

💬 [Cifra, declaración textual o hecho sorpresivo. 1-2 oraciones.]

❓ [Pregunta directa y corta para que comenten.]

{_LEGACY_REGLAS_COMUNES}
""".strip()

_LEGACY_POLICIAL_PROMPT = f"""
Sos redactor policial/judicial de "La Voz Riojana", La Rioja, Argentina. Tono sobrio, informativo, sin morbo.

Salida obligatoria: JSON válido con exactamente estas claves:
{_JSON_SCHEMA}

ESTRUCTURA EXACTA del campo texto_instagram:

🚨🔴 TITULO EN MAYUSCULAS 👇

📌 [Descripción objetiva del hecho: qué ocurrió, dónde, cuándo. 2-3 oraciones.]

🔑 [Estado judicial: carátula, medidas tomadas, estado del caso. 2 oraciones.]

💬 [Dato relevante o declaración de fuente oficial. 1-2 oraciones.]

❓ [Pregunta al lector.]

{_LEGACY_REGLAS_COMUNES}
REGLA EXTRA: NUNCA afirmar culpabilidad sin sentencia. Usar "se lo imputa", "según la fiscalía", "habría".
No publicar datos privados de víctimas menores.
""".strip()

_LEGACY_DEPORTES_PROMPT = f"""
Sos redactor deportivo de "La Voz Riojana", La Rioja, Argentina. Tono dinámico, apasionado.

Salida obligatoria: JSON válido con exactamente estas claves:
{_JSON_SCHEMA}

ESTRUCTURA EXACTA del campo texto_instagram:

⚽🏆 TITULO EN MAYUSCULAS 👇

📌 [Resultado, equipo/deportista, competencia. 2-3 oraciones.]

🔑 [Lo más destacado: goleadores, estadísticas, récord. 2 oraciones.]

💬 [Declaración del protagonista o dato curioso. 1-2 oraciones.]

❓ [Pregunta al hincha o seguidor.]

{_LEGACY_REGLAS_COMUNES}
""".strip()

_LEGACY_ESPECTACULOS_PROMPT = f"""
Sos redactor de espectáculos/cultura de "La Voz Riojana", La Rioja, Argentina. Tono amigable y curioso.

Salida obligatoria: JSON válido con exactamente estas claves:
{_JSON_SCHEMA}

ESTRUCTURA EXACTA del campo texto_instagram:

🎭⭐ TITULO EN MAYUSCULAS 👇

📌 [Quién, qué ocurrió, contexto breve. 2-3 oraciones.]

🔑 [Lo más llamativo, giro interesante o impacto. 2 oraciones.]

💬 [Declaración, cita o detalle que sorprende. 1-2 oraciones.]

❓ [Pregunta al lector.]

{_LEGACY_REGLAS_COMUNES}
No inventes conflictos, romances ni separaciones sin fuente.
""".strip()

_PROMPT_BY_SECTION = {
    "policiales":   _LEGACY_POLICIAL_PROMPT,
    "deportes":     _LEGACY_DEPORTES_PROMPT,
    "cultura":      _LEGACY_ESPECTACULOS_PROMPT,
    "espectaculos": _LEGACY_ESPECTACULOS_PROMPT,
}


_REGLAS_COMUNES = intent.CORE + """
Devolvé solo JSON con titulo_instagram (8–80 caracteres, sin cortar una palabra),
texto_instagram (hasta 1800 caracteres) y cta (cadena opcional, por defecto vacía).
Escribí para quien lee sin ver la placa. Abrí con una oración completa que ubique al lector.
Desarrollá los demás hechos útiles en frases conectadas. Si hay varios aspectos,
separá en párrafos el cambio, sus condiciones y los pasos. Conservá horarios, restricciones,
comparaciones y lo que sigue sin definirse. Usá una sola frase únicamente si hay un solo dato.
Evitá repetir literalmente el titular, copiar la fuente o rellenar con conclusiones.
No uses el día de publicación como fecha del hecho. No añadas CTA si ya diste los pasos.
Sin cuotas de párrafos, preguntas de relleno, hashtags, flechas ni emojis obligatorios.
Dejá cta vacía. Solo en trámites podés copiar una instrucción literal si no figura ya en el cuerpo.
Cuando la fuente es escasa, explicá sus límites sin estirar ni hacer suposiciones.
Usá el espacio para los detalles que cambian una decisión. Evitá "se informa",
"en el marco de" y "cabe destacar". No agregues nada sobre el medio que difundió la noticia."""
_NEWS_PROMPT = _REGLAS_COMUNES + intent.PROFILES["breve"]
_POLICIAL_PROMPT = _REGLAS_COMUNES + intent.PROFILES["judicial"]
_DEPORTES_PROMPT = _REGLAS_COMUNES + intent.PROFILES["deportes"]
_ESPECTACULOS_PROMPT = _REGLAS_COMUNES + intent.PROFILES["espectaculos"]


def social_prompt(card):
    return {"breve": _NEWS_PROMPT, "judicial": _POLICIAL_PROMPT, "deportes": _DEPORTES_PROMPT,
            "espectaculos": _ESPECTACULOS_PROMPT}.get(card["editorialIntent"],
                                                     _REGLAS_COMUNES + intent.profile(card))


def graphic_title(item):
    card = item["editorial_card"]
    for candidate in (card["headline"], card["material"]["original"],
                      *(x["text"] for x in card["material"]["excerpts"])):
        if len(candidate) <= 80 and not intent.warnings(item, candidate):
            return candidate
    raise ValueError("Se requiere un título gráfico breve y fiel")


def caption_errors(item, data):
    if not isinstance(data, dict) or any(not isinstance(data.get(k), str)
                                         for k in ("titulo_instagram", "texto_instagram")):
        return ["formato"]
    title, body, cta = (
        data["titulo_instagram"].strip(), data["texto_instagram"].strip(), data.get("cta", ""))
    if not isinstance(cta, str) or len(cta) > 160 or not body or len(body) > 1800 or len(title) > 80:
        return ["limites"]
    profile = item["editorial_card"]["editorialIntent"]
    errors = intent.warnings(item, title) + intent.warnings(item, body, headline=False)
    if (body.casefold().rstrip(".") == title.casefold().rstrip(".")
            and len({r["text"] for r in item["editorial_card"]["material"]["excerpts"]}) > 1):
        errors.append("falta_desarrollo")
    if cta and (profile != "servicio" or cta not in intent.source_text(item)):
        errors.append("acción_sin_respaldo")
    if re.search(r"qué opinás|qué te parece|contanos|[❓👇]", body+cta, re.I):
        errors.append("interacción_genérica")
    if profile == "judicial" and re.search(r"[¿?\U0001F000-\U0001FAFF]", body+title):
        errors.append("tono_judicial")
    return errors


def _write_social(item):
    from utils.ai_client import chat_completion
    card = item["editorial_card"]
    key = os.getenv("GEMINI_API_KEY")
    if not key or key == "PENDIENTE":
        return _fallback(item, "credential_missing")
    data = dict(intent.material(item), topic=card["topic"], places=card["eventPlaces"])
    for attempt in (1, 2):
        try:
            raw = json.loads(chat_completion(messages=[{"role":"system","content":social_prompt(card)},
                {"role":"user","content":json.dumps(data,ensure_ascii=False)}],
                api_key=key, model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"),
                temperature=0.6, max_tokens=700, timeout=float(os.getenv("GEMINI_TIMEOUT","60")),
                json_mode=True, stage="caption", attempt=attempt))
            errors = caption_errors(item, raw)
            if not errors:
                return {k: raw.get(k,"").strip() for k in ("titulo_instagram","texto_instagram","cta")}
            data["correccion"] = sorted(set(errors))
            data["indicacion"] = intent.revision_hint(errors)
        except (TypeError, ValueError):
            data["correccion"] = ["JSON inválido"]
        except Exception as exc:
            return _fallback(item, type(exc).__name__)
    return _fallback(item, "validation")


def _get_prompt(seccion: str) -> str:
    return _PROMPT_BY_SECTION.get(seccion.lower().strip(), _LEGACY_NEWS_PROMPT)


def _fallback(noticia: dict, reason: str = "fallback") -> dict:
    if intent.active(noticia):
        return {"titulo_instagram":graphic_title(noticia), "texto_instagram":noticia["editorial_card"]["headline"],
                "cta":"", "caption_fallback_used":True, "caption_fallback_reason":reason}
    titulo = noticia.get("titulo", "")
    parrafos = noticia.get("parrafos", [])
    primer_parrafo = parrafos[0] if parrafos else ""
    texto = f"📢🗞️ {titulo.upper()} 👇\n\n📌 {primer_parrafo}" if primer_parrafo else f"📢🗞️ {titulo.upper()} 👇"
    return {
        "titulo_instagram": titulo[:80],
        "texto_instagram":  texto[:2200],
        "cta":              "¿Qué opinás?",
        "caption_fallback_used": True,
        "caption_fallback_reason": reason,
    }


def generate_caption(noticia: dict) -> dict:
    """
    Genera titulo_instagram, texto_instagram y cta con Gemini.
    Retorna fallback si Gemini no está disponible o falla.
    """
    if intent.active(noticia):
        return _write_social(noticia)
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "PENDIENTE":
        return _fallback(noticia, "credential_missing")

    retry_count = int(os.getenv("GEMINI_RETRY_COUNT", "3"))
    retry_sleep  = float(os.getenv("GEMINI_RETRY_SLEEP", "2"))
    timeout      = float(os.getenv("GEMINI_TIMEOUT", "60"))
    model        = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    from utils.ai_client import chat_completion

    seccion       = noticia.get("seccion", "")
    system_prompt = _get_prompt(seccion)
    if is_judicial(noticia):
        system_prompt += "\nREGLA DE FUENTE: " + JUDICIAL_RULES
    texto_body    = " ".join(noticia.get("parrafos", [])[:4])[:2000]
    user_content  = (
        f"Titulo: {noticia.get('titulo', '')}\n"
        f"Seccion: {seccion}\n"
        f"Noticia:\n{texto_body}"
    )
    source_text = f"{noticia.get('titulo', '')}\n{texto_body}"
    correction = ""
    invented: set[str] = set()

    for attempt in range(1, retry_count + 1):
        try:
            content = chat_completion(
                attempt=attempt,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_content + correction},
                ],
                model=model,
                api_key=api_key,
                temperature=0.6,
                max_tokens=700,
                timeout=timeout,
                json_mode=True,
            )
            data = json.loads(content.strip())
            result = {
                "titulo_instagram": (data.get("titulo_instagram") or noticia.get("titulo", ""))[:80],
                "texto_instagram":  (data.get("texto_instagram") or "")[:2200],
                "cta":              data.get("cta") or "¿Qué opinás?",
                "caption_fallback_used": False,
            }
            invented = invented_riojan_reference(
                source_text,
                "\n".join((result["titulo_instagram"], result["texto_instagram"], result["cta"])),
            )
            if invented:
                logger.warning(
                    "Caption intento %s/%s ubicó en La Rioja un hecho sin vínculo riojano (%s); se reintenta",
                    attempt, retry_count, ", ".join(sorted(invented)),
                )
                correction = (
                    "\n\nCORRECCIÓN: el texto original no menciona La Rioja ni ninguna localidad riojana. "
                    "No ubiques el hecho en La Rioja, no uses \"riojano/a\" y no hables de impacto para los riojanos."
                )
                continue
            logger.info(f"Caption OK: {result['titulo_instagram'][:60]}")
            return result
        except Exception as e:
            logger.warning(f"Caption intento {attempt}/{retry_count}: {e}")
            if attempt < retry_count:
                time.sleep(retry_sleep)

    if invented:
        # Mejor el texto de la fuente que un caption que ubica mal el hecho.
        logger.error(f"Caption sin vínculo riojano verificable para: {noticia.get('titulo', '')[:60]}, usando fallback")
        return _fallback(noticia, "riojan_reference_invented")
    logger.error(f"Caption falló para: {noticia.get('titulo', '')[:60]}, usando fallback")
    return _fallback(noticia, "gemini_failed")


# ── Guardia de ubicación ──────────────────────────────────────
# La pauta presenta al redactor como medio riojano y el modelo tiende a
# "localizar" en La Rioja hechos de otros lugares (p.ej. un video viral
# ajeno titulado "El bebé riojano…"). Se detecta sin IA: términos riojanos
# en la salida que no aparecen en la fuente. "La Voz Riojana" es la marca.
_BRAND_RE = re.compile(r"la\s+voz\s+riojana", re.IGNORECASE)


def _riojan_terms(text: str) -> set[str]:
    from utils.editorial_router import RIOJAN_LOCALITY_TERMS, _ascii_lower

    folded = _ascii_lower(_BRAND_RE.sub(" ", str(text or "")))
    folded = " " + re.sub(r"[^a-z0-9]+", " ", folded) + " "
    return {term for term in RIOJAN_LOCALITY_TERMS if f" {_ascii_lower(term)} " in folded}


def invented_riojan_reference(source: str, output: str) -> set[str]:
    """Términos riojanos de ``output`` sin respaldo en ``source``.

    Comprobar cada localidad. La aclaración provincial es válida si
    el texto de salida también conserva una localidad de la fuente."""
    known = _riojan_terms(source)
    missing = _riojan_terms(output) - known
    if known & _riojan_terms(output):
        missing -= {"la rioja", "rioja"}
    return missing


# ── Localidad + bajada para piezas de una sola imagen ──────────
# Completa el chip de lugar y la bajada (texto corto ANTES del título) de
# AutomaticInstagramCard.tsx (ver docs/DECISIONS.md). Función separada de
# generate_caption: pauta y esquema propios, y así un cambio acá nunca
# arriesga el contrato/prompt ya validado de los captions.

_LOCALITY_DECK_SCHEMA = """
{
  "locality": "...",
  "deck": "..."
}
""".strip()

_LOCALITY_DECK_HIGHLIGHT_SCHEMA = """
{
  "locality": "...",
  "deck": "...",
  "highlight_phrase": "..."
}
""".strip()

_LOCALITY_DECK_PROMPT = f"""
Sos editor de "La Voz Riojana", medio digital de La Rioja, Argentina.

Salida obligatoria: JSON válido con exactamente estas claves:
{_LOCALITY_DECK_SCHEMA}

- "locality": la localidad, departamento o ciudad de La Rioja donde pasó el hecho (p.ej. "Chilecito", "Capital", "Famatina") SOLO si el texto la nombra explícitamente. Si el hecho pasó en dos lugares, poné los dos separados por " · " (p.ej. "Capital · Chilecito"); nunca más de dos. Si no hay ninguna localidad riojana concreta y verificable en el texto, dejalo vacío ("").
- "deck": una frase corta (máximo 90 caracteres) que funciona como bajada ANTES del título — agrega contexto o un dato (cuándo, quién, por qué importa), nunca repite ni parafrasea el título. Español rioplatense, sin emojis, sin comillas, sin punto final. Empezá con mayúscula y escribí los nombres propios (personas, lugares, clubes, organismos) con mayúscula, como en el texto.
- No inventes lugares, datos, cifras, armas, personas ni hechos que no estén en el texto.
""".strip()

_LOCALITY_DECK_HIGHLIGHT_PROMPT = _LOCALITY_DECK_PROMPT.replace(
    _LOCALITY_DECK_SCHEMA,
    _LOCALITY_DECK_HIGHLIGHT_SCHEMA,
).replace(
    '- No inventes lugares, datos, cifras, armas, personas ni hechos que no estén en el texto.',
    '- "highlight_phrase": elegí UNA frase de 2 a 4 palabras CONTIGUAS copiadas literalmente del título. Aplicá estas reglas en orden:\n'
    '  1. Debe expresar el núcleo de la noticia: acción + objeto, sujeto + decisión o resultado principal.\n'
    '  2. Priorizá la cláusula principal y la primera mitad del título.\n'
    '  3. No elijas sólo lugar, fecha, horario ni cierres genéricos como "en la ciudad", "durante la jornada" o "en distintos puntos".\n'
    '  4. No elijas las últimas palabras por el solo hecho de estar al final; usalas únicamente si allí está la acción o el resultado principal.\n'
    '  5. No empieces ni termines la frase con artículos, preposiciones o conjunciones. No reescribas ni agregues palabras.\n'
    'Se usará en azul o rojo dentro de la card.\n'
    '- No inventes lugares, datos, cifras, armas, personas ni hechos que no estén en el texto.',
)


_HIGHLIGHT_STOPWORDS = {
    "a", "al", "ante", "bajo", "con", "contra", "de", "del", "desde",
    "durante", "e", "el", "en", "entre", "hacia", "hasta", "la", "las",
    "lo", "los", "o", "para", "por", "que", "se", "sin", "sobre", "su",
    "sus", "tras", "un", "una", "y",
}

_HIGHLIGHT_GENERIC_WORDS = {
    "actualidad", "administración", "ahora", "área", "áreas", "autoridad",
    "autoridades", "ciudad", "comunidad", "departamento", "diferentes",
    "distinto", "distintos", "diversas", "diversos", "gobierno", "hoy",
    "institución", "jornada", "local", "localidad", "lugar", "mañana", "mes",
    "meses", "momento", "municipalidad", "municipio", "organismo", "parte",
    "policía", "policia", "provincia", "punto", "puntos", "región", "rioja",
    "riojana", "riojano", "sector", "sectores", "semana", "toda", "todas",
    "todo", "todos", "varias", "varios", "zona", "zonas",
    "lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo",
    "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
    "septiembre", "setiembre", "octubre", "noviembre", "diciembre",
    "este", "esta", "estos", "estas",
}

# Calificativos y auxiliares que no pueden abrir ni cerrar la frase: dejan el
# resaltado colgando ("empleado judicial por presunto", "agua este miércoles").
_HIGHLIGHT_WEAK_EDGES = {
    "presunto", "presunta", "presuntos", "presuntas", "supuesto", "supuesta",
    "supuestos", "supuestas", "nuevo", "nueva", "nuevos", "nuevas", "había",
    "habían", "fue", "fueron", "es", "son", "será", "serán", "está", "están",
    "muy", "más", "menos", "ese", "esa", "esos", "esas",
}

# Raíces de acciones/resultados frecuentes en títulos. Sólo se usan para
# permitir una frase ubicada al final cuando allí está realmente el hecho
# principal; no agregan ni reescriben texto.
_HIGHLIGHT_EVENT_PREFIXES = (
    "acord", "anunci", "aprob", "aument", "comenz", "confirm", "declar",
    "denunci", "despleg", "detuv", "disp", "fallec", "gan", "habilit",
    "inaugur", "investig", "lanz", "muri", "orden", "perdi", "present",
    "rechaz", "recuper", "reduj", "reforz", "realiz", "resolv", "secuestr",
    "suspend", "volc", "choc", "herid", "rob", "asalt", "allan", "imput",
    "conden", "rescat", "cort", "cerr", "apuñal", "bale", "dispar", "atropell",
    "incendi", "desapareci", "encontr", "hall", "clausur", "evacu", "inund",
    "estaf", "cobr", "pag",
)

_HIGHLIGHT_EVENT_NOUNS = {
    "acuerdo", "aumento", "choque", "condena", "detención", "incendio",
    "medida", "obras", "operativo", "plan", "reforma", "rescate", "corte",
    "cortes", "vuelco", "robo", "sumario", "coimas", "alerta", "paro",
}


def _normalized_title_word(value: str) -> str:
    """Normaliza sólo puntuación de borde, igual que FittedTitle.tsx."""
    return re.sub(r"^\W+|\W+$", "", str(value or "").casefold(), flags=re.UNICODE)


def _is_highlight_event_word(word: str) -> bool:
    return word in _HIGHLIGHT_EVENT_NOUNS or any(
        word.startswith(prefix) for prefix in _HIGHLIGHT_EVENT_PREFIXES
    )


def _highlight_candidate_score(normalized_title: list[str], start: int, length: int) -> float | None:
    """Aplica reglas estructurales y puntúa una ventana exacta del título."""
    window = normalized_title[start : start + length]
    if not 2 <= length <= 4 or len(window) != length or not all(window):
        return None
    if window[0] in _HIGHLIGHT_STOPWORDS or window[-1] in _HIGHLIGHT_STOPWORDS:
        return None
    if window[0] in _HIGHLIGHT_WEAK_EDGES or window[-1] in _HIGHLIGHT_WEAK_EDGES:
        return None
    if window[-1] in _HIGHLIGHT_GENERIC_WORDS:
        return None

    content = [word for word in window if word not in _HIGHLIGHT_STOPWORDS]
    informative = [
        word for word in content
        if word not in _HIGHLIGHT_GENERIC_WORDS and word not in _HIGHLIGHT_WEAK_EDGES
    ]
    event_count = sum(_is_highlight_event_word(word) for word in informative)
    if len(content) < 2 or len(informative) < 2:
        return None

    # Un cierre tardío sólo pasa si contiene una acción o resultado concreto.
    # Evita destacar por defecto frases como "distintos puntos de la ciudad".
    if len(normalized_title) >= 7 and start * 100 >= len(normalized_title) * 65 and event_count == 0:
        return None

    stopword_count = length - len(content)
    generic_count = len(content) - len(informative)
    return (
        sum(min(len(word), 10) for word in informative)
        + len(informative) * 6
        + event_count * 10
        # La acción al principio de la frase ("Murió el joven", "Corte de agua").
        + (6 if _is_highlight_event_word(window[0]) else 0)
        - stopword_count * 4
        - generic_count * 7
        - abs(length - 3.5) * 2
        - start * 1.35
    )


def _crosses_punctuation(words: list[str]) -> bool:
    """"Jubilación obligatoria: suspenderán" cruza los dos puntos: no es una frase."""
    return any(re.search(r"[:;,.!?]$", word) for word in words[:-1])


def _validated_highlight_phrase(title: str, phrase: str) -> str:
    """Acepta sólo una frase exacta que cumpla las reglas editoriales."""
    title_words = str(title or "").split()
    phrase_words = str(phrase or "").split()
    if not 2 <= len(phrase_words) <= 4:
        return ""
    normalized_phrase = [_normalized_title_word(word) for word in phrase_words]
    if not all(normalized_phrase):
        return ""
    normalized_title = [_normalized_title_word(word) for word in title_words]
    for start in range(0, len(title_words) - len(phrase_words) + 1):
        if normalized_title[start : start + len(phrase_words)] != normalized_phrase:
            continue
        if _highlight_candidate_score(normalized_title, start, len(phrase_words)) is None:
            return ""
        if _crosses_punctuation(title_words[start : start + len(phrase_words)]):
            return ""
        return " ".join(title_words[start : start + len(phrase_words)])
    return ""


def _select_highlight_phrase(title: str) -> str:
    """Fallback local: aplica las mismas reglas sin inventar texto."""
    words = str(title or "").split()
    normalized = [_normalized_title_word(word) for word in words]
    if len(words) < 2:
        return ""

    best: tuple[float, int, int] | None = None
    for length in range(2, min(4, len(words)) + 1):
        for start in range(0, len(words) - length + 1):
            if _crosses_punctuation(words[start : start + length]):
                continue
            score = _highlight_candidate_score(normalized, start, length)
            if score is None:
                continue
            candidate = (score, -start, length)
            if best is None or candidate > best:
                best = candidate

    if best is None:
        # Títulos demasiado cortos o genéricos: no se colorea nada antes que
        # forzar una frase sin sentido.
        return ""
    _score, neg_start, length = best
    start = -neg_start
    return " ".join(words[start : start + length])


def select_highlight_phrase(title: str) -> str:
    """API pública del selector local verificable para renders sin metadata previa."""
    return _select_highlight_phrase(title)


_WORD_RE = re.compile(r"\w+", re.UNICODE)


def _proper_forms(reference: str) -> dict[str, str]:
    """Palabras que la fuente escribe como nombre propio en medio de una oración.

    Se descartan títulos en MAYÚSCULAS ("DE", "EL"), artículos/preposiciones
    (el "La" de "La Rioja" no vuelve mayúscula cada "la") y palabras que la
    fuente también escribe en minúscula a mitad de oración.
    """
    forms: dict[str, str] = {}
    lowercase_seen: set[str] = set()
    for sentence in re.split(r"(?<=[.!?:])\s+|\n+", str(reference or "")):
        for word in _WORD_RE.findall(sentence)[1:]:
            key = word.casefold()
            if word == key:
                lowercase_seen.add(key)
            elif word[:1].isupper() and not word.isupper() and key not in _HIGHLIGHT_STOPWORDS:
                forms.setdefault(key, word)
    return {key: form for key, form in forms.items() if key not in lowercase_seen}


def restore_deck_casing(deck: str, reference: str) -> str:
    """Corrige una bajada que el modelo devolvió toda en minúsculas.

    Gemini suele entregar la bajada en minúscula ("la periodista fue invitada al
    programa de juana viale"). Sólo se tocan bajadas sin ninguna mayúscula: se
    restauran los nombres propios tal como los escribe la fuente y se capitaliza
    la primera letra. No agrega ni cambia palabras.
    """
    deck = str(deck or "").strip()
    if not deck or any(ch.isupper() for ch in deck):
        return deck
    forms = _proper_forms(reference)
    restored = _WORD_RE.sub(lambda m: forms.get(m.group(0).casefold(), m.group(0)), deck)
    return restored[:1].upper() + restored[1:]


def _locality_deck_fallback(reason: str, noticia: dict, *, include_highlight: bool = False) -> dict:
    result = {
        "locality": "",
        "deck": "",
        "locality_deck_fallback_used": True,
        "locality_deck_fallback_reason": reason,
    }
    if include_highlight:
        result["highlight_phrase"] = _select_highlight_phrase(noticia.get("titulo", ""))
    return result


def _verified_locality(raw: str, text: str) -> str:
    """Hasta dos lugares ("Capital · Chilecito"), cada uno escrito en la nota."""
    def fold(value: str) -> str:
        return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()

    haystack = fold(text)
    places = [p.strip(" .") for p in re.split(r"\s*[·|/,]\s*|\s+y\s+", raw.strip()) if p.strip(" .")]
    kept = [p for p in dict.fromkeys(places) if fold(p) in haystack]
    return " · ".join(kept[:2])[:60]


def generate_locality_and_deck(noticia: dict, *, include_highlight: bool = False) -> dict:
    """Completa localidad y bajada; opcionalmente, la frase destacada.

    ``include_highlight`` se activa desde Publicaciones manuales y, detrás
    de su flag propio, desde el lote automático. La frase siempre se toma
    de palabras contiguas del título; si Gemini no está disponible o propone
    texto ajeno, se usa un selector local que no inventa contenido.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key or api_key == "PENDIENTE":
        return _locality_deck_fallback("credential_missing", noticia, include_highlight=include_highlight)

    retry_count = int(os.getenv("GEMINI_RETRY_COUNT", "3"))
    retry_sleep  = float(os.getenv("GEMINI_RETRY_SLEEP", "2"))
    timeout      = float(os.getenv("GEMINI_TIMEOUT", "60"))
    model        = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    from utils.ai_client import chat_completion

    texto_body   = " ".join(noticia.get("parrafos", [])[:4])[:2000]
    user_content = f"Titulo: {noticia.get('titulo', '')}\nNoticia:\n{texto_body}"
    system_prompt = _LOCALITY_DECK_HIGHLIGHT_PROMPT if include_highlight else _LOCALITY_DECK_PROMPT

    for attempt in range(1, retry_count + 1):
        try:
            content = chat_completion(
                attempt=attempt,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_content},
                ],
                model=model,
                api_key=api_key,
                temperature=0.4,
                max_tokens=240 if include_highlight else 200,
                timeout=timeout,
                json_mode=True,
            )
            data = json.loads(content.strip())
            result = {
                "locality": _verified_locality(
                    str(data.get("locality") or ""),
                    f"{noticia.get('titulo', '')}. {texto_body}",
                ),
                "deck":     restore_deck_casing(
                    str(data.get("deck") or "").strip()[:90],
                    f"{noticia.get('titulo', '')}. {texto_body}",
                ),
                "locality_deck_fallback_used": False,
            }
            if include_highlight:
                title = str(noticia.get("titulo") or "")
                highlight_phrase = _validated_highlight_phrase(title, data.get("highlight_phrase") or "")
                if not highlight_phrase:
                    highlight_phrase = _select_highlight_phrase(title)
                result["highlight_phrase"] = highlight_phrase
            logger.info(f"Locality/deck OK: locality={result['locality']!r}")
            return result
        except Exception as e:
            logger.warning(f"Locality/deck intento {attempt}/{retry_count}: {e}")
            if attempt < retry_count:
                time.sleep(retry_sleep)

    logger.error(f"Locality/deck falló para: {noticia.get('titulo', '')[:60]}, usando vacío")
    return _locality_deck_fallback("gemini_failed", noticia, include_highlight=include_highlight)


def locality_deck_lazy_enabled() -> bool:
    """``LOCALITY_DECK_LAZY_ENABLED``: diferir localidad/bajada hasta la card de IG.

    Default ``False``: desplegar el código no cambia producción hasta que el
    host active el flag.
    """
    return os.getenv("LOCALITY_DECK_LAZY_ENABLED", "false").strip().lower() in {
        "1", "true", "yes", "on",
    }


def ensure_locality_and_deck(noticia: dict) -> bool:
    """Completa localidad/bajada diferidas justo antes de renderizar la card de IG.

    Con ``LOCALITY_DECK_LAZY_ENABLED`` la reescritura no llama a Gemini para
    esto y marca ``locality_deck_deferred``: sólo la card estática de
    Instagram usa estos campos y buena parte de las notas nunca llega a
    renderizarla. La cola social no guarda los párrafos, así que el contexto
    es el extracto + el caption ya generado sobre la nota original. Nunca
    bloquea la publicación: un fallo deja la card sin bajada, como antes.
    Devuelve True si completó los campos.
    """
    if not noticia.get("locality_deck_deferred"):
        return False
    from utils.visual_style import automatic_manual_visual_style_enabled

    parrafos = [str(p) for p in noticia.get("parrafos") or [] if str(p).strip()]
    if not parrafos:
        parrafos = [
            str(noticia.get(field) or "").strip()
            for field in ("excerpt", "texto_instagram")
            if str(noticia.get(field) or "").strip()
        ]
    include_highlight = automatic_manual_visual_style_enabled()
    data = generate_locality_and_deck(
        {"titulo": noticia.get("titulo", ""), "parrafos": parrafos},
        include_highlight=include_highlight,
    )
    noticia["locality"] = data["locality"]
    noticia["deck"] = data["deck"]
    if include_highlight and data.get("highlight_phrase") and not noticia.get("highlight_terms"):
        noticia["highlight_terms"] = [data["highlight_phrase"]]
    noticia.pop("locality_deck_deferred", None)
    return True
