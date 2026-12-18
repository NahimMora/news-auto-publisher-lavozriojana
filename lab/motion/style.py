"""Identidad por sección, stickers 3D y carteles narrativos (motion-lab/3).

Reglas generales (nunca por noticia):

- Cada sección tiene su paleta, su fondo y su energía. Un dato de servicios no
  se ve como un policial: menos golpes de cámara, transiciones suaves, otro color.
- Los stickers (Fluent Emoji 3D de Microsoft, licencia MIT) aparecen cuando la
  voz dice la palabra que los justifica. En notas sensibles (muertes, abusos)
  no hay stickers ni efectos de energía.
- Los carteles resumen el tramo con lo que dice el guion validado ("3 CENTROS",
  "$737.000"): rótulo + valor, nunca un dato que no esté en el guion.
"""
from __future__ import annotations

import re
import unicodedata


def fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


# Sección → identidad. energy: 0 calma … 1 máxima. pattern: fondo PixiJS de las escenas de datos.
THEMES: dict[str, dict] = {
    "policiales": {"accent": "#D7192A", "second": "#FFFFFF", "base": "#0B0D12", "pattern": "hazard", "energy": 0.9, "glitch": True},
    "sociedad": {"accent": "#00A6A6", "second": "#FFC83D", "base": "#062A2E", "pattern": "blueprint", "energy": 0.45, "glitch": False},
    "economia": {"accent": "#1FA35B", "second": "#F2C14E", "base": "#07261A", "pattern": "receipt", "energy": 0.55, "glitch": False},
    "salud": {"accent": "#19A7CE", "second": "#FFFFFF", "base": "#05253A", "pattern": "plus", "energy": 0.4, "glitch": False},
    "educacion": {"accent": "#2D6CDF", "second": "#FFD23F", "base": "#0A1C45", "pattern": "notebook", "energy": 0.5, "glitch": False},
    "interior": {"accent": "#E07A1F", "second": "#FFFFFF", "base": "#2A1606", "pattern": "topo", "energy": 0.5, "glitch": False},
    "politica": {"accent": "#3F6FD8", "second": "#9CC3FF", "base": "#0A1430", "pattern": "blueprint", "energy": 0.45, "glitch": False},
    "cultura": {"accent": "#8B3FD9", "second": "#FF5DA2", "base": "#1B0A30", "pattern": "dots", "energy": 0.7, "glitch": False},
    "espectaculos": {"accent": "#E0338A", "second": "#FFD23F", "base": "#2A0820", "pattern": "dots", "energy": 0.75, "glitch": False},
}
CLIMA = {"accent": "#FFC400", "second": "#8FB4FF", "base": "#0B1626", "pattern": "sky", "energy": 0.7, "glitch": False}


def _shade(hex_: str, k: float) -> str:
    c = hex_.lstrip("#")
    return "#" + "".join(f"{round(int(c[i:i + 2], 16) * k):02X}" for i in (0, 2, 4))


def theme_for(section: str, tone: str, alert: str | None, sensitive: bool, urgent: bool = True) -> dict:
    """Identidad de la pieza. ``urgent`` (policiales, incendios, alertas, clima, luto) conserva
    la tinta oscura y la energía; una nota informativa no puede parecer un parte policial:
    fondo del color de la sección (no casi negro), energía media y sin glitch."""
    t = dict(CLIMA if tone in ("storm", "heat") else THEMES.get(fold(section), THEMES["sociedad"]))
    t["register"] = "urgente" if urgent else "informativo"
    if not urgent:
        t.update(base=_shade(t["accent"], 0.42), energy=min(float(t["energy"]), 0.5), glitch=False)
    if alert:
        t["accent"] = alert
    if sensitive:  # luto: sobrio, sin energía
        t.update(energy=0.15, glitch=False, pattern="plain", accent="#C9CCD2")
    t["section"] = fold(section) or "sociedad"
    return t


# Tema → paleta, por encima de la sección en notas informativas ("agua potable" en Interior es azul).
TOPIC_THEMES: list[tuple[str, dict]] = [
    (r"\bagua\b|hidric|cloaca|acueduct|\briego\b", {"accent": "#1E7FD8", "second": "#8FD3FF", "base": "#0D3560", "pattern": "dots"}),
]


def topic_theme(text: str) -> dict | None:
    f = fold(text)
    return next((dict(t) for rx, t in TOPIC_THEMES if re.search(rx, f)), None)


# Palabra (regex sin acentos) → emoji. Orden = prioridad. Archivo: assets de @lobehub/fluent-emoji-3d.
STICKERS: list[tuple[str, str, str]] = [
    (r"\btormenta", "26c8-fe0f", "tormenta"),
    (r"\blluvi|\bprecipitac", "1f327-fe0f", "lluvia"),
    (r"\brayos?\b|\brelampag", "26a1", "rayo"),  # "eléctricos" (tableros, red) no es un rayo
    (r"\bgranizo", "1f9ca", "granizo"),
    (r"\bcalor\b|\btemperatura", "1f321-fe0f", "termometro"),
    (r"\bsol\b|\bsoleado", "2600-fe0f", "sol"),
    (r"\bmosquito|\bdengue", "1f99f", "mosquito"),
    (r"\brepelente", "1f9f4", "repelente"),
    (r"\bhidrat|\bagua\b", "1f4a7", "agua"),
    (r"\bvacun", "1f489", "vacuna"),
    (r"\bhospital", "1f3e5", "hospital"),
    (r"\bambulancia", "1f691", "ambulancia"),
    (r"\bbomber", "1f692", "bomberos"),
    (r"\bincendi|\bfuego\b", "1f525", "fuego"),
    (r"\bdetenid|\baprehendid|\barrest", "1f694", "patrullero"),
    (r"\bpolic", "1f46e", "policia"),
    (r"\ballanamient", "1f50d", "lupa"),
    (r"\brob\w*\b|\bhurt", "1f512", "candado"),
    (r"\bchoque|\bcolision|\bsiniestro", "1f4a5", "choque"),
    (r"\bmoto", "1f3cd-fe0f", "moto"),
    (r"\bauto\b|\bvehiculo", "1f697", "auto"),
    (r"\bruta\b", "1f6e3-fe0f", "ruta"),
    (r"\bdepartamento|\bedificio|\bcomplejo", "1f3e2", "edificio"),
    (r"\bvivienda|\bcasa\b|\bhogar", "1f3e0", "casa"),
    (r"\bevacuad|\bvecinos", "1f9cd", "persona"),
    (r"\bcanasta|\bsupermercado|\bcompra", "1f6d2", "carrito"),
    (r"\bpan\b|\bpanader", "1f35e", "pan"),
    (r"\bverdura|\bfruta", "1f96c", "verdura"),
    (r"\bprecio|\bcuota|\bcosto", "1f3f7-fe0f", "etiqueta"),
    (r"\bpobre|\bindigencia|\bsalario|\bpesos\b|\$", "1f4b8", "dinero"),
    (r"\binforme|\bestudio|\bdatos\b", "1f4ca", "grafico"),
    (r"\bescuela|\bcolegio|\bclases", "1f3eb", "escuela"),
    (r"\balumn|\bestudiant", "1f392", "mochila"),
    (r"\bmatricula|\binscripc", "1f4cb", "planilla"),
    (r"\bresiduo|\bbasura|\bescombro", "1f5d1-fe0f", "tacho"),
    (r"\bpoda\b", "1f333", "arbol"),
    (r"\bmueble", "1f6cb-fe0f", "sillon"),
    (r"\bcamion|\btransferencia", "1f69a", "camion"),
    (r"\bobra\b|\bobras\b|\bpavimen", "1f6a7", "obra"),
    (r"\bluz\b|\benergia\b", "1f4a1", "luz"),
    (r"\btelefono|\bllama\w* al\b|\bwhatsapp", "1f4de", "telefono"),
    (r"\bhorario|\bhoras?\b", "23f0", "reloj"),
    (r"\bsabado|\bdomingo|\blunes|\bmartes|\bmiercoles|\bjueves|\bviernes|\bfecha", "1f4c5", "calendario"),
    (r"\bubicac|\bpredio|\bparaje|\bzona\b", "1f4cd", "ubicacion"),
    (r"\bfestival|\bshow\b|\bentradas", "1f39f-fe0f", "entrada"),
]
CLOSERS = [  # remates de gancho que pasan a gráfico (no a texto)
    (r"\btoma nota\b\.?", "note", "TOMÁ NOTA"),
    (r"\bmira (?:estos )?(?:datos|esto)\b\.?", "look", "MIRÁ"),
    (r"\bte contamos\b\.?", "talk", "TE CONTAMOS"),
    (r"\benterate\b\.?", "talk", "ENTERATE"),
]
CLOSER_EMOJI = {"note": ["1f4dd"],  # la libreta ya trae lápiz: sin mano escribiendo
                "look": ["1f50d"], "talk": ["1f4e3"]}


def stickers_in(words: list[dict], limit: int = 2, seen: set[str] | None = None) -> list[dict]:
    """Stickers por palabra dicha, a lo sumo ``limit``. ``seen`` es compartido por
    todo el video: cada emoji aparece una sola vez por pieza."""
    out: list[dict] = []
    seen = seen if seen is not None else set()
    prev = ""
    for i, w in enumerate(words):
        t = fold(w["t"])
        raw, prev_raw, prev = str(w["t"]).strip(), prev, str(w["t"]).strip()
        nxt = str(words[i + 1]["t"]).strip() if i + 1 < len(words) else ""
        if raw[:1].isupper() and ((prev_raw and prev_raw[-1:] not in ".!?:") or (nxt[:1].isupper() and raw[-1:] not in ".!?:,")):
            continue  # nombre propio ("Juan Domingo Perón", "Sol Alzú advirtió"): no es la cosa
        for rx, code, name in STICKERS:
            if code not in seen and re.search(rx, t + " "):
                out.append({"code": code, "name": name, "at": w["f"]})
                seen.add(code)
                break
        if len(out) >= limit:
            break
    return out


def split_hook(text: str) -> tuple[str, dict | None]:
    """Separa el remate ("Tomá nota") del titular: el remate pasa a sticker."""
    t = text.strip()
    f = fold(t)
    for rx, kind, label in CLOSERS:
        m = re.search(rx, f)
        if m:
            head = t[: m.start()].rstrip(" .,!¡")
            return head or t, {"kind": kind, "label": label, "emoji": CLOSER_EMOJI[kind]}
    return t, None


NOUN_AFTER = re.compile(r"^\s*(?:nuevos?|nuevas?)?\s*([a-záéíóúñ]+)", re.I)


def cartel_for(beat: dict, btxt: str) -> dict | None:
    """Cartel narrativo del tramo: rótulo corto + valor, tomado del guion validado."""
    value = str(beat.get("value") or "").strip()
    label = str(beat.get("label") or "").strip()
    if not value and not label:
        return None
    if value and re.fullmatch(r"\d{1,3}", value):  # cantidad: "3 CENTROS"
        m = re.search(r"\b(?:" + value + r"|" + "|".join(["uno", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez"]) + r")\b(.*)", fold(btxt))
        noun = NOUN_AFTER.match(m.group(1)).group(1) if m and NOUN_AFTER.match(m.group(1)) else ""
        return {"kicker": label.upper(), "value": f"{value} {noun.upper()}".strip()}
    kicker = label.upper() if value else ""  # sin valor, el rótulo es el cartel: nunca dos veces lo mismo
    return {"kicker": kicker, "value": (value or label).upper()}


TEMPORAL = re.compile(r"\b(antes|ahora|paso de|subio de|bajo de|el mes pasado|el ano pasado|anterior|respecto)\b")


NEGATIONS = [  # frases del guion que el cartel resume con sentido (y en positivo cuando lo es)
    (r"no hubo (?:personas )?(?:herid|lesionad|afectad)", "SIN HERIDOS", "2705"),
    (r"no se registraron (?:personas )?(?:herid|lesionad|victimas)", "SIN HERIDOS", "2705"),
    (r"solo danos materiales|solo hubo danos", "SÓLO DAÑOS MATERIALES", "1f3e0"),
    (r"no hubo (?:victimas|muertos)", "SIN VÍCTIMAS", "2705"),
]


def negation_cartel(text: str) -> dict | None:
    f = fold(text)
    hits = [(lab, code) for rx, lab, code in NEGATIONS if re.search(rx, f)]
    if not hits:
        return None
    return {"kicker": "", "value": hits[0][0], "lines": [h[0] for h in hits[:2]], "file": f"lab/_emoji/{hits[0][1]}.webp"}


# ── Íconos 3D de los componentes (motion-lab/4) ─────────────────────────
# Los nombres de ícono del planificador pasan a emoji 3D (Fluent Emoji, MIT).
ICON_EMOJI: dict[str, str] = {
    "alert": "26a0-fe0f", "bolt": "26a1", "rain": "1f327-fe0f", "hail": "1f9ca", "thermo": "1f321-fe0f",
    "drop": "1f4a7", "sun": "2600-fe0f", "shield": "1f6e1-fe0f", "check": "2705", "pin": "1f4cd",
    "cal": "1f4c5", "hospital": "1f3e5", "clock": "23f0", "money": "1f4b5", "cart": "1f6d2", "house": "1f3e0", "truck": "1f69a",
    "flame": "1f525", "info": "1f4a1", "school": "1f3eb", "phone": "1f4f1", "bug": "1f99f",
    "share": "1f4e4", "save": "1f516", "chat": "1f4ac", "up": "1f4c8", "down": "1f4c9",
    # motion-lab/5
    "person": "1f9d1", "worker": "1f477", "call": "1f4de", "weekcal": "1f5d3-fe0f", "wind": "1f32c-fe0f", "car": "1f697",
    "hourglass": "23f3", "receipt": "1f9fe", "globe": "1f310", "warning": "26a0-fe0f", "clipboard": "1f4cb",
}
MEDAL = {1: "1f947", 2: "1f948", 3: "1f949"}
CTA_ICON = {"share": "share", "save": "save", "comment": "chat"}


def icon_file(name: str | None) -> str:
    return f"lab/_emoji/{ICON_EMOJI.get(name or 'info', ICON_EMOJI['info'])}.webp"


def attach_icons(scenes: list[dict]) -> None:
    """Agrega a cada gráfico el archivo 3D de su ícono (no cambia qué se elige)."""
    for sc in scenes:
        for g in sc["graphics"]:
            d = g["data"]
            if g["type"] == "cta":
                d["icon_file"] = icon_file(CTA_ICON.get(d.get("mode"), "pin"))
            elif g["type"] == "trend":
                d["icon_file"] = icon_file("down" if d.get("dir") == "down" else "up")
            elif "icon" in d:
                d["icon_file"] = icon_file(d["icon"])
            for it in d.get("items") or []:
                if isinstance(it, dict) and "icon" in it:
                    it["icon_file"] = icon_file(it["icon"])
