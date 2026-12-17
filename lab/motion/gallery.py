"""Galería de componentes gráficos del laboratorio (motion-lab/5), sin IA.

    python -m lab.motion.gallery [--prod-data C:\\LVR\\data] [--render]

Arma un clip corto por componente con **datos reales**:
- los componentes que ya usan los casos salen de la escena real de su caso
  (misma foto, mismo tema, mismos datos);
- los componentes nuevos salen del primer ejemplo limpio que los detectores
  (``detect.py``) encuentran en el archivo de noticias scrapeadas.

Escribe en ``lab/motion/out/gallery/`` (no versionado: fotos y textos de
terceros). En el repo queda sólo ``gallery_coverage.json`` con conteos.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
from pathlib import Path

from lab.motion import detect, planner, style
from lab.motion.corpus import load_texts

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "lab" / "motion" / "out" / "gallery"
EVIDENCE = ROOT / "docs" / "refactor" / "evidence" / "claude-motion-lab"
PUBLIC_LAB = ROOT / "remotion" / "public" / "lab"

# Cuándo elige el planificador cada componente (regla general, no por noticia).
RULES = {
    "headline": "Gancho: primera frase del guion, con la palabra clave resaltada.",
    "counter": "Una cifra suelta (monto, cantidad grande) dicha por la voz.",
    "coins3d": "Acompaña al contador cuando la cifra es plata.",
    "ring": "Porcentaje que es una parte de un total (≤ 100 %).",
    "thermometer": "Temperatura en grados.",
    "calendar": "Un día concreto (día de la semana y/o fecha).",
    "clock": "Una hora puntual (a las 21 h).",
    "clockrange": "Franja horaria (de 8 a 13 h).",
    "steps": "Lista ordenada de tres o más pasos.",
    "tip": "Recomendación o consejo sin dato.",
    "cta": "Cierre: compartir, guardar, comentar o seguir según el tipo de nota.",
    "bars": "Dos montos del mismo concepto en el tiempo (antes y ahora).",
    "tags": "Dos montos de cosas distintas.",
    "trend": "Sube o baja sin cifra.",
    "keyfact": "Dato de texto (lugar, nombre de un programa) sin número.",
    "tally": "Cantidad chica (1 a 12) de cosas contables: un ícono por unidad.",
    "stamp": "Rótulos de impacto en tormentas (granizo, ráfagas).",
    "ribbon": "Rótulos de quién/qué en collage, o detalle de una cifra.",
    "chips": "Lugares y rótulos anclados al pin del mapa o sobre la foto.",
    "map3d": "Localidad del nomenclador riojano: mapa en relieve con pin.",
    "sticker": "Objeto concreto que se nombra (paraguas, mosquito, casa): emoji 3D.",
    "cartel": "Negación o dato narrativo sobre la foto (\"sin heridos\").",
    "closer": "\"Tomá nota\", \"mirá\", \"contanos\": libreta o gesto, no texto.",
    "fraction": "\"3 de cada 10\": pictogramas, se encienden los que cuentan.",
    "delta": "\"Subió 25 %\", \"cayó 10,9 %\": barras antes/ahora proporcionales (antes caía en un anillo de porcentaje, que sugiere una parte de un total).",
    "progress": "\"70 % de avance\": barra de obra (antes, anillo).",
    "score": "Resultado deportivo \"2 a 1\" con verbo de partido: marcador; ganador en color.",
    "rank": "\"Segundo puesto\", \"campeón\": podio con la medalla que corresponde.",
    "phone": "\"Llamá al 107\", 0800: número marcado dígito a dígito con su servicio.",
    "checklist": "Requisitos o qué llevar: tablilla con tildes (no tienen orden; los pasos sí).",
    "weekdays": "Dos o más días de la semana o \"de lunes a viernes\".",
    "minmax": "Máxima y mínima juntas: escala de temperatura.",
    "gauge": "Velocidad en km/h (ráfagas, viento): velocímetro.",
    "raingauge": "Milímetros de lluvia: pluviómetro que se llena.",
    "distance": "\"A 120 km de Chilecito\": ruta con el auto llegando al destino.",
    "route": "\"Ruta Nacional 38, km 12\": escudo y mojón.",
    "timeline": "Dos o más años en el mismo tramo: línea de tiempo.",
    "duration": "\"Durante 48 horas\", \"60 días\": celdas que se llenan.",
    "receipt": "Tres o más precios distintos: ticket impreso.",
    "alertlevel": "Alerta amarilla/naranja/roja: escala de cuatro niveles.",
    "web": "Dirección web o trámite online: navegador que la escribe.",
    "quote": "Frase entre comillas con verbo de habla (dijo, afirmó): cita.",
}
NAMES = {**{k: v[1] for k, v in planner.COMPONENT_OF.items()}, "counter": "Contador + monedas 3D", "map3d": "Mapa 3D + rótulos anclados", "closer": "Libreta 'Tomá nota'", "tags": "Etiquetas de precio",
         "chips": "Texto anclado", "headline": "Titular de impacto", "tally": "Íconos que caen", "cta": "Cierre con CTA"}
# Sección con la que se ve cada componente nuevo (paleta y fondo reales del sistema).
SECTION_OF = {"score": "deportes", "rank": "deportes", "delta": "economia", "receipt": "economia", "fraction": "sociedad",
              "progress": "interior", "phone": "salud", "checklist": "educacion", "weekdays": "sociedad", "distance": "interior",
              "route": "interior", "timeline": "cultura", "duration": "sociedad", "web": "educacion", "quote": "politica"}
WEATHER = {"minmax", "gauge", "raingauge", "alertlevel"}
ALLCAPS = re.compile(r"\b[A-ZÁÉÍÓÚÑ]{2,}\s+[A-ZÁÉÍÓÚÑ]{2,}\b")
TEXT_KEYS = {"label", "home", "away", "to", "text", "who"}


def _clean(d: dict) -> bool:
    """Ejemplo legible: los textos que vienen de la nota no son un pedazo de título en mayúsculas."""
    for k, v in d.items():
        if k == "rows":
            if not all(len(r["label"]) <= 26 for r in v):
                return False
        elif k in TEXT_KEYS and isinstance(v, str) and (ALLCAPS.search(v) and k != "label" or len(v) > 120 or re.search(r"[a-záéíóú]\s+[A-ZÁÉÍÓÚ][a-záéíóú]+\s+[A-ZÁÉÍÓÚ]{2,}", v)):
            return False
        elif k == "label" and isinstance(v, str) and re.search(r"[a-z]", v) and ALLCAPS.search(v):
            return False
    return True


def meta_texts(prod: Path) -> list[tuple[str, str]]:
    """Textos completos de la cola de Meta (nota web + texto de Instagram), sólo lectura."""
    path = prod / "noticias_meta.json"
    if not path.is_file():
        return []
    d = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for x in d if isinstance(d, list) else d.values():
        if not isinstance(x, dict):
            continue
        w = x.get("web_editorial")
        if isinstance(w, dict):
            w = " ".join(str(v) for v in w.values() if isinstance(v, str))
        out.append((str(x.get("seccion") or "?"), " ".join([str(x.get("titulo") or ""), str(w or ""), str(x.get("texto_instagram") or "")])))
    return out


# Componentes existentes que ningún caso usa todavía: ejemplo real del archivo (mismo criterio que el planificador).
EXTRA = {
    "ring": lambda t, f: (m := re.search(r"\b(\d{1,2}(?:,\d)?)\s*%\s+de\s+(?:los|las)\s+([a-záéíóúñ]+(?:\s+[a-záéíóúñ]+){0,3})", t)) and
    {"value": detect.num(m.group(1)), "label": re.sub(r"(?:\s+(?:en|de|del|la|el|y|que|con|a|se|por))+$", "", t[m.start(0) + len(m.group(1)):m.end()].lstrip(" %"))},
    "clock": lambda t, f: (m := re.search(r"\ba las (\d{1,2})(?:[:.](\d{2}))?\s*(?:h|hs|horas)\b", f)) and int(m.group(1)) <= 23 and
    {"hh": int(m.group(1)), "mm": int(m.group(2) or 0)},
    "bars": lambda t, f: (m := re.search(r"pas[oó] de \$\s?(\d{1,3}(?:\.\d{3})+) a \$\s?(\d{1,3}(?:\.\d{3})+)", t)) and
    {"rows": [{"label": "ANTES", "value": detect.num(m.group(1)), "text": "$" + m.group(1)}, {"label": "AHORA", "value": detect.num(m.group(2)), "text": "$" + m.group(2)}], "note": ""},
}
# Sin lista explícita en el archivo: demostración marcada como tal (nunca se presenta como dato de una nota).
DEMO = {"checklist": {"items": ["DNI", "Certificado de discapacidad", "Constancia de domicilio"], "title": "REQUISITOS"}}


def _bonus(name: str, d: dict) -> int:
    return {
        "score": 3 * bool(len(d.get("home") or "") >= 4 and len(d.get("away") or "") >= 4) + (d.get("a") != d.get("b")),
        "rank": 2 * (d.get("pos", 9) <= 3) + bool(d.get("label")),
        "route": 2 * bool(d.get("km")) + bool(d.get("kind")),
        "timeline": min(3, len(d.get("years") or [])),
        "weekdays": 2 * bool(d.get("range")),
        "phone": 2 * (d.get("number") not in ("911",)),
        "quote": 3 * bool(d.get("who")) - (len(d.get("text", "")) > 110),
        "delta": 2 * bool(re.search(r"[a-z]", d.get("label") or "")),
        "fraction": 2 * bool(re.search(r"[a-z]", d.get("label") or "")),
        "web": 2 * bool(d.get("url")),
        "distance": 2 * bool(d.get("to")),
    }.get(name, 0)


def corpus_examples(prod: Path) -> tuple[dict, collections.Counter, int]:
    texts = load_texts(prod) + meta_texts(prod)
    counts: collections.Counter = collections.Counter()
    best: dict[str, tuple[int, dict]] = {}
    for _cat, t in texts:
        f = detect.fold1(t)
        for name, fn in [*detect.DETECTORS, *EXTRA.items()]:
            d = fn(t, f)
            if not d:
                continue
            counts[name] += 1
            if not _clean(d):
                continue
            sc = _bonus(name, d)
            if name not in best or sc > best[name][0]:
                best[name] = (sc, d)
    return {k: v[1] for k, v in best.items()}, counts, len(texts)


def base_plan(badge: str, theme: dict, media: list[dict], scene: dict, seed: int = 7) -> dict:
    sc = dict(scene, id="s0", beat=0, **{"from": 0}, transition="cut", captions={"style": "none", "y": 1300, "align": "center"})
    plan = {"version": planner.VERSION, "fps": 30, "totalFrames": sc["dur"], "seed": seed, "kind": "du", "badge": badge.upper(),
            "accent": theme["accent"], "theme": theme, "title": "", "credit": "", "place": None, "voice": "", "music": None, "sfx": [],
            "media": media, "words": [], "scenes": [sc], "kinetic": []}
    plan["kinetic"] = planner.kinetic_events(plan["scenes"], [], False, planner.Rotor(seed), energy=float(theme["energy"]),
                                             urgent=theme.get("register") != "informativo")
    return plan


def existing_items() -> list[dict]:
    """Una escena real por componente ya usado (la más limpia: menos gráficos a la vez)."""
    found: dict[str, tuple[int, dict, dict, str]] = {}
    for d in sorted(PUBLIC_LAB.iterdir()):
        props = d / "after_props.json"
        if not props.is_file():
            continue
        plan = json.loads(props.read_text(encoding="utf-8"))
        for sc in plan["scenes"]:
            types = [g["type"] for g in sc["graphics"]]
            for t in set(types):
                key = t
                pinned = t != "map3d" or bool(next(g for g in sc["graphics"] if g["type"] == "map3d")["data"].get("pin"))
                at = min((int(g["data"].get("at", 0)) for g in sc["graphics"] if g["type"] == t), default=0)
                rank = (at > int(sc["dur"]) - 50, len(types), at)  # que el componente llegue a verse entero en el clip
                if pinned and (key not in found or rank < found[key][0]):
                    found[key] = (rank, sc, plan, d.name)
    items = []
    for t, (_n, sc, plan, case) in sorted(found.items()):
        if t in ("chips", "coins3d") and ("map3d" in found or "counter" in found):
            continue  # los rótulos anclados se ven junto al mapa
        keep = [g for g in sc["graphics"] if g["type"] == t or (t in ("map3d", "chips") and g["type"] in ("map3d", "chips")) or (t in ("counter", "coins3d") and g["type"] in ("counter", "coins3d"))]
        ids = {m["id"] for m in sc["media"]}
        dur = min(max(int(sc["dur"]), 105), 165)  # un clip de galería dura al menos 3,5 s
        scene = dict(sc, graphics=[dict(g, to=dur) for g in keep], dur=dur, fx=[dict(x, to=min(x["to"], dur)) for x in sc["fx"]])
        items.append({"type": t, "source": f"caso {case}", "plan": base_plan(NAMES.get(t, t), plan["theme"], [m for m in plan["media"] if m["id"] in ids], scene)})
    return items


def new_items(examples: dict) -> list[dict]:
    items = []
    for name in [*EXTRA, *(k for k, _ in detect.DETECTORS)]:
        d = examples.get(name) or DEMO.get(name)
        if not d:
            continue
        source = "archivo de noticias scrapeadas" if examples.get(name) else "demostración (sin ejemplo en el archivo)"
        if name in WEATHER:
            theme = style.theme_for("sociedad", "storm", "#FFC400" if name == "alertlevel" and d.get("level") == "amarilla" else None, False, True)
        else:
            theme = style.theme_for(SECTION_OF.get(name, "sociedad"), "neutral", None, False, False)
        if name in EXTRA:
            g = {"type": name, "from": 0, "to": 150, "data": dict(d, at=6)}
        else:
            g = planner.new_graphic(name, d, [], 0, 150)
            g["data"]["at"] = 6
        if name == "checklist":
            for i, it in enumerate(g["data"]["items"]):
                it["at"] = 18 + i * 14
        scene = {"layout": "glass", "dur": 150, "media": [], "fx": [{"type": "dust", "from": 0, "to": 150, "intensity": 1.0}],
                 "graphics": [g], "tone": "storm" if name in WEATHER else "neutral", "role": "body"}
        style.attach_icons([scene])
        items.append({"type": name, "source": source, "plan": base_plan(NAMES.get(name, name), theme, [], scene)})
    return items


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prod-data", default=r"C:\LVR\data", help="sólo lectura")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args(argv)
    from lab.motion.run import stage_emoji

    examples, counts, n = corpus_examples(Path(a.prod_data))
    items = existing_items() + new_items(examples)
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, index = [], []
    for i, it in enumerate(items, 1):
        stage_emoji(it["plan"])
        vid = f"{i:02d}-{it['type']}"
        if not a.only or re.search(a.only, vid):  # --only filtra el render; el índice siempre tiene todos
            jobs.append({"id": vid, "kind": "video", "compositionId": "MotionLabReel", "props": it["plan"], "assetPaths": {}, "out": str(OUT / f"{vid}.mp4")})
        index.append({"id": vid, "type": it["type"], "name": NAMES.get(it["type"], it["type"]), "rule": RULES.get(it["type"], ""),
                      "source": it["source"], "new": it["type"] in planner.NEW_COMPONENTS,
                      "corpus_notes": counts.get(it["type"]), "data": it["plan"]["scenes"][0]["graphics"][0]["data"] if it["plan"]["scenes"][0]["graphics"] else {}})
    (OUT / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    cov = {"notas_analizadas": n, "componentes_nuevos": [{"componente": k, "nombre": NAMES.get(k, k), "notas": counts.get(k, 0),
                                                          "pct": round(100 * counts.get(k, 0) / max(1, n), 2), "regla": RULES.get(k, "")}
                                                         for k, _ in detect.DETECTORS]}
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "gallery_coverage.json").write_text(json.dumps(cov, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(jobs)} clips; ejemplos nuevos: {sorted(examples)}")
    if a.render:
        res = OUT / "render_results.json"
        subprocess.run(["node", "scripts/render_compare.mjs", str(OUT / "jobs.json"), str(res)], cwd=ROOT / "remotion", check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
