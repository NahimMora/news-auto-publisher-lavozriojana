"""
Reescribe títulos de noticias con OpenAI para adaptarlos al estilo de La Voz Riojana.
Lee desde noticias_norewrite_*.json y escribe en noticias_meta.json (cola unificada para redes sociales).
"""
import copy
import re
import unicodedata
import os
import sys
import time
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv()

from utils.ai_client import chat_completion
from utils.file_manager import (
    JsonStateError,
    load_json,
    update_json,
    update_json_files,
)
from utils.category_performance import load_category_performance
from utils.durable_queue import DurableQueue
from utils.editorial_policy import evaluate_fallback_policy
from utils.editorial_priority import item_category, priority_interleave
from utils.editorial_router import apply_routing
from utils.news_filters import is_blocked
from utils.news_dedup import duplicate_reason
from utils import same_event
from utils import cost_controls
from utils.logging_setup import setup_logger
from utils.classifier import clasificar_con_resultado
from utils.judicial_sources import JUDICIAL_RULES, assess_judicial, is_judicial, min_score as judicial_min_score
from utils.paparazzi_relevance import score_international_impact, score_relevance
from utils.paths import data_dir
from utils.queue_events import record_queue_event
from utils.stage_result import StageResult, StageStatus, emit_stage_result, result_from_counts
from utils.url_normalization import url_hash
from utils.visual_style import automatic_manual_visual_style_enabled
from openIA.caption_generator import (
    generate_caption,
    generate_locality_and_deck,
    locality_deck_lazy_enabled,
)

logger = setup_logger("rewrite_news", "rewrite_news.log")

DATA_DIR = str(data_dir())
INPUT_FILES = [
    os.path.join(DATA_DIR, "noticias_norewrite_locales.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_policiales.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_interior.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_deportes.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_nuevarioja.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_fenix.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_mediosrioja.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_judiciales.json"),
    os.path.join(DATA_DIR, "noticias_norewrite_paparazzi.json"),
    # Infobae policiales: el scraper escribía desde 2026-08 pero nunca se leía
    # (KNOWN_ISSUES 95). Lo atrasado cae por ARTICLE_MAX_AGE_DAYS antes de la IA.
    os.path.join(DATA_DIR, "noticias_norewrite_infobae_policiales.json"),
]
META_OUTPUT = os.path.join(DATA_DIR, "noticias_meta.json")
WEB_OUTPUT = os.path.join(DATA_DIR, "noticias_web_pending.json")
REWRITE_STATE = os.path.join(DATA_DIR, "rewrite_queue_state.json")

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
GEMINI_RETRY_COUNT = int(os.getenv("GEMINI_RETRY_COUNT", "4"))
GEMINI_RETRY_SLEEP = float(os.getenv("GEMINI_RETRY_SLEEP", "3"))
GEMINI_TIMEOUT = float(os.getenv("GEMINI_TIMEOUT", "60"))

from utils import editorial_intent as intent

META_FIELDS = (
    "editorial_card", "import_id", "revision", "revision_reason", "rights", "edition",
    "titulo",
    "titulo_original",
    "titulo_instagram",
    "texto_instagram",
    "cta",
    "url",
    "canonical_url",
    "seccion",
    "seccion_scraper",
    "imagen_url",
    "video_url",
    "video_duration_seconds",
    "video_embed_url",
    "video_embed_author",
    "fecha",
    "source",
    "hashtag_localidad",
    "locality",
    "deck",
    "highlight_terms",
    "locality_deck_deferred",
    "queued_at",
    "fallbacks_used",
    "fallback_policy",
    "editorial_route",
    "route_by_channel",
    "route_reason",
    "topic_key",
    "topic_post_number",
    "material_update",
    "breaking",
    "routed_at_ts",
    "paparazzi_relevance_score",
    "international_impact_score",
    "judicial_relevance_score",
    # Escritos por otras etapas DESPUÉS de que la nota ya está en
    # noticias_meta.json (sync_meta_web_link tras publicar en Web,
    # select_publish_batch.py al armar el lote) — deben sobrevivir a
    # normalize_meta_queue(), que reconstruye cada ítem con este tuple en
    # CADA corrida, no sólo la primera vez. Omitirlos acá los borra en
    # silencio en el ciclo siguiente (ver docs/DECISIONS.md).
    "web_url",
    "noticia_url",
    "web_published_at",
    "web_slug",
    "web_post_id",
    "web_editorial",
    "selected_for_publish",
    "publish_batch_id",
    "publish_batch_at",
    "publish_bucket",
    "social_skip_reason",
    # Actualización de un hecho ya publicado (utils/same_event.py).
    "event_update",
    # Mismo hecho sin ancla comprobable: no se repite en una red donde ya salió.
    "event_related",
)

WEB_EXCLUDE_FIELDS = {
    # ``titulo_instagram`` se conserva en la cola web: es el titular de la
    # imagen OG de Facebook (LVR-IMPROVEMENT-0003).
    "texto_instagram",
    "cta",
    "dedup_key",
    "social_queued_at",
    "facebook_done",
    "instagram_done",
}

# ── Hashtags de localidades riojanas ────────────────────────
LOCALITY_HASHTAGS = [
    "#LaRioja", "#Chilecito", "#Famatina", "#Vinchina", "#Arauco",
    "#ChamicalRioja", "#Aimogasta", "#Chepes", "#Patquia", "#GeneralAngel",
    "#Tinogasta", "#AndalgalaRioja", "#CasaBlanca", "#Nonogasta",
    "#AnguinanRioja", "#SerroNegro", "#VillaUnion", "#Guandacol",
    "#SantaFlorentina", "#VillaFamatina", "#AmingoCiudad",
]

_LEGACY_PROMPT_TEMPLATE = """Sos el editor de "La Voz Riojana", un medio digital de noticias de La Rioja, Argentina.

Tu tarea es reescribir el TÍTULO de la siguiente noticia para que sea más atractivo, claro e impactante, respetando ESTRICTAMENTE estos criterios:

REGLAS:
- Máximo 100 caracteres en el título
- No inventar datos, armas, personas ni hechos que no estén en el texto original
- No agregar emociones ni adjetivos que no estén implícitos en la noticia
- Respetar los hechos tal cual son
- El título debe ser en español rioplatense (Argentina)
- El lector ya sabe que la noticia es de La Rioja: no agregues "de La Rioja", "riojano/a" ni "en la provincia", salvo que haga falta para distinguirla de un hecho nacional
- Título directo y llamativo: empezá por el hecho más fuerte, con verbo en voz activa y lenguaje de todos los días. Evitá las fórmulas de expediente ("abrió un sumario administrativo", "se llevó a cabo", "en el marco de", "procedió a"). Sin sensacionalismo ni signos de exclamación
- Si la noticia tiene una localidad claramente identificable de La Rioja, agregar UN solo hashtag de localidad al final del título. Si hay varias localidades o no se menciona ninguna específica, NO agregar hashtag.
- Hashtags disponibles: {hashtags}
- NO agregar hashtags de categoría (Policiales, Locales, etc.)
{reglas_fuente}
FORMATO DE RESPUESTA (solo esto, sin explicaciones):
TITULO: <título reescrito>
HASHTAG: <#HashtagLocalidad o NINGUNO>

NOTICIA ORIGINAL:
Título: {titulo}
Texto: {texto}
"""


PROMPT_TEMPLATE = intent.CORE + """
Titular concreto de 8 a 100 caracteres. Hecho, acción y sujeto antes que trámite institucional.
Conservá atribución y modalidad. Ubicá si evita confusiones, solo con evidencia del hecho.
Aprovechá el espacio para el dato que distingue esta noticia de otra, como un plazo,
una condición o una comparación. Si el título de origen quedó desmentido, descartalo.
No cortes nombres ni cifras. Devolvé solo JSON con titulo y hashtag, ambos cadenas.
Sin # en titulo. Hashtag separado del catálogo solo para un lugar inequívoco, si no cadena vacía."""
COMBINED_PROMPT = PROMPT_TEMPLATE + """
Sumá categoria (clasificación operativa) y topic (tema independiente de geografía).
Interior es geografía y nunca topic. Una investigación en Chilecito es Policiales.
Para ambos campos copiá un valor EXACTO de categories. El tema también debe ser una categoría
del catálogo, nunca una subcategoría libre. La categoría describe el hecho central, aunque aparezcan otros temas secundarios.
Clasificá las investigaciones de fiscalía en Policiales, los precios en Economia,
la actividad artística en Cultura o Espectaculos y las escuelas en Educacion.
En hashtag preferí la cadena vacía. Si elegís una etiqueta debe incluir su # inicial.
Solo sumá el puntaje indicado cuando se solicita."""


def _candidate_title(item, combined, score=""):
    import json
    from utils.classifier import CATEGORIAS
    rules = COMBINED_PROMPT if combined else PROMPT_TEMPLATE
    if is_judicial(item):
        rules += "\n" + JUDICIAL_RULES
    if score:
        rules += "\n" + (_RELEVANCE_RUBRIC if score == "relevancia" else _IMPACT_RUBRIC)
        rules += " Campo entero " + score
    data = dict(intent.material(item), hashtags=LOCALITY_HASHTAGS, categories=CATEGORIAS)
    result = chat_completion(messages=[{"role":"system","content":rules},
        {"role":"user","content":json.dumps(data, ensure_ascii=False)}],
        model=GEMINI_MODEL, api_key=os.getenv("GEMINI_API_KEY"), temperature=0.5 if combined else 0.7,
        timeout=GEMINI_TIMEOUT, max_tokens=260 if combined else 200, json_mode=True,
        stage="rewrite_combined" if combined else "rewrite_title")
    raw = json.loads(result)
    title, tag = intent.checked_title(item, raw, LOCALITY_HASHTAGS)
    if not combined:
        return title, tag
    out = {"titulo":title, "hashtag":tag}
    for field in ("categoria", "topic"):
        if not isinstance(raw.get(field), str):
            raise ValueError("Categoría ausente")
        value = next((c for c in CATEGORIAS if c.lower() == raw[field].lower()), None)
        if not value or field == "topic" and value == "Interior":
            raise ValueError("Tema inválido")
        out[field] = value
    if score:
        if type(raw.get(score)) is not int or not 0 <= raw[score] <= 10:
            raise ValueError("Puntaje inválido")
        out[score] = raw[score]
    return out


def _title_context(paragraphs):
    from utils.editorial_card import excerpt
    if os.getenv("EDITORIAL_TITLE_GUARD", "false").lower() == "true":
        return excerpt(paragraphs)
    return " ".join(paragraphs[:3])[:1500]


def _call_gemini(titulo: str, parrafos: list[str], reglas_fuente: str = "") -> tuple[str, str]:
    """Retorna (nuevo_titulo, hashtag). Lanza excepción si falla."""
    texto_resumen = _title_context(parrafos)
    prompt = _LEGACY_PROMPT_TEMPLATE.format(
        reglas_fuente=f"- {reglas_fuente}\n" if reglas_fuente else "",
        hashtags=", ".join(LOCALITY_HASHTAGS),
        titulo=titulo,
        texto=texto_resumen,
    )

    content = chat_completion(
        messages=[{"role": "user", "content": prompt}],
        model=GEMINI_MODEL,
        api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.7,
        max_tokens=200,
        timeout=GEMINI_TIMEOUT,
    ).strip()

    nuevo_titulo = titulo
    hashtag = ""
    for line in content.splitlines():
        if line.startswith("TITULO:"):
            nuevo_titulo = line[7:].strip()
        elif line.startswith("HASHTAG:"):
            val = line[8:].strip()
            if val and val.upper() != "NINGUNO":
                hashtag = val
    return nuevo_titulo, hashtag


_LEGACY_COMBINED_PROMPT = """Sos el editor de "La Voz Riojana", un medio digital de noticias de La Rioja, Argentina.
Con la noticia de abajo hacé TODO esto en una sola respuesta.

1) TÍTULO reescrito, más atractivo, claro e impactante:
- Máximo 100 caracteres.
- No inventar datos, armas, personas ni hechos que no estén en el texto original.
- No agregar emociones ni adjetivos que no estén implícitos; respetar los hechos tal cual son.
- Español rioplatense. El lector ya sabe que es de La Rioja: no agregues "de La Rioja", "riojano/a" ni "en la provincia", salvo que haga falta para distinguirla de un hecho nacional.
- Directo y llamativo: empezá por el hecho más fuerte, verbo en voz activa, lenguaje de todos los días. Sin fórmulas de expediente ni sensacionalismo ni signos de exclamación.
{reglas_fuente}
2) HASHTAG de localidad: sólo si la noticia tiene UNA localidad riojana claramente identificable, uno de estos: {hashtags}. Si no, "".

3) CATEGORÍA, una sola de: {categorias}
- Interior: localidades del interior de La Rioja (fuera de la capital). Policiales: crímenes, accidentes, detenciones, violencia, robos.
- Politica: gobierno, funcionarios, elecciones, legislatura, gestión pública. Sociedad: comunidad, vecinos, servicios, clima, ambiente, género.
- Economia: finanzas, precios, trabajo, empresas, industria, minería, agro. Salud: medicina, hospitales, salud pública.
- Educacion: escuelas, universidades, docentes, becas. Deportes: deporte y resultados.
- Cultura: arte, patrimonio, tradiciones, eventos culturales, turismo. Espectaculos: artistas, shows, TV, cine, música, farándula.
{puntaje}
Respondé SOLO este JSON: {{"titulo": str, "hashtag": str, "categoria": str{campo_puntaje}}}

NOTICIA ORIGINAL:
Título: {titulo}
Texto: {texto}
"""

_RELEVANCE_RUBRIC = (
    "4) RELEVANCIA (entero 0-10) de esta nota de farándula para una audiencia general argentina: 9-10 hecho mayor con "
    "figuras de primer nivel; 6-8 farándula relevante con figuras conocidas; 3-5 relleno; 0-2 trivial o sin figura relevante.\n"
)
_IMPACT_RUBRIC = (
    "4) IMPACTO (entero 0-10) de esta noticia internacional para el público argentino: 9-10 hecho mundial mayor o que afecta "
    "directamente a la Argentina; 7-8 relevante con repercusión regional; 4-6 interés moderado; 0-3 curiosidad lejana.\n"
)


def single_call_enabled() -> bool:
    return os.getenv("REWRITE_SINGLE_CALL_ENABLED", "false").strip().lower() in {"1", "true", "yes", "on", "si", "sí"}


def _call_combined(noticia: dict, reglas_fuente: str) -> dict | None:
    """Título, hashtag, categoría y puntaje en UNA llamada. ``None`` si la
    respuesta no sirve (se cae a las llamadas separadas de siempre)."""
    import json as _json

    from utils.classifier import CATEGORIAS

    source = str(noticia.get("source") or "").strip().lower()
    kind = "relevancia" if source.startswith("paparazzi") else "impacto" if "internacional" in source else ""
    if intent.enabled():
        try:
            return _candidate_title(noticia, True, kind)
        except (TypeError,ValueError):
            return None  # Solo una respuesta mal formada admite la ruta separada.
        except Exception as exc:
            raise RuntimeError("Proveedor de titulares no disponible: " + type(exc).__name__) from None
    texto = _title_context(noticia.get("parrafos") or [])
    prompt = _LEGACY_COMBINED_PROMPT.format(
        reglas_fuente=f"- {reglas_fuente}\n" if reglas_fuente else "",
        hashtags=", ".join(LOCALITY_HASHTAGS),
        categorias=", ".join(CATEGORIAS),
        puntaje=_RELEVANCE_RUBRIC if kind == "relevancia" else _IMPACT_RUBRIC if kind == "impacto" else "",
        campo_puntaje=f', "{kind}": int' if kind else "",
        titulo=noticia.get("titulo", ""),
        texto=texto,
    )
    try:
        raw = _json.loads(chat_completion(
            messages=[{"role": "user", "content": prompt}], model=GEMINI_MODEL, api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.5, max_tokens=260, timeout=GEMINI_TIMEOUT, json_mode=True, stage="rewrite_combined",
        ))
    except Exception as exc:  # noqa: BLE001 — se cae a las llamadas separadas
        logger.warning("Llamada única falló (%s): se usan las llamadas separadas", type(exc).__name__)
        return None
    if not isinstance(raw, dict):
        return None
    title = " ".join(str(raw.get("titulo") or "").split())
    category = next((c for c in CATEGORIAS if c.lower() == str(raw.get("categoria") or "").strip().lower()), "")
    if not title or len(title) > 140 or not category:
        logger.warning("Llamada única con respuesta inválida: se usan las llamadas separadas")
        return None
    hashtag = str(raw.get("hashtag") or "").strip()
    out = {"titulo": title, "hashtag": hashtag if hashtag in LOCALITY_HASHTAGS else "", "categoria": category}
    if kind:
        value = raw.get(kind)
        out[kind] = int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 10 else None
    return out


def rewrite_noticia(noticia: dict) -> dict:
    titulo_original = noticia.get("titulo", "")
    parrafos = noticia.get("parrafos", [])

    reglas = [JUDICIAL_RULES] if is_judicial(noticia) else []
    update = noticia.get("event_update")
    if isinstance(update, dict) and update.get("novedad"):
        reglas.append(
            f'Esta nota ACTUALIZA una ya publicada ("{update.get("of_title", "")}"). '
            f'Empezá el título por la novedad ({update["novedad"]}) y no repitas el título anterior'
        )
    if intent.enabled():
        intent.material(noticia)
    fallbacks_used: dict[str, bool] = {}
    combined = _call_combined(noticia, "\n- ".join(reglas)) if single_call_enabled() else None
    if combined:
        noticia["titulo_original"] = titulo_original
        noticia["titulo"] = combined["titulo"]
        noticia["hashtag_localidad"] = combined["hashtag"]
        noticia["rewrite_fallback_used"] = False
        logger.info(f"Reescrito (llamada única): {combined['titulo'][:70]}")
    for attempt in range(1, (1 if intent.enabled() else GEMINI_RETRY_COUNT) + 1):
        if combined:
            break
        try:
            nuevo_titulo, hashtag = _candidate_title(noticia, False) if intent.enabled() else _call_gemini(titulo_original, parrafos, "\n- ".join(reglas))
            noticia["titulo_original"] = titulo_original
            noticia["titulo"] = nuevo_titulo
            noticia["hashtag_localidad"] = hashtag
            logger.info(f"Reescrito: {nuevo_titulo[:70]}")
            break
        except Exception as e:
            if intent.enabled():
                raise ValueError("Revisión de titular requerida") from None
            logger.warning(f"Error Gemini intento {attempt}/{GEMINI_RETRY_COUNT}: {e}")
            if attempt < GEMINI_RETRY_COUNT:
                time.sleep(GEMINI_RETRY_SLEEP)
    else:
        # Si fallan todos los intentos, conservar título original
        logger.error(f"Gemini falló para: {titulo_original[:60]}, conservando original")
        noticia["titulo_original"] = titulo_original
        noticia["hashtag_localidad"] = ""
        noticia["rewrite_fallback_used"] = True
        fallbacks_used["original_title"] = True
    if "rewrite_fallback_used" not in noticia:
        noticia["rewrite_fallback_used"] = False

    if not intent.enabled() and os.getenv("EDITORIAL_TITLE_GUARD", "false").lower() == "true":
        from utils.editorial_card import supported_tag, review
        source_text = titulo_original + " " + " ".join(parrafos)
        noticia["hashtag_localidad"] = supported_tag(noticia.get("hashtag_localidad"), source_text, LOCALITY_HASHTAGS)
        warnings = review(source_text, noticia["titulo"])
        if warnings:
            raise ValueError("Revisión de título requerida: " + ",".join(warnings))

    # Clasificar con IA y sobreescribir sección
    noticia["seccion_scraper"] = noticia.get("seccion", "")
    if combined:
        noticia["seccion"] = combined["categoria"]
        noticia["classification_fallback_used"] = False
    else:
        classification = clasificar_con_resultado(noticia["titulo"], parrafos)
        noticia["seccion"] = classification.category
        noticia["classification_fallback_used"] = classification.fallback_used
        if classification.fallback_used:
            fallbacks_used["category"] = True

    if intent.enabled():
        category = noticia["seccion"]
        topic = combined["topic"] if combined else category
        card = intent.build(noticia, category, topic, noticia["titulo"])
        noticia.update(editorial_card=card, revision=card["revision"], import_id=card["articleId"])
        if card["topic"] == "policiales":
            noticia["seccion"] = "Policiales"
        card["legacyCategory"] = noticia["seccion"]

    # Score de relevancia (sólo paparazzi): farándula nacional sin curación
    # local, así que este es el único filtro editorial antes del cupo de IG.
    if combined and "relevancia" in combined:
        noticia["paparazzi_relevance_score"] = combined["relevancia"]
    elif str(noticia.get("source") or "").strip().lower().startswith("paparazzi"):
        relevance = score_relevance(noticia["titulo"], parrafos)
        noticia["paparazzi_relevance_score"] = relevance.score
        if relevance.fallback_used:
            fallbacks_used["paparazzi_relevance"] = True

    # Impacto (sólo internacionales): con PUBLISH_INTERNATIONAL_BUCKET_ENABLED
    # se publican sólo las de alto impacto (ver utils/publish_selection.py).
    if combined and "impacto" in combined:
        noticia["international_impact_score"] = combined["impacto"]
    elif "internacional" in str(noticia.get("source") or "").strip().lower():
        impact = score_international_impact(noticia["titulo"], parrafos)
        noticia["international_impact_score"] = impact.score
        if impact.fallback_used:
            fallbacks_used["international_impact"] = True

    # Generar caption estructurado (titulo mayusculas + que paso + lo relevante + el detalle + CTA)
    # Con CAPTION_LAZY_ENABLED se genera recién si una red lo necesita
    # (utils/cost_controls.py); las notas con video lo siguen generando acá.
    has_video = bool(noticia.get("video_url") or noticia.get("video_embed_url"))
    if noticia.get("editorialV1") or ((intent.active(noticia) or cost_controls.lazy_caption_enabled()) and not has_video):
        noticia["caption_deferred"] = True
    else:
        caption_data = generate_caption(noticia)
        noticia.update(caption_data)
        if caption_data.get("caption_fallback_used"):
            fallbacks_used["caption"] = True

    # Completar localidad/bajada para la card automática de una sola imagen
    # (AutomaticInstagramCard.tsx) — nunca bloquea la cola si falla: vacío
    # es un resultado válido, no un error de publicación.
    if intent.active(noticia):
        places = card["eventPlaces"]
        noticia.update(locality=places[0] if len(places) == 1 else "", locality_deck_deferred=False)
    elif locality_deck_lazy_enabled():
        # Sólo la card estática de IG usa estos campos: se generan al
        # renderizarla (meta/ig_client.py::_prepare_image), no por cada nota.
        noticia["locality_deck_deferred"] = True
        for field in ("locality", "deck", "highlight_terms"):
            noticia.pop(field, None)
    else:
        shared_visual_style = automatic_manual_visual_style_enabled()
        locality_deck_data = generate_locality_and_deck(
            noticia,
            include_highlight=shared_visual_style,
        )
        noticia["locality"] = locality_deck_data["locality"]
        noticia["deck"] = locality_deck_data["deck"]
        if shared_visual_style and locality_deck_data.get("highlight_phrase"):
            noticia["highlight_terms"] = [locality_deck_data["highlight_phrase"]]
        else:
            # Mantiene el flag reversible incluso si se reprocesa una entrada
            # creada mientras la paridad visual estaba activa.
            noticia.pop("highlight_terms", None)
        if locality_deck_data.get("locality_deck_fallback_used"):
            fallbacks_used["locality_deck"] = True

    noticia.setdefault("queued_at", int(time.time()))
    noticia["fallbacks_used"] = fallbacks_used
    return noticia


def _queue_key(noticia: dict) -> str:
    url = noticia.get("canonical_url") or noticia.get("url") or ""
    if url:
        return f"link:{url_hash(url)}"
    basis = "|".join(str(noticia.get(key) or "") for key in ("titulo_original", "titulo", "fecha"))
    return f"item:{url_hash(basis)}"


def _drop_empty(value):
    if isinstance(value, dict):
        return {
            key: copy.deepcopy(item) if key == "editorial_card" else _drop_empty(item)
            for key, item in value.items()
            if item is not None and item != "" and item != [] and item != {}
        }
    if isinstance(value, list):
        return [_drop_empty(item) for item in value if item not in (None, "", [], {})]
    return value


def build_meta_item(noticia: dict) -> dict:
    """Construye la cola social/Meta sin arrastrar el cuerpo completo scrapeado."""
    item = {
        key: copy.deepcopy(noticia.get(key))
        for key in META_FIELDS
        if key in noticia
    }
    parrafos = noticia.get("parrafos") or []
    if parrafos:
        item["excerpt"] = str(parrafos[0]).strip()
    if noticia.get("editorial_card"):
        item["caption_deferred"] = bool(noticia.get("caption_deferred"))
        item["excerpt"] = noticia["editorial_card"]["headline"]
    item["meta_queue_key"] = _queue_key(noticia)
    item.setdefault("queued_at", int(time.time()))
    return _drop_empty(item)


def build_web_item(noticia: dict, editorial_seed: dict | None = None) -> dict:
    """Construye la cola web con la noticia scrapeada original."""
    item = copy.deepcopy(noticia)
    seed = editorial_seed or {}
    title_for_web = str(seed.get("titulo_instagram") or item.get("titulo_instagram") or "").strip()
    category_for_web = str(seed.get("seccion") or item.get("seccion") or "").strip()
    for key in WEB_EXCLUDE_FIELDS:
        item.pop(key, None)
    if intent.active(seed):
        for key in ("editorial_card", "revision", "revision_reason", "import_id"):
            if key in seed:
                item[key] = copy.deepcopy(seed[key])
        title_for_web = ""
    if title_for_web:
        original_title = item.get("titulo")
        if original_title and original_title != title_for_web:
            item["titulo_original_scrapeado"] = original_title
        item["titulo"] = title_for_web
    if category_for_web:
        item["categoria"] = category_for_web
    if seed.get("fallbacks_used"):
        item["rewrite_fallbacks_used"] = copy.deepcopy(seed["fallbacks_used"])
    if seed.get("fallback_policy"):
        item["rewrite_fallback_policy"] = copy.deepcopy(seed["fallback_policy"])
    item["web_queue_key"] = _queue_key(noticia)
    item["web_queued_at"] = int(time.time())
    return _drop_empty(item)


def append_queue_items(
    *,
    original_noticia: dict,
    rewritten_noticia: dict,
    pending_meta: list[dict],
    pending_web: list[dict],
) -> tuple[bool, bool]:
    """Agrega Meta desde la noticia reescrita y Web desde la scrapeada original."""
    meta_added = False if rewritten_noticia.get("editorialV1") else _append_unique(
        pending_meta, build_meta_item(rewritten_noticia), "meta_queue_key")
    web_added = _append_unique(
        pending_web,
        build_web_item(original_noticia, editorial_seed=rewritten_noticia),
        "web_queue_key",
    )
    return meta_added, web_added


def _append_unique(queue: list[dict], item: dict, key_field: str) -> bool:
    key = item.get(key_field)
    if key and any(existing.get(key_field) == key for existing in queue):
        logger.info(f"Ya en cola {key_field}: {item.get('titulo', '')[:60]}")
        return False
    reason = duplicate_reason(item, queue, key_fields=(key_field, "canonical_url", "url"))
    if reason:
        logger.info(
            "Descartado duplicado cross-fuente (%s): %s",
            reason,
            item.get("titulo", "")[:60],
        )
        return False
    queue.append(item)
    return True


def _prune_queue(path: str, *, ttl_days: int, time_field: str) -> int:
    cutoff = int(time.time()) - ttl_days * 86400
    expired: list[dict] = []

    def prune(queue):
        for item in queue:
            try:
                timestamp = int(item.get(time_field, item.get("queued_at", cutoff)) or cutoff)
            except (TypeError, ValueError):
                timestamp = cutoff
            if timestamp < cutoff:
                expired.append(copy.deepcopy(item))
        return [item for item in queue if item not in expired]

    update_json(path, prune, [], expected_type=list)
    if expired:
        for item in expired:
            record_queue_event(
                stage="rewrite_output_ttl",
                status="expired",
                reason=f"ttl_exceeded:{ttl_days}d",
                item=item,
                metadata={"queue": os.path.basename(path)},
            )
        logger.info("%s: %s entradas expiradas (>%sd)", os.path.basename(path), len(expired), ttl_days)
    return len(expired)


def normalize_meta_queue() -> list[dict]:
    """Migra entradas completas viejas hacia la cola web y deja Meta en formato social."""
    stats = {"web_added": 0, "normalized": False}

    def migrate(files):
        pending = files[META_OUTPUT]
        pending_web = files[WEB_OUTPUT]
        for item in pending:
            if item.get("parrafos") and (
                item.get("imagen")
                or item.get("imagen_optimizada")
                or item.get("imagen_url")
            ):
                if _append_unique(pending_web, build_web_item(item), "web_queue_key"):
                    stats["web_added"] += 1
        normalized = [build_meta_item(item) for item in pending]
        stats["normalized"] = normalized != pending
        files[WEB_OUTPUT] = pending_web
        files[META_OUTPUT] = normalized
        return files

    values = update_json_files(
        {
            META_OUTPUT: ([], list),
            WEB_OUTPUT: ([], list),
        },
        migrate,
        save_order=[WEB_OUTPUT, META_OUTPUT],
    )
    if stats["web_added"]:
        logger.info(
            "Migradas %s entradas completas a noticias_web_pending.json",
            stats["web_added"],
        )
    if stats["normalized"]:
        logger.info("noticias_meta.json normalizado al formato social/Meta")
    return values[META_OUTPUT]


ARTICLE_MAX_AGE_DAYS = int(os.getenv("ARTICLE_MAX_AGE_DAYS", "1"))
_ARTICLE_NOT_BEFORE_RAW = str(os.getenv("ARTICLE_NOT_BEFORE_DATE") or "").strip()
ARTICLE_NOT_BEFORE_DATE = (
    date.fromisoformat(_ARTICLE_NOT_BEFORE_RAW)
    if _ARTICLE_NOT_BEFORE_RAW
    else None
)


def _is_too_old(noticia: dict) -> bool:
    """Descarta artículos anteriores al corte operativo o demasiado antiguos."""
    fecha = noticia.get("fecha")
    if not fecha:
        return ARTICLE_NOT_BEFORE_DATE is not None
    try:
        article_date = date.fromisoformat(str(fecha)[:10])
        if ARTICLE_NOT_BEFORE_DATE and article_date < ARTICLE_NOT_BEFORE_DATE:
            return True
        return article_date < date.today() - timedelta(days=ARTICLE_MAX_AGE_DAYS)
    except ValueError:
        return ARTICLE_NOT_BEFORE_DATE is not None


def _expiry_reason(noticia: dict) -> str:
    fecha = str(noticia.get("fecha") or "")
    try:
        article_date = date.fromisoformat(fecha[:10])
    except ValueError:
        article_date = None
    if ARTICLE_NOT_BEFORE_DATE and article_date is None:
        return (
            "article_date_unverifiable_for_cutoff:"
            f"{ARTICLE_NOT_BEFORE_DATE.isoformat()}"
        )
    if (
        ARTICLE_NOT_BEFORE_DATE
        and article_date
        and article_date < ARTICLE_NOT_BEFORE_DATE
    ):
        return f"article_before_cutoff:{ARTICLE_NOT_BEFORE_DATE.isoformat()}"
    return f"article_age_exceeded:{ARTICLE_MAX_AGE_DAYS}d"


_NON_LOCAL_SOURCE_MARKERS = ("paparazzi", "infobae", "internacional")
# Nunca son el mismo caso que un comunicado judicial: no gastan contexto.
_NON_JUDICIAL_CATEGORIES = {"deportes", "espectaculos", "cultura"}


def _recent_local_titles(*, hours: int | None = None, limit: int = 80) -> list[str]:
    """Títulos originales de notas locales encoladas en las últimas horas.

    Contra estos se decide si una nota judicial es el mismo caso que ya cubrió
    Tiempo Popular, Nueva Rioja, Fénix o la otra fuente judicial.
    """
    window = hours if hours is not None else int(os.getenv("JUDICIAL_DEDUP_HOURS", "72"))
    cutoff = int(time.time()) - window * 3600
    rows = []
    for item in load_json(META_OUTPUT, [], expected_type=list):
        if not isinstance(item, dict):
            continue
        source = str(item.get("source") or "").lower()
        queued = item.get("queued_at")
        if any(marker in source for marker in _NON_LOCAL_SOURCE_MARKERS):
            continue
        if item_category(item) in _NON_JUDICIAL_CATEGORIES:
            continue
        if not isinstance(queued, (int, float)) or queued < cutoff:
            continue
        title = str(item.get("titulo_original") or item.get("titulo") or "").strip()
        if title:
            rows.append((queued, title))
    rows.sort(reverse=True)
    return [title for _queued, title in rows[:limit]]


def _judicial_gate(noticia: dict) -> tuple[str, str]:
    """``("pass", "")``, ``("drop", motivo)`` o ``("retry", motivo)``."""
    assessment = assess_judicial(
        str(noticia.get("titulo") or ""),
        noticia.get("parrafos") or [],
        _recent_local_titles(),
    )
    if assessment.score is None:
        return "retry", f"judicial_score_unavailable:{assessment.error_type}"
    noticia["judicial_relevance_score"] = assessment.score
    if assessment.duplicate_of:
        return "drop", f"duplicate_judicial_case:{assessment.duplicate_of[:80]}"
    if assessment.score < judicial_min_score():
        return "drop", f"judicial_low_score:{assessment.score}"
    return "pass", ""


_ALERT_WORDS = ("alerta", "alertas", "aviso", "avisos")
_MET_WORDS = (
    "lluvia", "tormenta", "viento", "zonda", "nevada", "nieve", "granizo", "calor extremo",
    "temperaturas extremas", "frio extremo", "niebla", "meteorolog",
)


_ALERT_LEAD = re.compile(
    r"\b(?:alertas?|avisos?) (?:amarilla|naranja|roja)s?\b|\b(?:emitio|emitieron|rige|rigen|activo|activaron) (?:una |un |la |el )?(?:alerta|aviso)\b"
)


def is_weather_alert_news(noticia: dict) -> bool:
    """Nota de otro medio sobre una alerta meteorológica ("Emiten alerta por
    tormentas…"). Con ``WEATHER_ALERT_NEWS_SMN_ONLY`` no se publica: las
    alertas salen sólo del feed oficial del SMN, como historia de alerta."""
    if os.getenv("WEATHER_ALERT_NEWS_SMN_ONLY", "false").strip().lower() not in {"1", "true", "yes", "on"}:
        return False
    text = " ".join(
        str(noticia.get(field) or "") for field in ("titulo_original", "titulo")
    )
    folded = "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    ).lower()
    words = set(re.findall(r"[a-z]+", folded))
    if any(w in words for w in _ALERT_WORDS) and any(m in folded for m in _MET_WORDS):
        return True
    # El título no siempre lo dice ("Vientos de más de 100 km/h afectarán…"):
    # el primer párrafo, sólo con fórmulas inequívocas de una alerta emitida.
    lead = "".join(
        c for c in unicodedata.normalize("NFD", str((noticia.get("parrafos") or [""])[0] or ""))
        if unicodedata.category(c) != "Mn"
    ).lower()
    return bool(_ALERT_LEAD.search(lead)) and any(m in lead for m in _MET_WORDS)


def _find_early_duplicate(noticia: dict) -> str | None:
    """Duplicado cross-fuente detectado ANTES de pagar las llamadas de IA
    (reescritura, clasificación, caption, localidad).

    Usa sólo campos del scraping original (titulo/canonical_url/url) contra
    lo que ya está en las colas de salida — la misma noción de "duplicado"
    que ya aplicaba `_append_unique` después de la reescritura, adelantada
    para no gastar Gemini en una nota que de todos modos se iba a descartar
    por ser la misma historia que ya cubrió otra fuente.
    """
    probe = {
        "titulo": noticia.get("titulo"),
        "canonical_url": noticia.get("canonical_url"),
        "url": noticia.get("url"),
    }
    for path in (META_OUTPUT, WEB_OUTPUT):
        existing = load_json(path, [], expected_type=list)
        reason = duplicate_reason(probe, existing, key_fields=("canonical_url", "url"))
        if reason:
            return f"{os.path.basename(path)}:{reason}"
    return None


def _append_output(path: str, item: dict, key_field: str) -> bool:
    added = False

    def append(queue):
        nonlocal added
        if not isinstance(queue, list):
            raise ValueError(f"{path} debe contener una lista")
        added = _append_unique(queue, item, key_field)
        return queue

    update_json(path, append, [], expected_type=list)
    return added


def run_rewrite_pipeline(*, processor=None) -> StageResult:
    """Transfiere staging a Processing durable y procesa con recuperación idempotente."""
    started = time.monotonic()
    processor = processor or rewrite_noticia
    os.makedirs(DATA_DIR, exist_ok=True)
    queue = DurableQueue(
        REWRITE_STATE,
        "rewrite",
        max_attempts=int(os.getenv("REWRITE_MAX_ATTEMPTS", "3")),
    )

    try:
        recovered = queue.recover_processing()
        ingested = sum(queue.transfer_from_legacy(path) for path in INPUT_FILES)
        normalize_meta_queue()
        output_expired = _prune_queue(
            META_OUTPUT,
            ttl_days=int(os.getenv("SOCIAL_QUEUE_TTL_DAYS", "30")),
            time_field="queued_at",
        ) + _prune_queue(
            WEB_OUTPUT,
            ttl_days=int(os.getenv("WEB_QUEUE_TTL_DAYS", "30")),
            time_field="web_queued_at",
        )
        snapshot = queue.snapshot()
    except (JsonStateError, ValueError) as exc:
        logger.error("No se pudo preparar la cola durable de reescritura: %s", exc)
        return StageResult(
            "rewrite",
            StageStatus.FAILED,
            failed=1,
            duration_seconds=time.monotonic() - started,
            error_type="state_error",
            details={"message": str(exc)},
        )

    pending_count = len(snapshot["pending"])
    if pending_count == 0:
        return StageResult(
            "rewrite",
            StageStatus.NO_WORK,
            expired=output_expired,
            duration_seconds=time.monotonic() - started,
            details={"ingested": ingested, "recovered": recovered},
        )

    processed = 0
    succeeded = 0
    failed = 0
    expired = output_expired
    deferred = 0
    meta_added = 0
    web_added = 0
    fallback_count = 0
    duplicates_avoided = 0
    national_web_skipped = 0
    # Cargado una sola vez por corrida (no por noticia) — ver
    # utils/category_performance.py y docs/DECISIONS.md.
    category_performance = load_category_performance()

    while True:
        job = queue.claim_one()
        if not job:
            break
        item_id = job["id"]
        noticia = copy.deepcopy(job["payload"])
        processed += 1

        if is_blocked(noticia, stage="rewrite"):
            queue.dead_letter(item_id, "blocked_by_editorial_keyword")
            record_queue_event(
                stage="rewrite",
                status="dead_letter",
                reason="blocked_by_editorial_keyword",
                item=noticia,
            )
            succeeded += 1
            continue

        if _is_too_old(noticia):
            expiry_reason = _expiry_reason(noticia)
            queue.expire(item_id, expiry_reason)
            record_queue_event(
                stage="rewrite",
                status="expired",
                reason=expiry_reason,
                item=noticia,
            )
            expired += 1
            succeeded += 1
            continue

        if is_weather_alert_news(noticia):
            queue.dead_letter(item_id, "weather_alert_smn_only")
            record_queue_event(stage="rewrite", status="dead_letter", reason="weather_alert_smn_only", item=noticia)
            succeeded += 1
            continue

        early_duplicate = _find_early_duplicate(noticia)
        if early_duplicate:
            reason = f"duplicate_before_rewrite:{early_duplicate}"
            queue.dead_letter(item_id, reason)
            record_queue_event(
                stage="rewrite",
                status="dead_letter",
                reason=reason,
                item=noticia,
            )
            duplicates_avoided += 1
            succeeded += 1
            continue

        if is_judicial(noticia):
            action, reason = _judicial_gate(noticia)
            if action == "retry":
                destination = queue.fail(item_id, reason, retryable=True)
                record_queue_event(
                    stage="rewrite",
                    status="failed" if destination == "pending" else "dead_letter",
                    reason=reason,
                    item=noticia,
                )
                failed += 1
                if destination == "pending":
                    deferred += 1
                continue
            if action == "drop":
                queue.dead_letter(item_id, reason)
                record_queue_event(stage="rewrite", status="dead_letter", reason=reason, item=noticia)
                if reason.startswith("duplicate_"):
                    duplicates_avoided += 1
                succeeded += 1
                continue

        if same_event.enabled() and not is_judicial(noticia):
            check = same_event.assess_same_event(noticia)
            if check.error_type:
                destination = queue.fail(item_id, "same_event_unavailable", retryable=True)
                failed += 1
                deferred += int(destination == "pending")
                record_queue_event(stage="rewrite", status="failed", reason="same_event_unavailable", item=noticia)
                continue
            if check.relation == "duplicate":
                reason = f"same_event_duplicate:{check.match.get('title', '')[:80]}"
                queue.dead_letter(item_id, reason)
                record_queue_event(stage="rewrite", status="dead_letter", reason=reason, item=noticia)
                duplicates_avoided += 1
                succeeded += 1
                continue
            if check.relation == "update":
                noticia["event_update"] = check.update_payload()
            elif check.related:
                noticia["event_related"] = check.related_payload()

        if cost_controls.paparazzi_enabled() and str(noticia.get("source") or "").strip().lower().startswith("paparazzi"):
            passed, reason, _score = cost_controls.paparazzi_gate(noticia)
            if not passed:
                queue.dead_letter(item_id, reason)
                record_queue_event(stage="rewrite", status="dead_letter", reason=reason, item=noticia)
                succeeded += 1
                continue

        original = copy.deepcopy(noticia)
        try:
            from utils import editorial_card
            from utils.ai_client import article_context

            token = article_context.set(editorial_card.identity(original))
            try:
                rewritten = processor(noticia)
            finally:
                article_context.reset(token)
            if os.getenv("EDITORIAL_CARD_SHADOW", "false").lower() == "true":
                card = editorial_card.derive(original, rewritten)
                logger.info("Ficha sombra %s evidencias=%d alertas=%s", card["schema"], len(card["evidence"]), card["uncertainty"])
        except Exception as exc:
            destination = queue.fail(
                item_id,
                f"{type(exc).__name__}:{exc}",
                retryable=True,
            )
            record_queue_event(
                stage="rewrite",
                status="failed" if destination == "pending" else "dead_letter",
                reason="rewrite_exception",
                item=original,
                metadata={"error_type": type(exc).__name__, "message": str(exc)},
            )
            failed += 1
            if destination == "pending":
                deferred += 1
            continue

        decision = evaluate_fallback_policy(
            original,
            rewritten.get("fallbacks_used") or {},
        )
        rewritten["fallback_policy"] = decision.to_dict()
        if not decision.allowed:
            queue.dead_letter(item_id, decision.reason or "fallback_blocked")
            record_queue_event(
                stage="rewrite",
                status="dead_letter",
                reason=decision.reason or "fallback_blocked",
                item=rewritten,
                metadata={"fallbacks": list(decision.fallbacks)},
            )
            failed += 1
            continue

        # Router editorial: sólo para noticias que efectivamente van a cola
        # (no para las bloqueadas por política de fallback arriba). Aditivo
        # y resiliente: un fallo acá nunca reintenta la reescritura ni la
        # llamada a OpenAI; se conserva "automatic" por omisión.
        try:
            routing_decision = apply_routing(rewritten, category_performance=category_performance)
            rewritten.update(routing_decision.to_dict())
        except (JsonStateError, ValueError) as exc:
            logger.warning("Router editorial falló, se conserva comportamiento actual: %s", exc)

        try:
            meta_item = build_meta_item(rewritten)
            web_item = build_web_item(original, editorial_seed=rewritten)
            draft = bool(rewritten.get("editorialV1"))
            if not draft and _append_output(META_OUTPUT, meta_item, "meta_queue_key"):
                meta_added += 1
            if not draft and cost_controls.national_web_skip_enabled() and cost_controls.is_national(rewritten):
                national_web_skipped += 1
                logger.info("Nacional sin vínculo riojano: no va a la web (%s)", str(rewritten.get("titulo") or "")[:70])
            elif _append_output(WEB_OUTPUT, web_item, "web_queue_key"):
                web_added += 1
            queue.complete(
                item_id,
                {
                    "meta_queue_key": meta_item.get("meta_queue_key"),
                    "web_queue_key": web_item.get("web_queue_key"),
                    "fallback_policy": decision.to_dict(),
                },
            )
            if decision.degraded:
                fallback_count += 1
                record_queue_event(
                    stage="rewrite",
                    status="degraded",
                    reason="fallback_published_to_queue",
                    item=rewritten,
                    metadata={"fallbacks": list(decision.fallbacks)},
                )
            succeeded += 1
        except (JsonStateError, ValueError) as exc:
            destination = queue.fail(item_id, f"state_write_error:{exc}", retryable=True)
            failed += 1
            if destination == "pending":
                deferred += 1
            record_queue_event(
                stage="rewrite",
                status="failed",
                reason="state_write_error",
                item=rewritten,
                metadata={"message": str(exc)},
            )

    result = result_from_counts(
        "rewrite",
        received=pending_count,
        selected=pending_count,
        processed=processed,
        succeeded=succeeded,
        failed=failed,
        deferred=deferred,
        expired=expired,
        duration_seconds=time.monotonic() - started,
        details={
            "ingested": ingested,
            "recovered": recovered,
            "meta_added": meta_added,
            "web_added": web_added,
            "fallback_count": fallback_count,
            "duplicates_avoided": duplicates_avoided,
            "national_web_skipped": national_web_skipped,
            "state_path": REWRITE_STATE,
        },
    )
    if fallback_count and result.status == StageStatus.SUCCESS:
        result.status = StageStatus.DEGRADED
        result.error_type = "fallback_used"
    logger.info(
        "Reescritura status=%s procesadas=%s exitosas=%s fallidas=%s expiradas=%s",
        result.status.value,
        result.processed,
        result.succeeded,
        result.failed,
        result.expired,
    )
    return result


def main() -> StageResult:
    return run_rewrite_pipeline()


if __name__ == "__main__":
    raise SystemExit(emit_stage_result(main()))
