"""Detectores de casos gráficos (motion-lab/5), sin IA y sin excepciones por noticia.

Cada detector lee un tramo del guion (o un texto del archivo) y devuelve el
componente que corresponde y sus datos **tal como están escritos**: nunca
completa, estima ni redondea. Si falta una parte del dato, el detector no
dispara (por ejemplo, "máxima" sin "mínima" no es un rango de temperatura).

Los usa el planificador (``planner.py``), la minería del corpus
(``corpus.py``: cuántas notas reales activarían cada componente) y la galería.
"""
from __future__ import annotations

import re
import unicodedata

NUMW = {"un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
        "nueve": 9, "diez": 10, "once": 11, "doce": 12, "quince": 15, "veinte": 20, "treinta": 30, "cuarenta": 40, "cien": 100}
N = r"(\d{1,3}(?:\.\d{3})*(?:,\d+)?|" + "|".join(sorted(NUMW, key=len, reverse=True)) + r")"
WEEKDAYS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
PHONES = {"911": "EMERGENCIAS", "107": "EMERGENCIAS MÉDICAS", "100": "BOMBEROS", "101": "POLICÍA", "102": "NIÑEZ Y ADOLESCENCIA",
          "103": "DEFENSA CIVIL", "144": "VIOLENCIA DE GÉNERO", "137": "VÍCTIMAS DE VIOLENCIA", "147": "ATENCIÓN CIUDADANA"}
UPPER = r"[A-ZÁÉÍÓÚÑ]"
NAME = UPPER + r"[\wáéíóúñ]+(?:\s+(?:de\s+(?:la\s+)?|del\s+)?" + UPPER + r"[\wáéíóúñ]+){0,3}"


def fold1(text: str) -> str:
    """Minúsculas sin acentos conservando la longitud (los índices sirven sobre el original)."""
    return "".join(unicodedata.normalize("NFD", c)[0] for c in str(text or "")).lower()


def num(raw: str) -> float | None:
    r = fold1(raw).strip()
    if r in NUMW:
        return float(NUMW[r])
    if not re.fullmatch(r"\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?", r):
        return None
    return float(r.replace(".", "").replace(",", "."))


def decimals(raw: str) -> int:
    return len(raw.split(",")[1]) if "," in raw else 0


def clause_after(text: str, end: int, limit: int = 48) -> str:
    """Resto de la frase después de un dato, cortado en palabra entera (nunca a la mitad)."""
    rest = re.split(r"[.,;:\n(!?¡¿]", text[end:], maxsplit=1)[0].strip(" ,")
    if re.match(r"(?:y|e|o|pero|mientras|aunque)\b", rest, re.IGNORECASE):  # otra frase, no el rótulo del dato
        return ""
    if len(rest) <= limit:
        return rest
    cut = rest[:limit].rsplit(" ", 1)[0]
    return re.sub(r"\s+(?:y|e|o|de|del|la|el|los|las|en|para|con|que|a|al)$", "", cut)


# ── detectores: (texto original) → datos o None ──────────────────────────
def fraction(t: str, f: str):
    m = re.search(rf"\b{N}\s+de\s+cada\s+{N}\b", f)
    if m:
        a, b = num(m.group(1)), num(m.group(2))
        if not a or not b or not (a < b <= 100 and a == int(a) and b == int(b)):
            return None
        return {"num": int(a), "den": int(b), "label": clause_after(t, m.end())}
    # "el 19% de los alumnos": parte de una población (entero, sin verbo de variación delante, eso es delta).
    m = re.search(r"\b(?:el|un|apenas|solo|solamente)\s+(?:el\s+)?(\d{1,2})\s*(?:%|por\s*ciento)\s+de\s+(?:los|las)\s+(?=[a-z])", f)
    if m and not re.search(rf"\b(?:{VERB_UP}|{VERB_DOWN})\b\s*(?:un|en|el)?\s*$", f[max(0, m.start() - 30):m.start() + 3]):
        a = int(m.group(1))
        if 1 <= a <= 99:
            de = f.index(" de ", m.end(1))
            return {"num": a, "den": 100, "head": f"{a}%", "label": clause_after(t, de + 1)}
    return None


VERB_UP = r"aument\w*|sub(?:io|ieron|e|en|ira|iran)|increment\w*|crec(?:io|ieron|e|en)|se encarec\w*|trep[oó]"
VERB_DOWN = r"baj(?:o|aron|a|an)|cay(?:o|eron)|cae|caen|disminu\w*|se reduj\w*|redujo|descend\w*|retroced\w*"


def delta(t: str, f: str):
    m = re.search(rf"\b({VERB_UP}|{VERB_DOWN})\b[^.%\d]{{0,40}}?(\d+(?:,\d+)?)\s*(?:%|por\s*ciento)", f)
    if not m:
        return None
    v = num(m.group(2))
    if v is None or v <= 0 or v > 500:
        return None
    down = bool(re.fullmatch(VERB_DOWN, m.group(1)))
    return {"dir": "down" if down else "up", "value": v, "decimals": decimals(m.group(2)), "label": clause_after(t, m.end())}


def progress(t: str, f: str):
    m = re.search(r"(\d{1,3})\s*(?:%|por\s*ciento)\s*(?:de\s+)?(?:avance|ejecuci\w*|completad\w*|terminad\w*|concluid\w*)", f) or \
        re.search(r"(?:avance|ejecucion)\s+(?:de\s+(?:la\s+)?obra\s+|del\s+\w+\s+)?(?:es\s+del?|del?|alcanza\s+el|llega\s+al|supera\s+el|ronda\s+el)\s*(\d{1,3})\s*(?:%|por\s*ciento)", f)
    if not m:
        return None
    v = int(m.group(1))
    if not 0 < v <= 100:
        return None
    return {"value": v, "label": "AVANCE DE OBRA" if re.search(r"\bobras?\b", f) else "AVANCE"}


def score(t: str, f: str):
    if not re.search(r"venci|gan[oóa]|derrot|empat|igual[oó]|golea|partido|resultado|marcador|\bgol(?:es)?\b|triunfo|cayo ante", f):
        return None
    m = re.search(r"(?<!\bde )(?<!\bdesde )\b(\d{1,2})\s*(?:a|-)\s*(\d{1,2})\b(?!\s*(?:h|hs|horas|anos|dias|de (?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)))", f)
    if not m:
        return None
    teams = re.search(rf"({NAME})\s+(?:venció|derrotó|goleó|le ganó|igualó|empató|cayó ante|perdió con|perdió ante)\s+(?:a\s+|con\s+|ante\s+)?({NAME})", t)
    return {"a": int(m.group(1)), "b": int(m.group(2)), "home": teams.group(1) if teams else "", "away": teams.group(2) if teams else ""}


ORD = {"primer": 1, "primero": 1, "primera": 1, "segundo": 2, "segunda": 2, "tercer": 3, "tercero": 3, "tercera": 3, "cuarto": 4,
       "cuarta": 4, "quinto": 5, "quinta": 5}


def rank(t: str, f: str):
    m = re.search(r"\b(primer[oa]?|segund[oa]|tercer[oa]?|cuart[oa]|quint[oa]|\d{1,2}\s*[°º])\s+(lugar|puesto|posicion|premio)\b", f)
    if m:
        raw = m.group(1).replace(" ", "")
        pos = ORD.get(raw) or int(re.sub(r"\D", "", raw))
        return {"pos": pos, "label": clause_after(t, m.end(), 40), "kind": m.group(2)}
    m = re.search(r"\b(?:se consagr\w+|salio|fue|quedo|salieron|fueron|quedaron)\s+campe[oó]n\w*", f) \
        or re.search(r"\bcampeon(?:a|es|as)?\s+(?:del|de la|de los|en el|en la|nacional|provincial|argentin\w*|mundial|sudamerican\w*)\b", f) \
        or re.search(r"\b(?:logr\w+|obtuv\w+|gan\w+|conquist\w+|se quedaron con|se quedo con)\s+el\s+titulo\b", f) \
        or re.search(r"\btriunf\w+\s+en\s+(?:el|la)\s+(?:[a-z]+\s+){0,3}(?:campeonato|torneo|certamen|mundial|nacional|copa)\b", f)
    if m:
        # El rótulo concuerda con lo que dice el texto: campeona, campeones, campeonas; "lograron el título" es plural.
        w = re.search(r"campeon(a|es|as)?\b", m.group(0))
        plural = bool(re.search(r"\b\w+(?:aron|ieron)\b", m.group(0)))
        title = {"a": "campeona", "es": "campeones", "as": "campeonas"}.get(w.group(1) if w else "", "campeones" if plural else "campeón")
        return {"pos": 1, "label": clause_after(t, m.end(), 40), "kind": "campeon", "title": title}
    return None


def phone(t: str, f: str):
    rx = r"(?:llam\w*|linea|telefono|telefonic\w*|comunicarse|comunicate|marcar|whatsapp|numero|contacto|al\s+(?=\d))[^.\d]{0,28}?" \
         r"\b(0800[\s-]?\d{3}[\s-]?\d{4}|\d{3,4}[\s-]\d{3}[\s-]?\d{4}|\d{10}|\d{3})\b"
    for m in re.finditer(rx, f):
        n = m.group(1)
        if len(n) == 3 and n not in PHONES:
            continue
        label = PHONES.get(n) or ("WHATSAPP" if "whatsapp" in f[max(0, m.start() - 10):m.end()] else "LÍNEA GRATUITA" if n.startswith("0800") else "TELÉFONO")
        return {"number": t[m.start(1):m.end(1)], "label": label}
    return None


def checklist(t: str, f: str):
    m = re.search(r"(?:requisitos?|documentacion|deben (?:llevar|presentar)|hay que llevar|tienen que (?:llevar|presentar)|necesitan?)\b[^:.]{0,30}:\s*([^.\n]+)", f)
    if not m:
        return None
    parts = [p.strip(" ,;") for p in re.split(r",|;|\s+y\s+|\s+e\s+", t[m.start(1):m.end(1)])]
    items = [p[:1].upper() + p[1:] for p in parts if 2 < len(p) <= 42]
    return {"items": items[:5], "title": "REQUISITOS" if "requisit" in f[m.start():m.end()] else "QUÉ LLEVAR"} if len(items) >= 2 else None


def weekdays(t: str, f: str):
    day = r"(lunes|martes|miercoles|jueves|viernes|sabado|domingo)"
    # "de lunes a viernes", "desde el martes 13 hasta el viernes 16", "del jueves 3 al domingo 6": rango, no días sueltos
    rng = re.search(rf"\b(?:de|desde|del)(?:\s+el)?\s+{day}(?:\s+\d{{1,2}})?\s+(?:a|al|hasta)(?:\s+el)?\s+{day}\b", f)
    if rng and t[rng.start(1)].islower():
        a, b = WEEKDAYS.index(rng.group(1)), WEEKDAYS.index(rng.group(2))
        if a < b:
            name = lambda i: t[[m.start() for m in re.finditer(WEEKDAYS[i], f)][0]:][:len(WEEKDAYS[i])].upper()  # noqa: E731
            return {"days": list(range(a, b + 1)), "range": True, "label": f"DE {name(a)} A {name(b)}"}
    days = []
    for m in re.finditer(r"\b(" + "|".join(WEEKDAYS) + r")s?\b", f):
        if t[m.start()].islower() and WEEKDAYS.index(m.group(1)) not in days:  # mayúscula en medio = nombre propio
            days.append(WEEKDAYS.index(m.group(1)))
    if len(days) >= 2:
        return {"days": sorted(days), "range": False, "label": ""}
    return None


def minmax(t: str, f: str):
    mx = re.search(r"maxima(?:s)?(?:\s+(?:de|prevista de|que rondara los|cercana a los|de hasta))?\s+(-?\d{1,2})\s*(?:°|grados)?", f)
    mn = re.search(r"minima(?:s)?(?:\s+(?:de|prevista de|que rondara los|cercana a los))?\s+(-?\d{1,2})\s*(?:°|grados)?", f)
    if not (mx and mn):
        return None
    hi, lo = int(mx.group(1)), int(mn.group(1))
    return {"min": lo, "max": hi} if lo < hi else None


def gauge(t: str, f: str):
    m = re.search(rf"{N}\s*(?:km/h|kilometros por hora|km por hora)", f)
    if not m or (v := num(m.group(1))) is None or not 5 <= v <= 300:
        return None
    lab = "RÁFAGAS" if "rafaga" in f else "VIENTO" if re.search(r"viento|zonda", f) else "VELOCIDAD"
    return {"value": v, "label": lab, "max": int(max(60, -(-v * 1.3 // 20) * 20))}


def raingauge(t: str, f: str):
    if not re.search(r"lluvi|precipit|llovi|agua caida|acumul", f):
        return None
    m = re.search(r"(\d{1,3}(?:,\d+)?)\s*(?:mm|milimetros)\b", f)
    if not m or (v := num(m.group(1))) is None or v <= 0:
        return None
    return {"value": v, "decimals": decimals(m.group(1)), "max": int(max(20, -(-v * 1.3 // 10) * 10))}


def distance(t: str, f: str):
    m = re.search(r"\ba\s+(\d{1,4}(?:,\d+)?)\s*(?:km|kilometros)\s+(?:al\s+\w+\s+)?de\s+(?:la\s+|el\s+)?", f)
    if m:
        dest = re.match(NAME, t[m.end():])
        v = num(m.group(1))
        if dest and v:
            return {"value": v, "to": dest.group(0).rstrip("."), "label": ""}
    m = re.search(r"\b(?:recorrido|trayecto|tramo|extension)\s+de\s+(\d{1,4}(?:,\d+)?)\s*(?:km|kilometros)", f)
    if m and (v := num(m.group(1))):
        return {"value": v, "to": "", "label": t[m.start():m.start() + len(m.group(0).split(" de ")[0])].upper()}
    return None


def route(t: str, f: str):
    m = re.search(r"\bruta\s+(nacional|provincial)?\s*(?:n[°º.]?\s*|numero\s*)?(\d{1,3})\b", f)
    if not m:
        return None
    km = re.search(r"\b(?:km|kilometro)\.?\s*(\d{1,4})\b", f[m.end():m.end() + 60])
    return {"kind": m.group(1) or "", "number": m.group(2), "km": km.group(1) if km else ""}


def timeline(t: str, f: str):
    years = []
    for m in re.finditer(r"\b(19[3-9]\d|20[0-4]\d)\b", f):
        if m.group(1) not in years:
            years.append(m.group(1))
    if len(years) < 2:
        return None
    return {"years": sorted(years)[:5]}


UNITS = {"dias": "DÍAS", "jornadas": "JORNADAS", "horas": "HORAS", "semanas": "SEMANAS", "meses": "MESES", "minutos": "MINUTOS"}


def duration(t: str, f: str):
    m = re.search(rf"\b(?:durante|por|plazo de|dentro de|en los proximos|en las proximas|a lo largo de)\s+(?:los\s+|las\s+)?(?:proximos\s+|proximas\s+)?{N}\s+(dias|jornadas|horas|semanas|meses|minutos)\b", f)
    if not m or (v := num(m.group(1))) is None or v != int(v) or not 2 <= v <= 120:
        return None
    return {"value": int(v), "unit": UNITS[m.group(2)]}


STOP_PRICE = {"de", "del", "la", "el", "los", "las", "un", "una", "cuesta", "cuestan", "vale", "valen", "a", "en", "por", "con", "es", "son",
              "esta", "estan", "pasa", "paso", "llega", "llego", "se", "ubica", "valor", "precio", "monto", "total", "hasta", "desde", "unos", "mientras",
              "mantiene", "mensual", "incremento", "aumento", "suba", "baja", "pesos"}
VERBISH = re.compile(r"(?:ó|aron|ieron|ando|iendo|endo|aba|ía)$", re.IGNORECASE)


def receipt(t: str, f: str):
    rows = []
    for m in re.finditer(r"\$\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?", t):
        before = re.split(r"[.,;:\n]|\s(?:y|e|a|mientras|que)\s", t[max(0, m.start() - 40):m.start()])[-1]
        # El rótulo es el sustantivo que nombra el precio ("nafta súper"), nunca el verbo ("alcanzó", "se ubicó").
        words = [w for w in re.findall(r"[^\W\d_]+", before) if fold1(w) not in STOP_PRICE and not VERBISH.search(w)]
        rows.append({"label": " ".join(words[-3:]).upper(), "text": t[m.start():m.end()].replace(" ", "")})
    seen: set[str] = set()
    rows = [r for r in rows if r["label"] and not (r["text"] in seen or seen.add(r["text"]))]  # el mismo monto repetido no es un ticket
    return {"rows": rows[:5]} if len(rows) >= 3 else None


def alertlevel(t: str, f: str):
    m = re.search(r"\balerta\s+(amarilla|naranja|roja)\b", f)
    return {"level": m.group(1)} if m else None


def web(t: str, f: str):
    m = re.search(r"(?<![@\w.])((?:https?://)?(?:www\.)?[a-z0-9][a-z0-9-]{2,}(?:\.[a-z0-9][a-z0-9-]*)*\.(?:gob\.ar|gov\.ar|com\.ar|org\.ar|edu\.ar|net\.ar|ar|com|org))(/[\w/.-]*)?\b", f)
    # Nunca se muestra un sitio de apuestas ni un dominio mal formado ("bbb-.ar").
    if m and not re.fullmatch(r"\d+(?:\.\d+)*", m.group(1)) and not re.search(r"bet|casino|apuest|slot|-\.", m.group(0)):
        return {"url": t[m.start(1):m.end(2) if m.group(2) else m.end(1)].lower().replace("https://", "").replace("http://", ""), "label": ""}
    m = re.search(r"\b(inscripci\w*|turnos?|tramites?|formulario)\b[^.]{0,40}\b(en linea|online|via web|pagina web|sitio web|plataforma)\b", f)
    if m:
        return {"url": "", "label": f"{t[m.start(1):m.end(1)].upper()} ONLINE"}
    return None


def quote(t: str, f: str):
    # Una cita es una frase dicha por alguien: comillas + verbo de habla pegado (antes o después).
    # Títulos de obras o de programas entre comillas no son citas.
    speech = r"(?:dijo|afirmó|señaló|explicó|sostuvo|expresó|indicó|remarcó|aseguró|destacó|manifestó|advirtió)"
    for m in re.finditer(r"(?:“([^”]{20,170})”|\"([^\"]{20,170})\"|«([^»]{20,170})»)", t):
        body = next(g for g in m.groups() if g)
        near = t[max(0, m.start() - 60):m.start()] + " " + t[m.end():m.end() + 40]
        if len(body.split()) >= 4 and re.search(speech, near):
            who = re.search(rf"{speech}\s+(?:el\s+|la\s+)?(?:[a-záéíóúñ]+\s+)?({NAME})", t[m.end():m.end() + 80]) or \
                re.search(rf"({NAME})\s+{speech}", t[max(0, m.start() - 60):m.start()])
            return {"text": body.strip(" ,."), "who": who.group(1) if who else ""}
    return None


# Orden = prioridad: lo más específico primero (un "25 % de avance" es progreso, no porcentaje suelto).
DETECTORS = [
    ("minmax", minmax), ("raingauge", raingauge), ("gauge", gauge), ("progress", progress), ("delta", delta), ("fraction", fraction),
    ("score", score), ("rank", rank), ("weekdays", weekdays), ("checklist", checklist), ("phone", phone), ("web", web),
    ("distance", distance), ("route", route), ("duration", duration), ("timeline", timeline), ("receipt", receipt),
    ("alertlevel", alertlevel), ("quote", quote),
]
# Los que reemplazan a un contador/anillo/calendario genérico (van antes de las ramas de cifra).
DATA_FIRST = {"minmax", "raingauge", "gauge", "progress", "delta", "fraction", "score", "weekdays"}


def detect_all(text: str) -> list[tuple[str, dict]]:
    t = str(text or "")
    f = fold1(t)
    out = []
    for name, fn in DETECTORS:
        d = fn(t, f)
        if d:
            out.append((name, d))
    return out


def detect(text: str, allow: set[str] | None = None) -> tuple[str, dict] | None:
    for name, d in detect_all(text):
        if allow is None or name in allow:
            return name, d
    return None
