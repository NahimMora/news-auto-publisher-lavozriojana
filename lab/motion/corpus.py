"""Minería de patrones sobre las noticias ya scrapeadas (sólo lectura, sin IA).

    python -m lab.motion.corpus [--prod-data C:\\LVR\\data]

Cuenta, por categoría, qué tipos de dato aparecen en títulos, bajadas y
resúmenes del archivo editorial (SQLite en modo ``ro``) y de la cola de Meta.
De esas frecuencias sale la lista priorizada de componentes del laboratorio.
Escribe sólo agregados (conteos), nunca textos de terceros.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sqlite3
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "docs" / "refactor" / "evidence" / "claude-motion-lab"


def fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


NUM = r"(\d{1,3}(?:[.,]\d{3})*(?:,\d+)?|\d+|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)"

# Patrón → (regex sobre texto sin acentos, componente propuesto)
PATTERNS: dict[str, tuple[str, str]] = {
    "franja_horaria": (r"\bde\s+\d{1,2}(?:[:.]\d{2})?\s*(?:a|hasta)\s+\d{1,2}(?:[:.]\d{2})?\s*(?:h|hs|horas)?\b", "Reloj con franja (de X a Y)"),
    "hora_puntual": (r"\b(?:a las|desde las|hasta las)\s+\d{1,2}(?:[:.]\d{2})?\s*(?:h|hs|horas)?\b", "Reloj con hora"),
    "dia_semana": (r"\b(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)\b", "Calendario / día"),
    "fecha_dia_mes": (r"\b\d{1,2}\s+de\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b", "Calendario con fecha"),
    "monto_pesos": (r"\$\s?\d|\b\d[\d.,]*\s*(?:mil|millones)?\s*(?:de\s+)?pesos\b", "Etiqueta de precio / monto"),
    "porcentaje": (r"\b\d+(?:,\d+)?\s*(?:%|por\s*ciento)", "Anillo de porcentaje"),
    "aumento": (r"\b(?:aument\w*|suba|subio|subieron|incremento|encarec\w*)\b", "Flecha de variación (sube)"),
    "baja": (r"\b(?:baja|bajo|bajaron|descens\w*|reduc\w*|abarat\w*)\b", "Flecha de variación (baja)"),
    "temperatura": (r"\b\d{1,2}\s*(?:°|grados)", "Termómetro"),
    "alerta_clima": (r"\balerta\s+(?:amarilla|naranja|roja)\b|\btormenta|\bgranizo|\bzonda\b|\bviento", "Nube/alerta animada"),
    "lluvia": (r"\blluvia|\bprecipitac", "Nube con lluvia"),
    "calor": (r"\bcalor\b|\bola de calor|\btemperaturas? (?:maxima|alta)", "Sol / calor"),
    "detenido": (r"\bdetenid\w*|\baprehendid\w*|\barrest\w*|\bcapturad\w*", "Esposas (detención)"),
    "demorado": (r"\bdemorad\w*", "Demora (distinto de detención)"),
    "allanamiento": (r"\ballanamient\w*|\bsecuestr\w*", "Allanamiento / secuestro de elementos"),
    "robo": (r"\brob\w*|\bhurt\w*|\bsustraj\w*", "Robo"),
    "choque": (r"\bchoque|\bcolision|\bsiniestro vial|\bvuelco|\baccidente", "Choque / siniestro vial"),
    "moto": (r"\bmoto\w*", "Moto"),
    "heridos": (r"\b" + NUM + r"\s+(?:personas?\s+)?(?:herid\w*|lesionad\w*)", "Contador de personas (heridos)"),
    "fallecidos": (r"\bfallec\w*|\bmuri\w*|\bmuert\w*", "Sobrio: luto (sin emoji)"),
    "incendio": (r"\bincendi\w*|\bfuego\b|\bbomberos", "Bomberos / incendio"),
    "edad": (r"\b\d{1,2}\s+anos\b", "Edad (regla editorial: no destacar)"),
    "cantidad_personas": (r"\b" + NUM + r"\s+(?:personas|vecinos|familias|alumnos|estudiantes|docentes|pacientes|chicos|ninos)\b", "Contador de personas"),
    "cantidad_chica": (r"\b(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|[2-9]|1[0-2])\s+(?:nuevos?|nuevas?)?\s*(?:centros|puntos|escuelas|barrios|obras|calles|rutas|camiones|lugares|sedes)\b", "Íconos que caen (cantidad)"),
    "ruta": (r"\bruta\s+(?:nacional|provincial)?\s*(?:n[°º.]?\s*)?\d+", "Cartel de ruta"),
    "corte_servicio": (r"\bcorte de (?:luz|agua|energia|suministro)|\bsin (?:luz|agua)\b|\bcorte programado", "Servicio cortado (luz/agua)"),
    "salud": (r"\bdengue|\bvacun\w*|\bhospital|\bmosquito|\bcasos\b", "Salud (cruz, jeringa, mosquito)"),
    "educacion": (r"\bescuela|\bclases|\bdocentes|\balumnos|\bcolegio|\buniversidad", "Escuela"),
    "tramite": (r"\binscripci\w*|\bturnos?\b|\brequisitos|\btramite|\bdocumentacion|\bdni\b", "Pasos / checklist de trámite"),
    "pago_beneficio": (r"\bcronograma de pagos?|\bcobr\w*|\bbono\b|\bhaberes|\baguinaldo|\bjubilad\w*", "Cronograma de pagos"),
    "evento_cultural": (r"\bfestival|\bshow\b|\bconcierto|\bmuestra\b|\bobra de teatro|\bentradas", "Entrada / afiche de evento"),
    "llamado_telefono": (r"\b(?:911|107|100|0800[\d-]*)\b|\bwhatsapp\b|\bllamar al\b", "Teléfono / contacto"),
    "obra_publica": (r"\bobras?\b|\bpavimentac\w*|\bilumin\w*|\bcordon cuneta", "Obra pública"),
}


def load_texts(prod: Path) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    db = prod / "derived" / "editorial_context.sqlite3"
    if db.is_file():
        con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        for cat, t, e, s in con.execute("select category, title, excerpt, content_summary from archive_articles"):
            out.append((cat or "?", " ".join(x for x in (t, e, s) if x)))
        con.close()
    meta = prod / "noticias_meta.json"
    if meta.is_file():
        d = json.loads(meta.read_text(encoding="utf-8"))
        for it in d if isinstance(d, list) else d.values():
            if isinstance(it, dict):
                out.append((it.get("seccion") or "?", f"{it.get('titulo', '')} {it.get('excerpt', '')}"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prod-data", default=r"C:\LVR\data")
    a = ap.parse_args()
    texts = load_texts(Path(a.prod_data))
    rx = {k: re.compile(v[0]) for k, v in PATTERNS.items()}
    total = collections.Counter()
    by_cat: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    cats = collections.Counter()
    hours = collections.Counter()
    hour_rx = re.compile(r"\bde\s+(\d{1,2})(?:[:.]\d{2})?\s*(?:a|hasta)\s+(\d{1,2})(?:[:.]\d{2})?")
    for cat, txt in texts:
        t = fold(txt)
        cats[cat] += 1
        for k, r in rx.items():
            if r.search(t):
                total[k] += 1
                by_cat[cat][k] += 1
        for m in hour_rx.finditer(t):
            h0, h1 = int(m.group(1)), int(m.group(2))
            if 0 <= h0 < h1 <= 24:
                hours[f"{h0}-{h1}"] += 1
    n = len(texts)
    rows = [{"patron": k, "componente": PATTERNS[k][1], "notas": c, "pct": round(100 * c / n, 1),
             "top_categorias": [x for x, _ in sorted(((cc, by_cat[cc][k]) for cc in by_cat), key=lambda z: -z[1])[:3] if by_cat[x][k]]}
            for k, c in total.most_common()]
    report = {"notas_analizadas": n, "categorias": dict(cats.most_common()), "patrones": rows, "franjas_horarias_mas_comunes": hours.most_common(12)}
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "corpus_patterns.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = ["# Patrones en las noticias scrapeadas", "", f"{n} notas (archivo editorial + cola de Meta), sólo conteos.", "",
             "| Patrón | Notas | % | Categorías donde más aparece | Componente propuesto |", "|---|---:|---:|---|---|"]
    lines += [f"| {r['patron']} | {r['notas']} | {r['pct']} | {', '.join(r['top_categorias'])} | {r['componente']} |" for r in rows]
    lines += ["", "Franjas horarias más frecuentes: " + ", ".join(f"{h} h ({c})" for h, c in hours.most_common(12))]
    (DEST / "corpus_patterns.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for r in rows:
        print(f"{r['notas']:6d} {r['pct']:5.1f}%  {r['patron']:20s} {', '.join(r['top_categorias'])}")
    print("franjas:", hours.most_common(12))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
