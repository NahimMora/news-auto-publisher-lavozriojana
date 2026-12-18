"""Planificador audiovisual automático del laboratorio (determinista).

Entrada: el insumo normalizado de ``prepare.py`` (guion validado por tramos,
palabras con tiempo real de la voz, medios elegibles, lugar del nomenclador).
Salida: el plan ``motion-lab/1`` que renderiza ``MotionLabReel``.

Reglas generales, sin excepciones por noticia: la semántica de cada tramo
(léxico + tipo de tramo + datos verificados del guion) elige familia de
recursos; la disponibilidad de medios y la sensibilidad la acotan; una
rotación con memoria evita repetir layout, subtítulo y transición seguidos;
las coordenadas salen de zonas de la retícula y del aspecto/foco de cada foto.
Misma entrada + misma semilla → mismo plan (``plan_hash``).
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

from lab.motion import detect, style

FPS = 30
VERSION = "motion-lab/5.1"
ACCENT = {"um": "#D7192A", "du": "#D7192A"}
BADGE = {"um": "ÚLTIMO MOMENTO", "du": "DATO ÚTIL"}  # "Último momento" sólo en registro urgente
SECTION_BADGE = {"sociedad": "SOCIEDAD", "economia": "ECONOMÍA", "salud": "SALUD", "educacion": "EDUCACIÓN", "interior": "INTERIOR",
                 "politica": "POLÍTICA", "cultura": "CULTURA", "espectaculos": "ESPECTÁCULOS", "deportes": "DEPORTES"}
# Gráficos que escriben texto propio: mientras están en pantalla no hace falta subtítulo.
TEXT_GRAPHICS = {"cta", "counter", "calendar", "cartel", "chips", "clock", "clockrange", "keyfact", "ribbon", "ring", "stamp", "steps",
                 "tags", "tally", "thermometer", "tip", "trend", "bars", "quote",
                 "fraction", "delta", "progress", "score", "rank", "phone", "checklist", "weekdays", "minmax", "gauge", "raingauge",
                 "distance", "route", "timeline", "duration", "receipt", "alertlevel", "web"}
# motion-lab/5: casos del corpus que antes caían en un contador o una ficha genérica.
NEW_COMPONENTS = {
    "fraction": (75, "Proporción (X de cada Y)"), "delta": (76, "Variación porcentual antes/ahora"), "progress": (77, "Avance de obra"),
    "score": (78, "Marcador deportivo"), "rank": (79, "Podio / puesto"), "phone": (80, "Teléfono útil"), "checklist": (81, "Requisitos con tildes"),
    "weekdays": (82, "Días de la semana"), "minmax": (83, "Máxima y mínima"), "gauge": (84, "Velocímetro (viento)"),
    "raingauge": (85, "Pluviómetro"), "distance": (86, "Distancia en ruta"), "route": (87, "Escudo de ruta y mojón"),
    "timeline": (88, "Línea de tiempo"), "duration": (89, "Duración en celdas"), "receipt": (90, "Ticket de precios"),
    "alertlevel": (91, "Nivel de alerta"), "web": (92, "Sitio web / trámite online"), "quote": (9, "Cita editorial"),
}
# Ícono 3D de cada componente nuevo (nombre de style.ICON_EMOJI).
NEW_ICON = {"fraction": "person", "progress": "worker", "phone": "call", "weekdays": "weekcal", "minmax": "thermo", "gauge": "wind",
            "distance": "pin", "duration": "hourglass", "receipt": "receipt", "alertlevel": "warning", "web": "globe", "checklist": "clipboard"}
# Palabra de la voz en la que aparece cada dato (el gráfico entra cuando se dice).
TRIGGER = {"fraction": r"cada", "delta": r"%|ciento|aument|baj|cay|sub", "progress": r"avance|%|ciento", "score": r"^\d+$",
           "rank": r"lugar|puesto|posici|campe", "phone": r"\d{3}", "weekdays": r"lunes|martes|miercoles|jueves|viernes|sabado|domingo",
           "minmax": r"maxim|minim", "gauge": r"km|kilometr", "raingauge": r"mm|milimetr", "distance": r"km|kilometr", "route": r"ruta",
           "timeline": r"^(19|20)\d\d", "duration": r"dias|horas|semanas|meses", "receipt": r"\$", "alertlevel": r"alerta",
           "web": r"\.|online|linea", "quote": r".", "checklist": r"requisit|llevar|present"}


def new_graphic(name: str, d: dict, bwords: list[dict], f0: int, f1: int) -> dict:
    """Gráfico de un componente detectado: entra en la palabra que dice el dato (nunca antes de 3 cuadros
    ni tan tarde que no llegue a leerse)."""
    w = _word_at(bwords, TRIGGER.get(name, r"."))
    at = max(3, min((w if w is not None else f0) - f0 - 4, f1 - f0 - 45))
    data = dict(d, at=at)
    if name in NEW_ICON:
        data["icon"] = NEW_ICON[name]
    if name == "distance":
        data["car_file"] = style.icon_file("car")
    if name == "rank":
        data["file"] = f"lab/_emoji/{style.MEDAL.get(int(d['pos']), '1f3c5')}.webp"
    if name == "checklist" and d.get("items") and isinstance(d["items"][0], str):
        data["items"] = [{"text": t, "at": at + 10 + i * 14} for i, t in enumerate(d["items"])]
    return {"type": name, "from": 0, "to": f1 - f0, "data": data}
ALERT_COLORS = {"amarilla": "#FFC400", "naranja": "#FF7A1A", "roja": "#D7192A"}

LEX = {
    "storm": r"tormenta|lluvia|precipitac|chaparr|aguacero|temporal",
    "electric": r"(?:tormenta|actividad|descarga)s? electric|\brayos?\b|relampag",  # "tableros eléctricos" no es tormenta
    "hail": r"granizo|granizad",
    "wind": r"viento|rafaga|zonda",
    "heat": r"calor|temperatura|grados|termic|sofoc",
    "fire": r"incendi|fuego|llama|humo|bombero",
    "money": r"\$|peso|dolar|precio|costo|cuota|canasta|tarifa|salario|sueldo|presupuesto|aument",  # "millones" solo no es plata (236 millones de años)
    "percent": r"%|por ciento|porcentaje",
    "dengue": r"dengue|mosquit|repelente",
    "health": r"vacun|salud|hospital|herid|sanitari",
    "date": r"\b(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo|enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b",
    "water": r"\bagua\b|hidrat",
    "sun": r"\bsol\b|solar|\buv\b|protector",
    "school": r"escuela|colegio|alumn|docente|educaci",
    "police": r"detenid|robo|polic|fiscal|juzgad|causa|delito|homicid|choque|siniestro|herid",
    "tragic": r"muri|muerte|fallec|victima|femicid|homicid|grave|critico",
    "waste": r"residuo|escombro|basura|reciclaj",
    "place_scope": r"provinci|riojan|territorio",
}
ICONS = [("electric", "bolt"), ("hail", "hail"), ("storm", "rain"), ("heat", "thermo"), ("dengue", "bug"), ("health", "hospital"), ("water", "drop"),
         ("sun", "sun"), ("money", "money"), ("school", "school"), ("fire", "flame"), ("waste", "truck"), ("police", "alert"), ("date", "cal")]
# Lo que se cuenta son personas: el ícono es una persona, nunca el del tema (alerta, pin).
PEOPLE = r"\b(?:personas?|jovenes|joven|menores|vecin\w+|alumn\w+|estudiantes|herid\w+|fallecid\w+|muert\w+|victimas|detenid\w+|" \
         r"trabajador\w*|chic\w+|ninos|ninas|mujeres|hombres|adultos|ocupantes|pacientes|medicos|docentes|familias)\b"
WEEKDAYS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
MONTHS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# Catálogo de componentes (familia, nombre) que puede emitir este planificador.
COMPONENT_OF = {
    "headline": (1, "Titular de impacto"), "brand_open": (2, "Último momento: barrido de marca"), "counter_flash": (4, "Flash de dato"),
    "cap_stack": (5, "Kinetic word"), "cap_mask": (6, "Texto en máscara"), "chips_anchor": (8, "Texto anclado"),
    "ribbon": (10, "Cinta diagonal"), "stamp": (11, "Sello editorial"), "cap_karaoke": (12, "Panel transparente"),
    "hero": (14, "Foto hero"), "collage": (15, "Collage animado"), "split": (16, "Split-screen"), "cam25d": (17, "Paralaje 2.5D"),
    "detail": (18, "Detalle/zoom"), "rain": (21, "Lluvia"), "clouds_lightning": (22, "Nubes/tormenta"), "hail": (24, "Granizo"),
    "heat": (25, "Calor"), "thermometer": (26, "Termómetro"), "tip": (28, "Protección/consejo"), "embers": (29, "Fuego/humo estilizado"),
    "map3d": (31, "Mapa local 3D"), "counter": (33, "Contador"), "ring": (35, "Porcentaje"), "coins3d": (37, "Moneda/objeto 3D"),
    "clock": (39, "Reloj/horario"), "calendar": (40, "Calendario"), "steps": (41, "Pasos/proceso"), "quote": (9, "Cita editorial"),
    "cta_share": (48, "CTA compartir"), "cta_save": (49, "CTA guardar/comentar"), "cta_sign": (50, "Firma dinámica"),
    "cap_type": (5, "Kinetic word"), "cap_anchored": (5, "Kinetic word"), "bars": (34, "Comparador"), "trend": (38, "Variación"),
    "keyfact": (12, "Panel transparente"), "beacon": (3, "Baliza gráfica"),
    "sticker": (68, "Sticker 3D (Fluent Emoji)"), "cartel": (69, "Cartel narrativo"), "price_tags": (70, "Etiquetas de precio"),
    "closer_note": (71, "Libreta 'Tomá nota'"), "closer_look": (71, "Libreta 'Tomá nota'"), "closer_talk": (71, "Libreta 'Tomá nota'"),
    "clockrange": (39, "Reloj/horario"), "theme": (72, "Paleta y fondo por sección"), "energy": (73, "Energía por sección"), "kit_slabs": (51, "Placas diagonales"), "kit_leak": (52, "Fuga de luz"), "kit_flash": (53, "Destello de corte"),
    "kit_speed": (54, "Líneas de velocidad"), "kit_shock": (55, "Onda de choque"), "kit_burst": (56, "Estallido de chispas"),
    "kit_scan": (57, "Haz de escaneo"), "kit_streaks": (58, "Estelas de velocidad"), "kit_punch": (59, "Golpe de cámara"),
    "kit_shake": (60, "Sacudida de impacto"), "kit_glitch": (61, "Separación RGB"), "kit_whip": (62, "Latigazo con desenfoque"),
    "kit_bokeh": (63, "Bokeh"), "kit_rings": (64, "Anillos de energía"), "kit_shapes": (65, "Formas flotantes"),
    "kit_floor": (66, "Piso en perspectiva"), "kit_halftone": (67, "Semitono"),
}
COMPONENT_OF.update(NEW_COMPONENTS)


def fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(text or "")) if unicodedata.category(c) != "Mn").lower()


def date_in(text: str):
    """Día de la semana (y fecha) dicho como fecha. Mayúscula en medio de la frase es nombre
    propio ("Polideportivo Juan Domingo Perón"), no un día: sólo cuenta en minúscula o al
    empezar la oración."""
    plain = "".join(c for c in unicodedata.normalize("NFD", str(text or "")) if unicodedata.category(c) != "Mn")
    rx = r"\b(" + "|".join(WEEKDAYS) + r")\b(?:\s+(\d{1,2}))?(?:\s+de\s+(" + "|".join(MONTHS) + r"))?"
    for m in re.finditer(rx, plain, flags=re.IGNORECASE):
        word = plain[m.start():m.end(1)]
        start = not plain[:m.start()].strip() or plain[:m.start()].rstrip()[-1] in ".!?:"
        if word.islower() or (start and m.group(2)):
            return re.match(rx, fold(m.group(0)))
    return None


def complete_word(text: str, corpus: str) -> str:
    """El guion de producción corta los rótulos a 18 caracteres aunque caiga en medio de una
    palabra ("Parque de la Ciuda", "15 de febrero: doc"). Se repara con la nota y la voz:
    1. si el rótulo aparece seguido de más letras, se completa ("Ciudad");
    2. si la última palabra es el comienzo de una palabra de la nota a la que le faltan hasta
       una letra, se completa ("cubierta" → "cubiertas");
    3. si no, la palabra rota se quita junto con el conector o los dos puntos que quedan
       colgando ("Muebles y", "1 de febrero:"). Nunca se agregan palabras."""
    text = str(text or "").strip()
    if not text or not text[-1:].isalpha():
        return text
    m = re.search(re.escape(text) + r"(\w+)", corpus, flags=re.IGNORECASE)
    if m:
        return text + m.group(1)
    head, _, last = text.rpartition(" ")
    if not head or re.search(r"\b" + re.escape(last) + r"\b", corpus, flags=re.IGNORECASE):
        return text
    longer = sorted({w.group(0) for w in re.finditer(r"\b" + re.escape(last) + r"\w+", corpus, flags=re.IGNORECASE)}, key=len)
    if not longer:
        return text  # no es un corte: es una palabra que la nota no usa
    if len(longer[0]) - len(last) <= 1:  # sólo el plural o una letra final; "eléctric" → "eléctricos" cambiaría la concordancia
        return head + " " + last + longer[0][len(last):]
    return re.sub(r"(?:\s+(?:y|e|o|de|del|la|el|los|las|en|para|con))+$|[\s:,;-]+$", "", head).strip() or text


OTHER_PROVINCES = (r"\b(?:buenos aires|catamarca|chaco|chubut|cordoba|corrientes|entre rios|formosa|jujuy|la pampa|mendoza|misiones|"
                   r"neuquen|rio negro|salta|san juan|san luis|santa cruz|santa fe|santiago del estero|tierra del fuego|tucuman)\b")


def tags_of(text: str) -> set[str]:
    t = fold(text)
    return {k for k, rx in LEX.items() if re.search(rx, t)}


def frame(ms: float) -> int:
    return int(round(ms / 1000 * FPS))


def parse_number(raw: str) -> tuple[float, int] | None:
    """'737.000' → 737000; '27,6' → 27.6; '$ 500 mil' → 500000. ``None`` si no es un número limpio."""
    t = fold(raw).replace("$", "").replace(" ", "")
    mult = 1
    if t.endswith("mil"):
        t, mult = t[:-3], 1000
    elif t.endswith("millones") or t.endswith("millon"):
        t, mult = re.sub(r"millon(es)?$", "", t), 1_000_000
    if not re.fullmatch(r"\d{1,3}(\.\d{3})*(,\d+)?|\d+(,\d+)?", t):
        return None
    decimals = len(t.split(",")[1]) if "," in t else 0
    value = float(t.replace(".", "").replace(",", ".")) * mult
    return value, (decimals if mult == 1 else 0)


# ── Foco de cada foto (bordes, sin IA; conservador) ───────────────────────
def photo_focus(path: Path) -> tuple[float, float]:
    from PIL import Image, ImageFilter

    img = Image.open(path).convert("L").resize((96, 96))
    edges = img.filter(ImageFilter.FIND_EDGES)
    px = list(edges.tobytes())  # modo L: un byte por píxel
    cut = sorted(px)[int(len(px) * 0.9)]
    sx = sy = n = 0
    for i, v in enumerate(px):
        if v >= cut and v > 0:
            sx += i % 96
            sy += i // 96
            n += 1
    if not n:
        return 0.5, 0.45
    clamp = lambda v, lo, hi: max(lo, min(hi, v))  # noqa: E731
    return round(clamp(sx / n / 96, 0.3, 0.7), 3), round(clamp(sy / n / 96, 0.3, 0.65), 3)


class Rotor:
    """Elección determinista con memoria: evita repetir el valor anterior."""

    def __init__(self, seed: int):
        self.seed = seed
        self.last: dict[str, str] = {}
        self.n = 0

    def pick(self, slot: str, options: list[str]) -> str:
        opts = [o for o in options if o != self.last.get(slot)] or options
        self.n += 1
        h = int(hashlib.sha1(f"{self.seed}|{slot}|{self.n}".encode()).hexdigest(), 16)
        choice = opts[h % len(opts)]
        self.last[slot] = choice
        return choice


def _icon(text: str) -> str:
    tg = tags_of(text)
    for tag, icon in ICONS:
        if tag in tg:
            return icon
    return "check"


def _word_at(words: list[dict], rx: str) -> int | None:
    for w in words:
        if re.search(rx, fold(w["t"])):
            return w["f"]
    return None


def build(data: dict, *, case_dir: Path, seed: int = 7) -> dict:
    kind = data["kind"]
    note = data["note"]
    beats = data["beats"]
    full_text = " ".join([note["title"], note["body"][:3000]])
    note_tags = tags_of(full_text)
    # "Provincia" no es La Rioja cuando el título o el tramo nombran otra provincia y no a La Rioja
    # ("Ruta 118, provincia de Corrientes" nunca dibuja el mapa de La Rioja).
    if re.search(OTHER_PROVINCES, fold(note["title"])) and "rioj" not in fold(note["title"]):
        note_tags.discard("place_scope")
    # "Reparan el agua tras las tormentas": la tormenta ya pasó; no se dibuja lluvia sobre una obra.
    past_weather = r"\b(?:tras|despues de|luego de|por)\s+(?:las?\s+|los?\s+)?(?:intensas\s+|fuertes\s+)?(?:tormentas?|lluvias?|temporal(?:es)?|granizadas?)\b"
    plan_tags = tags_of(re.sub(past_weather, " ", fold(" ".join(b.get("text", "") for b in data["plan"]["beats"]))))
    sensitive = "tragic" in note_tags and "police" in note_tags
    alert = next((c for k, c in ALERT_COLORS.items() if re.search(rf"alerta {k}", fold(full_text))), None)
    tone = "storm" if {"storm", "electric", "hail"} & plan_tags else "heat" if "heat" in plan_tags and "fire" not in note_tags \
        else "fire" if "fire" in note_tags else "neutral"
    rot = Rotor(seed)
    # Registro: urgente (policial, incendio, alerta, clima, luto) o informativo. Decide color, badge,
    # subtítulo "máquina de escribir" y escaneos: lo informativo no lleva estética de parte policial.
    urgent = bool({"police", "fire"} & note_tags) or sensitive or bool(alert) or tone in ("storm", "heat")
    theme = style.theme_for(str(note.get("section") or ""), tone, alert, sensitive, urgent)
    if not urgent and (tt := style.topic_theme(note["title"])):
        theme.update(tt, base=style._shade(tt["accent"], 0.42))
    CAP_DATA = ["karaoke", "type"] if urgent else ["karaoke", "stack"]
    CAP_DATA3 = ["karaoke", "type", "stack"] if urgent else ["karaoke", "stack"]
    ACC = theme["accent"]
    energy = float(theme["energy"])
    seen_emoji: set[str] = set()
    used: list[str] = ["brand_open"] if kind == "um" else []

    # Medios: fotos y video del insumo, con foco calculado.
    # Carpeta del caso relativa a remotion/public (producción: public/tmp/freel_<formato>_<ts>).
    rel = data.get("rel") or f"lab/{data['case']}"
    media = []
    for i, p in enumerate(data["media"]["photos"]):
        fx_, fy_ = photo_focus(case_dir / p["file"])
        media.append({"id": f"p{i}", "file": f"{rel}/{p['file']}", "kind": "photo", "w": p["width"], "h": p["height"], "focusX": fx_, "focusY": fy_})
    if data["media"].get("video"):
        v = data["media"]["video"]
        media.insert(0, {"id": "v0", "file": f"{rel}/{v['file']}", "kind": "video", "w": v["width"], "h": v["height"], "focusX": 0.5, "focusY": 0.45})
    photos = [m for m in media if m["kind"] == "photo"]
    cursor = {"i": 0}

    def next_photo(k: int = 1) -> list[dict]:
        out = []
        for _ in range(k):
            out.append(photos[cursor["i"] % len(photos)])
            cursor["i"] += 1
        return out

    # Palabras con cuadros y palabras clave (guion + datos + léxico del clima/dinero).
    words: list[dict] = []
    for b in beats:
        keys = {fold(k) for k in b.get("keys") or []}
        keyparts = {p for k in keys for p in k.split() if len(p) >= 4}
        for w in b["words"]:
            fw = re.sub(r"[^\w$%]", "", fold(w["t"]))
            is_key = bool(fw) and (fw in keyparts or any(ch.isdigit() for ch in fw) or bool(tags_of(fw) & {"storm", "electric", "hail", "heat", "money", "fire"}))
            words.append({"t": w["t"], "f": frame(w["s"]), "e": frame(w["e"]), "key": is_key})

    scenes: list[dict] = []
    sfx: list[dict] = []
    total = int(data["totalFrames"])

    def add_scene(beat_i: int, f0: int, f1: int, layout: str, mref: list[dict], graphics: list[dict], fx: list[dict],
                  cap: tuple[str, int, str], role: str, sc_tone: str) -> None:
        # Secciones calmas: transiciones suaves; las de alta energía usan todo el repertorio.
        pool = ["diag", "iris", "zoom", "push", "shutter"] if energy >= 0.7 else ["push", "diag", "iris"]
        transition = "cut" if not scenes else rot.pick("transition", pool)
        if scenes and transition != "cut":
            sfx.append({"file": "newscast/whoosh.mp3", "at": max(0, f0 - 4), "gainDb": -16.0})
        # El subtítulo no repite lo que ya escribe un gráfico: se apaga cuando aparece el primer
        # texto en pantalla (tarjeta, contador, rótulo, cartel…). La voz sigue; el gráfico lo resume.
        text_at = [int(g["data"].get("at", 0)) for g in graphics if g["type"] in TEXT_GRAPHICS]
        until = max(0, min(text_at)) if text_at and cap[0] != "none" else None
        # …pero la voz no desaparece: desde ese cuadro sigue en el subtítulo eco (compacto,
        # palabra a palabra) en la franja baja que el plan ya reservaba para el texto.
        eco = min(1400, max(1300, cap[1])) if until is not None else None
        scenes.append({
            "id": f"s{len(scenes)}", "beat": beat_i, "role": role, "layout": layout, "from": f0, "dur": max(12, f1 - f0),
            "media": mref, "fx": fx, "graphics": graphics, "captions": {"style": cap[0], "y": cap[1], "align": cap[2], **({"until": until, "eco": eco} if until is not None else {})},
            "transition": transition, "tone": sc_tone,
        })

    def cut_points(bwords: list[dict], f0: int, f1: int, every: int = 40) -> list[int]:
        """Cortes internos en el comienzo de una palabra que sigue a una pausa o
        a un fin de frase, cada ~1,3 s (nunca en la mitad de una palabra)."""
        cuts, last = [], f0
        for prev, w in zip(bwords, bwords[1:]):
            pause = w["f"] - prev["e"] >= 3 or prev["t"].rstrip().endswith((",", ".", ";", ":"))
            if w["f"] - last >= every and f1 - w["f"] >= 26 and (pause or w["f"] - last >= every * 1.6):
                cuts.append(w["f"] - f0)
                last = w["f"]
        if not cuts and f1 - f0 > 110 and len(bwords) > 3:  # sin pausas: corte en la palabra más cercana a la mitad
            mid = min(bwords[1:], key=lambda w: abs(w["f"] - (f0 + f1) / 2))
            cuts.append(mid["f"] - f0)
        return cuts

    def shots_for(first: list[dict], cuts: list[int]) -> list[dict]:
        out = [dict(first[0], **{"from": 0})]
        for k, c in enumerate(cuts):
            if len(photos) > 1:
                p = next_photo()[0]
                move = rot.pick("move", ["detail", "swing", "drift", "tilt"])
            else:  # una sola foto: vistas legítimas distintas (detalle, recorrido), nunca "otra foto"
                p = photos[0]
                move = "detail" if k % 2 == 0 else rot.pick("move", ["drift", "tilt"])
            out.append({"id": p["id"], "framing": "detail" if move == "detail" else "wide", "move": move, "from": c})
        return out

    last_money: dict | None = None
    corpus = str(note.get("body") or "") + " " + " ".join(w["t"] for w in words)
    shown_new: set[str] = set()
    shown_vals: set[float] = set()
    carry: dict = {}
    for bi, b in enumerate(beats):
        f0, f1 = int(b["from"]), int(b["to"])
        if bi == len(beats) - 1:
            f1 = total
        btxt = " ".join(w["t"] for w in b["words"])
        bt = tags_of(btxt + " " + " ".join(i["text"] for i in b.get("items") or []))
        if re.search(OTHER_PROVINCES, fold(btxt)) and "rioj" not in fold(btxt):
            bt.discard("place_scope")
        bwords = [w for w in words if f0 <= w["f"] < f1]
        local = lambda absf: max(0, absf - f0)  # noqa: E731
        layout = b["layout"]
        items = [dict(i, text=complete_word(i["text"], corpus)) for i in b.get("items") or []]

        if bi == 0:  # ── gancho
            carry = dict(detect.detect_all(btxt))
            m = data["media"].get("video") and [{"id": "v0", "framing": "wide", "move": "push"}] or \
                [{"id": p["id"], "framing": "wide", "move": "crash"} for p in next_photo()]
            fx = []
            if tone == "storm":
                fx += [{"type": "clouds", "from": 0, "to": f1 - f0, "intensity": 0.9}, {"type": "rain", "from": 0, "to": f1 - f0, "intensity": 0.9}]
                used += ["rain", "clouds_lightning"]
            elif tone == "heat":
                fx.append({"type": "heat", "from": 0, "to": f1 - f0, "intensity": 0.8})
                used.append("heat")
            if kind == "um" and tone in ("fire", "neutral") and ({"fire", "police"} & note_tags):
                # Último momento policial/incendio: baliza ilustrativa suave (rojo/naranja; azul sólo con intervención policial).
                fx.append({"type": "beacon", "from": 0, "to": f1 - f0, "intensity": 0.8, "at": 1 if "police" in note_tags and "fire" not in note_tags else 0})
                used.append("beacon")
            fx.append({"type": "sweep", "from": 0, "to": 30, "intensity": 0.8, "at": 4})
            val = parse_number(str(b.get("value") or "")) if b.get("value") else None
            head_txt, closer = style.split_hook(btxt)
            graphics = [{"type": "headline", "from": 0, "to": f1 - f0, "data": {
                "text": head_txt, "keys": [w["t"].strip("¡!.,") for w in bwords if w["key"]] or [bwords[-1]["t"].strip("¡!.,")] if bwords else [],
                "y": 1010 if photos and photos[0]["focusY"] < 0.5 else 560, "color": alert or ACC}}]
            if kind == "du" and val:
                graphics = [{"type": "counter", "from": 0, "to": f1 - f0, "data": {"value": val[0], "decimals": val[1], "at": 2, "y": 620,
                                                                                     "label": b.get("label") or "", "prefix": "$" if "money" in bt else "",
                                                                                     "suffix": "%" if "percent" in bt else ""}}]
                used.append("counter_flash")
            else:
                used.append("headline")
            if closer:  # "Tomá nota" no es texto: es una libreta con la mano anotando
                at_c = next((w["f"] for w in bwords if fold(w["t"]).strip("¡!.,¿?").startswith(fold(closer["label"].split()[0])[:4])), f0 + (f1 - f0) // 2)
                head_y = graphics[0]["data"].get("y", 560) if graphics and graphics[0]["type"] == "headline" else 560
                graphics.append({"type": "closer", "from": 0, "to": f1 - f0, "data": dict(closer, at=local(at_c), y=1180 if head_y < 900 else 470,
                                 files=[f"lab/_emoji/{c}.webp" for c in closer["emoji"]])})
                used.append("closer_" + closer["kind"])
            if not sensitive:
                for st in style.stickers_in(bwords, 1, seen_emoji):
                    graphics.append({"type": "sticker", "from": 0, "to": f1 - f0, "data": {"file": f"lab/_emoji/{st['code']}.webp", "name": st["name"],
                                                                                           "at": local(st["at"]), "slot": "top-right"}})
                    used.append("sticker")
            if not data["media"].get("video"):
                m = shots_for(m, cut_points(bwords, f0, f1, every=34))  # el gancho también corta: nunca 3 s quietos
            used += ["hero", "cam25d"]
            add_scene(bi, f0, f1, "hero", m, graphics, fx, ("none", 1200, "left"), "hook", tone if tone != "fire" else "neutral")
            continue

        if layout == "outro":  # ── cierre
            # Compartir sólo información útil (clima, salud, servicios); guardar datos; seguir en policiales/incendios.
            mode = "follow" if sensitive or {"police", "fire"} & note_tags else "share" if {"storm", "heat", "health", "waste"} & note_tags \
                else "save" if "money" in note_tags else "comment"
            line = {"share": "Compartilo con quien lo necesite", "save": "Guardá este dato", "comment": "¿Cómo te afecta? Contanos",
                    "follow": "Seguí las noticias de La Rioja"}[mode]
            used += ["cta_sign", "cta_share" if mode == "share" else "cta_save" if mode in ("save", "comment") else "cta_sign"]
            sfx.append({"file": "newscast/sting.mp3", "at": f0 + 2, "gainDb": -14.0})
            add_scene(bi, f0, f1, "cta", [{"id": photos[0]["id"], "framing": "wide", "move": "pull"}] if photos else [],
                      [{"type": "cta", "from": 0, "to": f1 - f0, "data": {"mode": mode, "line": line}}], [{"type": "dust", "from": 0, "to": f1 - f0, "intensity": 0.8}],
                      ("karaoke", 1410, "center"), "close", "soft")
            continue

        # ── tramos del cuerpo: semántica → familia de recursos
        graphics: list[dict] = []
        fx: list[dict] = []
        sc_tone = tone if tone != "fire" else "neutral"
        cap_style, cap_y, align = "stack", 980, "center"
        mref: list[dict] = []
        place = data.get("place")
        if re.search(r"\d[.,]$", str(b.get("value") or "").strip()):
            # Valor cortado en el guion ("2.700 a 4."): se completa con lo que dice la voz, nunca se inventa.
            v = str(b["value"]).strip().rstrip(".,")
            m = re.search(re.escape(v) + r"[\d.,]*\d", btxt)
            b = dict(b, value=m.group(0) if m else v)
        for k in ("label", "detail"):  # rótulo cortado en el guion ("sesión oficialist"): palabra completa del corpus de la nota
            if b.get(k):
                b = dict(b, **{k: complete_word(str(b[k]), corpus)})
        value = parse_number(str(b.get("value") or "")) if b.get("value") else None
        dropped = False
        if value and re.match(r"de (?:" + "|".join(MONTHS) + r")\b", fold(str(b.get("label") or ""))):
            value = None  # "21 | de octubre": es una fecha, no una cantidad que se cuenta
        if value and value[0] in shown_vals:
            dropped = True
            value = None  # ese número ya lo mostró un componente de dato: no se repite en un contador ni en un cartel
            b = dict(b, value="")
        date_m = date_in(btxt)
        time_m = re.search(r"\b(\d{1,2})(?:[:.](\d{2}))?\s*(?:h|hs|horas)\b", fold(btxt))

        card = b.get("card") or ""
        alltxt = fold(btxt + " " + " ".join(i["text"] for i in items) + " " + str(b.get("label") or "") + " " + str(b.get("head") or ""))
        hours_m = re.search(r"\bde (\d{1,2})(?:[:.]\d{2})? a (\d{1,2})(?:[:.]\d{2})?\b", alltxt) if re.search(r"horario|\bhs?\b|horas", alltxt) else None
        trend = "down" if re.search(r"\bbaj[ao]\b|descens|reduc|abarat", alltxt) else "up" if re.search(r"\bsub(a|io|ieron)\b|aument|encarec", alltxt) else None

        # Texto del tramo tal como lo dice la voz (con mayúsculas y acentos) para los detectores.
        raw_all = " ".join([btxt, *[i["text"] for i in items], str(b.get("label") or ""), str(b.get("detail") or "")])
        found = dict(detect.detect_all(raw_all)) if layout != "outro" else {}
        found = {k: v for k, v in found.items() if k not in shown_new}  # un componente de dato, una vez por video
        if not found and carry and layout in ("mapchips", "number", "check") and not data.get("place"):
            found = carry  # el dato sólo estaba en el gancho: lo muestra el primer tramo que no tiene uno propio
        carry = {}
        if layout == "mapchips" and found and (data.get("place") or "place_scope" in bt):
            found = {}  # una localidad o la provincia que mostrar: primero el mapa
        if layout in ("stamps", "who"):  # relato: sólo un dato nuevo que el video todavía no mostró y que no es un año suelto
            found = {k: v for k, v in found.items() if k not in ("timeline", "quote")}
        first_data = next((k for k, _ in detect.DETECTORS if k in found and k in detect.DATA_FIRST), None)
        first_other = next((k for k, _ in detect.DETECTORS if k in found and k not in detect.DATA_FIRST and k != "checklist"), None)
        requirements = re.search(r"requisit|documentaci|hay que llevar|deben (?:llevar|presentar)|tienen que (?:llevar|presentar)", alltxt)

        def photo_ref(move: str = "push") -> list[dict]:
            # Escenas de datos: el fondo rota entre foto desenfocada, duotono nítido y retícula de tinta.
            bg = rot.pick("bg", ["blur", "duo", "ink"]) if len(scenes) > 1 else rot.pick("bg", ["blur", "duo"])
            return [{"id": p["id"], "framing": bg, "move": move} for p in next_photo()]

        pick = first_data or first_other
        if layout in ("mapchips", "stamps", "who") and pick:
            # El tramo de lugar o de relato trae un dato con forma propia y no hay localidad que mostrar:
            # el dato gana a los rótulos (días de paro, ruta, duración, puesto, proporción…).
            lay = "glass"
            mref = photo_ref()
            graphics.append(new_graphic(pick, found[pick], bwords, f0, f1))
            shown_new.add(pick)
            shown_vals.update(float(v) for v in found[pick].values() if isinstance(v, (int, float)) and not isinstance(v, bool))
            used.append(pick)
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif layout == "mapchips" and (place or "place_scope" in bt or "place_scope" in note_tags):
            lay = "map"
            weather = "rain" if tone == "storm" else None
            graphics.append({"type": "map3d", "from": 0, "to": f1 - f0, "data": {"pin": place, "alert": alert, "weather": weather}})
            chips = [{"text": i["text"], "at": local(i["at"]), "icon": "pin" if i.get("icon") == "pin" else _icon(i["text"])} for i in items]
            graphics.append({"type": "chips", "from": 0, "to": f1 - f0, "data": {"items": chips, "top": 380 if place else 940, "anchor": "pin" if place else "none",
                                                                                 "side": "left"}})
            if place:
                sfx.append({"file": "newscast/ping.mp3", "at": f0 + 18, "gainDb": -12.0})
            used += ["map3d", "chips_anchor"]
            cap_style = rot.pick("cap", CAP_DATA)
            cap_y = 1300 if place else 1380  # sin pin, los rótulos van bajo la provincia: el subtítulo baja
        elif layout == "mapchips":
            # Lugar sin nomenclador (calle, barrio): nunca mapa; rótulos sobre la foto con cortes.
            lay = "hero"
            mref = shots_for(photo_ref(rot.pick("move", ["swing", "drift"])), cut_points(bwords, f0, f1))
            chips = [{"text": i["text"], "at": local(i["at"]), "icon": "pin" if i.get("icon") == "pin" else _icon(i["text"])} for i in items]
            graphics.append({"type": "chips", "from": 0, "to": f1 - f0, "data": {"items": chips, "top": 400, "anchor": "none", "side": "left"}})
            used += ["hero", "cam25d", "chips_anchor"]
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif layout == "stamps" and tone == "storm":
            lay = "storm"
            mref = photo_ref(rot.pick("move", ["swing", "tilt", "drift"]))
            fx += [{"type": "clouds", "from": 0, "to": f1 - f0, "intensity": 1.0}, {"type": "rain", "from": 0, "to": f1 - f0, "intensity": 1.0}]
            at_e = _word_at(bwords, LEX["electric"])
            if at_e is not None:
                fx.append({"type": "lightning", "from": 0, "to": f1 - f0, "intensity": 1.0, "at": local(at_e)})
                sfx.append({"file": "newscast/impact.mp3", "at": at_e, "gainDb": -15.0})
            at_h = _word_at(bwords, LEX["hail"])
            if at_h is not None:
                fx.append({"type": "hail", "from": local(at_h) - 4, "to": f1 - f0, "intensity": 1.0})
                used.append("hail")
            for k, it in enumerate(items):
                graphics.append({"type": "stamp", "from": 0, "to": f1 - f0, "data": {"text": it["text"], "at": local(it["at"]),
                                                                                     "y": 470 + k * 240, "angle": -8 + 12 * (k % 2),
                                                                                     "color": alert if (alert and k == 0) else "#FFFFFF"}})
                sfx.append({"file": "newscast/tick.mp3", "at": it["at"], "gainDb": -12.0})
            used += ["rain", "clouds_lightning", "stamp", "cam25d"]
            mref = shots_for(mref, cut_points(bwords, f0, f1))
            cap_style, cap_y = "karaoke", 1340
        elif layout in ("stamps", "who"):
            many = len(photos) >= 2
            lay = rot.pick("media_layout", ["collage", "split"] if many else ["detail", "hero"])
            mref = [{"id": p["id"], "framing": "wide", "move": rot.pick("move", ["push", "swing", "drift"])} for p in next_photo(3 if lay == "collage" else 2 if lay == "split" else 1)]
            if lay == "detail":
                mref[0]["move"] = "detail"
            for k, it in enumerate(items):
                graphics.append({"type": "ribbon", "from": 0, "to": f1 - f0, "data": {"text": it["text"], "at": local(it["at"]), "y": 470 + k * 210,
                                                                                      "angle": -7 if k % 2 == 0 else 5}})
            used += [lay, "ribbon"] if items else [lay]
            cap_style, cap_y = rot.pick("cap", ["anchored", "stack", "mask"]), 1120
            align = "left"
        elif first_data:
            # Dato con forma propia (proporción, variación, avance, marcador, viento, lluvia, días): su componente, no un contador.
            lay = "glass"
            mref = photo_ref()
            graphics.append(new_graphic(first_data, found[first_data], bwords, f0, f1))
            shown_new.add(first_data)
            shown_vals.update(float(v) for v in found[first_data].values() if isinstance(v, (int, float)) and not isinstance(v, bool))
            sfx.append({"file": "newscast/tick.mp3", "at": f0 + graphics[-1]["data"]["at"], "gainDb": -12.0})
            used.append(first_data)
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif value and (layout == "number" or card in ("monto", "cifra")):
            lay = "datahero"
            mref = photo_ref()
            label = b.get("label") or b.get("detail") or ""
            unit_txt = fold(f"{b.get('unit', '')} {label} {btxt}")
            money = bool(re.search(r"\$|peso|canasta|precio|costo|cuota|salario", unit_txt + " " + fold(str(b.get("value")))))
            if re.search(r"grado|temperatura|°", unit_txt):
                graphics.append({"type": "thermometer", "from": 0, "to": f1 - f0, "data": {"value": value[0], "label": label, "at": 4}})
                if value[0] >= 30:
                    fx.append({"type": "heat", "from": 0, "to": f1 - f0, "intensity": 1.0})
                    sc_tone = "heat"
                    used.append("heat")
                used.append("thermometer")
            elif re.search(r"%|por ciento", unit_txt + fold(str(b.get("value")))) and value[0] <= 100:
                graphics.append({"type": "ring", "from": 0, "to": f1 - f0, "data": {"value": value[0], "label": label, "at": 4}})
                used.append("ring")
            elif money and last_money and not style.TEMPORAL.search(fold(btxt)):
                # Dos montos de cosas distintas (p. ej. pobreza e indigencia): etiquetas de precio, no una barra comparativa.
                graphics.append({"type": "tags", "from": 0, "to": f1 - f0, "data": {"rows": [last_money, {"label": label, "value": value[0], "text": str(b["value"])}],
                                                                                    "at": 4, "file": "lab/_emoji/1f3f7-fe0f.webp"}})
                used.append("price_tags")
            elif money and last_money:
                # Dos montos del mismo guion: comparación proporcional (valores tal cual los dijo la voz).
                graphics.append({"type": "bars", "from": 0, "to": f1 - f0, "data": {"rows": [last_money, {"label": label, "value": value[0], "text": str(b["value"])}],
                                                                                    "at": 4, "note": ""}})
                used.append("bars")
            elif not money and value[0] == int(value[0]) and 1 <= value[0] <= 12:
                graphics.append({"type": "tally", "from": 0, "to": f1 - f0, "data": {"value": int(value[0]), "label": label, "at": 6,
                                                                                     "icon": "person" if re.search(PEOPLE, fold(label)) else _icon(btxt) if _icon(btxt) != "check" else "pin"}})
                used.append("counter")
            else:
                graphics.append({"type": "counter", "from": 0, "to": f1 - f0, "data": {"value": value[0], "decimals": value[1], "label": label, "at": 4,
                                                                                       "prefix": "$" if money else "", "suffix": "", "y": 520 if money else 640}})
                if money:
                    graphics.append({"type": "coins3d", "from": 0, "to": f1 - f0, "data": {}})
                    used.append("coins3d")
                used.append("counter")
            if money:
                last_money = {"label": label, "value": value[0], "text": str(b["value"])}
            sfx.append({"file": "newscast/tick.mp3", "at": f0 + 4, "gainDb": -12.0})
            extra = str(b.get("detail") or b.get("pill") or "").strip()
            if extra and fold(extra) != fold(label) and not any(g["type"] in ("bars", "tags") for g in graphics):
                graphics.append({"type": "ribbon", "from": 0, "to": f1 - f0, "data": {"text": extra.upper(), "at": max(local(int(b.get("detailAt") or f0)), 30),
                                                                                      "y": 330 if any(g["type"] == "thermometer" for g in graphics) else 1130,
                                                                                      "angle": -4, "color": alert or ACC}})
                used.append("ribbon")
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif hours_m and int(hours_m.group(1)) < int(hours_m.group(2)) <= 24:
            lay = "glass"
            mref = photo_ref()
            graphics.append({"type": "clockrange", "from": 0, "to": f1 - f0, "data": {"from": int(hours_m.group(1)), "to": int(hours_m.group(2)), "at": 4,
                                                                                 "label": str(b.get("detail") or b.get("label") or "").upper()}})
            used.append("clock")
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif time_m:
            lay = "glass"
            mref = photo_ref()
            graphics.append({"type": "clock", "from": 0, "to": f1 - f0, "data": {"hh": int(time_m.group(1)), "mm": int(time_m.group(2) or 0), "at": 4}})
            used.append("clock")
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif (card == "fecha" or date_m) and layout != "check" and date_m and (date_m.group(1) or date_m.group(2)):
            lay = "glass"
            mref = photo_ref()
            wd = date_m.group(1) if date_m else ""
            graphics.append({"type": "calendar", "from": 0, "to": f1 - f0, "data": {
                "weekday": wd.upper() if wd else "", "day": date_m.group(2) if date_m and date_m.group(2) else None,
                "month": (date_m.group(3) or "").upper() if date_m else "", "at": 4}})
            used.append("calendar")
            cap_style, cap_y = rot.pick("cap", CAP_DATA), 1300
        elif (card == "lista" or len(items) >= 2) and requirements:
            # Requisitos: no tienen orden; se tildan en una tablilla (los pasos son para procesos).
            lay = "glass"
            mref = photo_ref()
            graphics.append(new_graphic("checklist", {"items": [i["text"] for i in items], "title": "REQUISITOS" if "requisit" in alltxt else "QUÉ LLEVAR"}, bwords, f0, f1))
            for g_it, i in zip(graphics[-1]["data"]["items"], items):
                g_it["at"] = local(i["at"])
            used.append("checklist")
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif card == "lista" or len(items) >= 3:
            lay = "steps"
            mref = photo_ref()
            graphics.append({"type": "steps", "from": 0, "to": f1 - f0, "data": {
                "items": [{"text": i["text"], "at": local(i["at"]), "icon": _icon(i["text"])} for i in items], "top": 470}})
            for i in items:
                sfx.append({"file": "newscast/tick.mp3", "at": i["at"], "gainDb": -14.0})
            used.append("steps")
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif trend and not value:
            lay = "glass"
            mref = photo_ref()
            graphics.append({"type": "trend", "from": 0, "to": f1 - f0, "data": {"dir": trend, "text": (items[0]["text"] if items else b.get("label") or "").upper(),
                                                                                 "label": str(b.get("label") or "").upper(), "at": 4}})
            used.append("trend")
            cap_style, cap_y = "karaoke", 1350
        elif first_other:
            # Teléfono, sitio web, ruta, puesto, años, duración, precios, nivel de alerta o cita: componente propio.
            lay = "glass"
            mref = photo_ref()
            graphics.append(new_graphic(first_other, found[first_other], bwords, f0, f1))
            shown_new.add(first_other)
            shown_vals.update(float(v) for v in found[first_other].values() if isinstance(v, (int, float)) and not isinstance(v, bool))
            used.append(first_other)
            cap_style = rot.pick("cap_data", CAP_DATA3)
            cap_y = {"karaoke": 1330, "type": 1300, "stack": 1270}[cap_style]
        elif card in ("texto", "fecha"):  # fecha sin día concreto: ficha, nunca un calendario vacío
            lay = "glass"
            mref = photo_ref()
            graphics.append({"type": "keyfact", "from": 0, "to": f1 - f0, "data": {
                "kicker": str(b.get("label") or b.get("head") or "").upper(), "text": (items[0]["text"] if items else str(b.get("value") or "")).upper(),
                "detail": str(b.get("detail") or ""), "icon": "pin" if re.search(r"ubicac|zona|paraje|barrio|lugar", alltxt) else _icon(btxt) if _icon(btxt) != "check" else "info",
                "at": 3}})
            used.append("keyfact")
            cap_style, cap_y = rot.pick("cap", CAP_DATA), 1330
        elif layout == "check":
            lay = "glass"
            mref = photo_ref()
            graphics.append({"type": "tip", "from": 0, "to": f1 - f0, "data": {"icon": _icon(btxt) if _icon(btxt) != "check" else "info", "title": "", "at": 2}})
            used.append("tip")
            cap_style, cap_y = rot.pick("cap", ["mask", "stack-xl"]), 1020
        else:
            lay = rot.pick("media_layout", ["hero", "detail"])
            mref = [{"id": p["id"], "framing": "wide", "move": "detail" if lay == "detail" else rot.pick("move", ["swing", "drift", "tilt"])} for p in next_photo()]
            used += [lay, "cam25d"]
            mref = shots_for(mref, cut_points(bwords, f0, f1))
            cap_style, cap_y = rot.pick("cap", ["anchored", "stack", "mask"]), 1060
            align = "right" if mref and next((p for p in photos if p["id"] == mref[0]["id"]), {}).get("focusX", 0.5) < 0.5 else "left"

        # Stickers 3D al decir la palabra (nunca en notas sensibles) y cartel narrativo.
        busy = any(g["type"] in ("coins3d", "map3d", "tags", "bars") for g in graphics)
        if not sensitive and not busy:
            photo_lay = lay in ("hero", "detail", "storm", "collage", "split")
            # Con sellos o cintas arriba, el sticker baja al costado inferior (nunca encima del texto).
            top_busy = any(g["type"] in ("stamp", "ribbon", "chips") for g in graphics)
            slot_pool = (["low-right", "low-left"] if top_busy else ["top-right", "top-left"]) if photo_lay else (["low-right"] if top_busy else ["side-right"])
            if lay == "collage":  # el collage ocupa el centro y abajo: un solo sticker, arriba a la derecha
                slot_pool = ["top-right"]
            for k, st in enumerate(style.stickers_in(bwords, 2 if (energy >= 0.5 and photo_lay and lay != "collage") else 1, seen_emoji)):
                graphics.append({"type": "sticker", "from": 0, "to": f1 - f0, "data": {"file": f"lab/_emoji/{st['code']}.webp", "name": st["name"],
                                                                                       "at": local(st["at"]), "slot": slot_pool[k % len(slot_pool)], "k": k}})
                used.append("sticker")
        neg = style.negation_cartel(btxt)
        if neg:
            graphics = [g for g in graphics if g["type"] != "tip"]  # el cartel dice lo mismo con sentido narrativo
            graphics.append({"type": "cartel", "from": 0, "to": f1 - f0, "data": dict(neg, at=local(bwords[0]["f"]) + 6 if bwords else 6, y=700)})
            cap_style, cap_y = "karaoke", 1380
            used.append("cartel")
        elif not dropped and lay in ("hero", "detail", "storm") and (b.get("value") or items) and not any(g["type"] in ("stamp", "chips", "ribbon") for g in graphics):
            c = style.cartel_for(b, btxt) or {"kicker": "", "value": items[0]["text"].upper()}
            graphics.append({"type": "cartel", "from": 0, "to": f1 - f0, "data": dict(c, at=local(items[0]["at"]) if items else 10, y=1010)})
            cap_style, cap_y = "karaoke", 1380  # el cartel ocupa la franja media: el subtítulo va abajo, nunca encima
            used.append("cartel")
        # Compatibilidad de capas: sobre objetos 3D o con una cinta de detalle, el subtítulo va en panel compacto abajo.
        if any(g["type"] in ("coins3d", "ribbon") for g in graphics) and lay in ("datahero", "glass"):
            cap_style, cap_y = "karaoke", 1370
            for g in graphics:
                if g["type"] == "ribbon" and g["data"].get("y") == 1130:
                    g["data"]["y"] = 1150
        if tone == "fire" and lay in ("glass", "datahero", "steps"):
            fx.append({"type": "embers", "from": 0, "to": f1 - f0, "intensity": 0.7})  # ilustrativo, nunca sobre la foto del hecho
            used.append("embers")
        if not fx and lay in ("glass", "datahero", "steps"):
            fx.append({"type": "dust", "from": 0, "to": f1 - f0, "intensity": 1.0})
        if not mref and photos and lay != "map":
            mref = [{"id": photos[0]["id"], "framing": "wide", "move": "push"}]
        used.append({"stack": "cap_stack", "stack-xl": "cap_stack", "mask": "cap_mask", "karaoke": "cap_karaoke", "type": "cap_type", "anchored": "cap_anchored"}[cap_style])
        add_scene(bi, f0, f1, lay, mref, graphics, fx, (cap_style, cap_y, align), "body", sc_tone)

    music = None
    bed = Path(__file__).resolve().parents[2] / "remotion" / "public" / "newscast" / "bed.mp3"
    if bed.is_file():
        from utils import newscast_v3 as v3

        gain = v3.music_gain_db([str(case_dir / data["voice"]["file"])], str(bed), under_db=16.0)
        if gain is not None:
            music = {"file": "newscast/bed.mp3", "gainDb": gain}

    kinetic = kinetic_events(scenes, words, sensitive, rot, fps=FPS, energy=energy, urgent=urgent)
    used += sorted({"kit_" + e["type"] for e in kinetic})
    # Ornamentos y cortes que dibuja la escena PixiJS según su layout.
    for sc in scenes:
        if sc["layout"] in ("glass", "datahero", "map", "cta", "steps"):
            used.append("kit_bokeh")
            bg = (sc["media"][0]["framing"] if sc["media"] else "ink")
            used += ["kit_floor"] if bg == "ink" else ["kit_halftone"] if bg == "duo" else []
        if sc["layout"] in ("datahero", "glass"):
            used.append("kit_rings")
        if sc["layout"] in ("steps", "glass"):
            used.append("kit_shapes")
        if sc["layout"] in ("hero", "detail", "storm"):
            used.append("kit_glitch")
        if sc["beat"] > 0 and sc["layout"] not in ("map", "cta"):
            used.append("kit_whip")
    style.attach_icons(scenes)
    used.append("theme")
    if energy < 0.8:
        used.append("energy")
    components = sorted({COMPONENT_OF[u] for u in used if u in COMPONENT_OF}, key=lambda x: x[0])
    plan = {
        "version": VERSION, "fps": FPS, "totalFrames": total, "seed": seed, "kind": kind, "badge": BADGE[kind] if urgent or kind == "du" else SECTION_BADGE.get(fold(str(note.get("section") or "")), "NOTICIA"), "accent": ACC, "theme": theme,
        "title": note["title"], "credit": f"FOTOS: {note['source_name'].upper()}" if note.get("source_name") else "",
        "place": data.get("place"), "voice": f"{rel}/{data['voice']['file']}", "music": music, "sfx": sorted(sfx, key=lambda x: x["at"]),
        "media": media, "words": words, "scenes": scenes, "kinetic": kinetic,
    }
    digest = hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    plan["meta"] = {"plan_hash": digest, "tone": tone, "alert": alert, "sensitive": sensitive,
                    "components": [{"n": n, "name": name} for n, name in components],
                    "layouts": sorted({s["layout"] for s in scenes}), "caption_styles": sorted({s["captions"]["style"] for s in scenes}),
                    "transitions": [s["transition"] for s in scenes], "scene_count": len(scenes)}
    return plan


# ── Kit de movimiento (capa PixiJS global) ───────────────────────────────
# Dónde "cae" cada dato en pantalla (centro aproximado del gráfico, en px).
REVEAL_AT = {"tags": (540, 760, 30), "clockrange": (540, 700, 40), "counter": (540, None, 30), "tally": (540, 560, 18), "bars": (540, 660, 26), "ring": (540, 660, 30),
             "thermometer": (420, 760, 34), "keyfact": (540, 700, 10), "trend": (540, 560, 16),
             "calendar": (540, 640, 14), "clock": (540, 640, 16), "tip": (540, 600, 10),
             "fraction": (540, 560, 30), "delta": (540, 480, 30), "progress": (540, 790, 34), "score": (540, 650, 26), "rank": (540, 900, 28),
             "phone": (540, 600, 8), "weekdays": (540, 735, 26), "minmax": (540, 840, 30), "gauge": (540, 900, 30), "raingauge": (220, 900, 36),
             "distance": (540, 500, 40), "route": (540, 690, 14), "timeline": (540, 780, 24), "duration": (540, 700, 36), "receipt": (540, 700, 30),
             "alertlevel": (540, 860, 22), "web": (540, 750, 40)}


def kinetic_events(scenes: list[dict], words: list[dict], sensitive: bool, rot, fps: int = 30, energy: float = 1.0, urgent: bool = True) -> list[dict]:
    """Eventos de energía visual derivados del plan: cortes, palabras clave,
    revelación de datos e impactos. En notas sensibles baja la energía
    (sin destellos, estallidos ni sacudidas)."""
    ev: list[dict] = []
    if not scenes:
        return ev
    if energy >= 0.7:
        ev.append({"type": "speed", "at": 3, "dur": 22})
    ev.append({"type": "leak", "at": 12, "intensity": 0.5 + 0.4 * energy})
    for sc in scenes[1:]:
        # La energía de la sección decide el repertorio de cortes: calma = luz y estelas; alta = placas y destellos.
        pool = ["slabs", "leak", "streaks", "slabs", "flash"] if energy >= 0.8 else ["leak", "slabs", "streaks"] if energy >= 0.5 else ["leak", "streaks"]
        kind = "streaks" if sensitive else rot.pick("kin_cut", pool)
        ev.append({"type": kind, "at": sc["from"], "intensity": 0.5 + 0.4 * energy})
    for sc in scenes:
        for g in sc["graphics"]:
            if g["type"] not in REVEAL_AT:
                continue
            x, y, lag = REVEAL_AT[g["type"]]
            y = y if y is not None else int(g["data"].get("y", 600)) + 90
            at = sc["from"] + int(g["data"].get("at", 0)) + lag
            if at >= sc["from"] + sc["dur"] - 4:
                continue
            ev.append({"type": "shock", "at": at, "x": x, "y": y})
            if not sensitive and energy >= 0.5:
                ev.append({"type": "burst", "at": at, "x": x, "y": y})
            if not sensitive and energy >= 0.8:
                ev.append({"type": "shake", "at": at, "intensity": 0.6})
        if sc["layout"] in ("steps", "map") and urgent:
            ev.append({"type": "scan", "at": sc["from"] + 14, "dur": 30})
        for fx in sc["fx"]:
            if fx["type"] == "lightning" and fx.get("at") is not None:
                ev.append({"type": "shake", "at": sc["from"] + int(fx["at"]), "intensity": 1.0})
    last = -99
    per_scene: dict[int, int] = {}
    for w in words:
        if not w.get("key") or w["f"] - last < 18:
            continue
        sc = next((s for s in scenes if s["from"] <= w["f"] < s["from"] + s["dur"]), None)
        if sc is None or sc["layout"] == "cta" or per_scene.get(sc["beat"], 0) >= max(1, round(3 * energy)) or energy < 0.3:
            continue
        per_scene[sc["beat"]] = per_scene.get(sc["beat"], 0) + 1
        ev.append({"type": "punch", "at": w["f"], "intensity": 0.5 + 0.5 * energy})
        last = w["f"]
    return sorted(ev, key=lambda e: (e["at"], e["type"]))
