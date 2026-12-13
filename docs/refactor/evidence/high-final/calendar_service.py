"""Cómputo propio sobre las nueve fechas fijas del art. 1, sin distribuir."""
from datetime import date
import json

SOURCE = "https://www.argentina.gob.ar/normativa/nacional/ley-27399-281835/texto"
FIXED = [(1,1),(3,24),(4,2),(5,1),(5,25),(6,20),(7,9),(12,8),(12,25)]


def compute(year, pairs=FIXED):
    days = sorted({date(year,m,d) for m,d in pairs})
    if len(days)!=9 or set(pairs)!=set(FIXED):
        raise ValueError("Verificar el inventario antes de calcular")
    return {"period":year,"n":len(days),"weekday":sum(d.weekday()<5 for d in days),
            "dates":[dict(day=d.isoformat(),iso=d.isoweekday()) for d in days]}


def draft():
    result = compute(2027)
    n=result["weekday"]
    return {"title":f"Agenda 2027 en La Rioja. Qué fechas fijas caen de lunes a viernes",
            "excerpt":f"De nueve fechas nacionales de día y mes fijos, {n} coinciden con días de semana.",
            "contentHtml":f"<p>Para planificar un trámite en La Rioja, hay {n} fechas fijas entre lunes y viernes en 2027.</p>"
                "<p>Antes de viajar desde el interior, consultá al organismo si atiende y si conserva los turnos. "
                "Este cálculo no determina qué oficinas abrirán.</p>",
            "categorySlug":"sociedad","storyKey":"event:agenda:2027","status":"draft",
            "sourceUrl":SOURCE,"sourceName":"Argentina.gob.ar",
            "sources":[{"url":SOURCE,"name":"Argentina.gob.ar","type":"DOCUMENTO"}],
            "metadata":{"externalId":"lvr:agenda:2027","editorialV1":{
                "kind":"data","origin":"analysis","contribution":"Clasificación propia por día de semana para planificar trámites",
                "accessedAt":"2026-12-13T00:00:00-03:00","dataset":"Ley 27399, texto original, art. 1",
                "method":"Deduplicación de fechas con mes y día fijos. Día ISO de 1 a 5 en el calendario 2027.",
                "unit":"fechas","numerator":n,"denominator":9,
                "limits":"Excluye Carnaval, Viernes Santo, trasladables, puentes y asuetos locales. Verificar cambios y atención efectiva."}}}


if __name__=="__main__":
    print(json.dumps(compute(2027),indent=2))
