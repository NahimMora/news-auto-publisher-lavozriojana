"""Piloto HIGH sin red ni persistencia. Datos sintéticos por estación y día."""
from datetime import date, timedelta
from math import isfinite


def resumen(rows, station, start, days):
    if days <= 0:
        raise ValueError("Período inválido")
    series = {start + timedelta(days=n): set() for n in range(days)}
    for key, day, value in rows:
        if key != station or day not in series or value is None:
            continue
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError("Medición inválida")
        series[day].add(value)
    values = [next(iter(v)) for v in series.values() if len(v) == 1]
    return {"validos": len(values), "esperados": days,
            "conflictos": sum(len(v) > 1 for v in series.values()),
            "media_maximas_c": sum(values) / days if len(values) == days else None}


if __name__ == "__main__":
    a, b = date(2026, 12, 1), date(2026, 12, 2)
    base = [("A", a, 33), ("A", a, 33), ("B", b, 20)]
    assert resumen(base, "A", a, 2) == dict(validos=1, esperados=2, conflictos=0, media_maximas_c=None)
    assert resumen(base + [("A", b, 31)], "A", a, 2)["media_maximas_c"] == 32
    conflict = resumen(base + [("A", a, 30)], "A", a, 2)
    assert conflict["conflictos"] == 1 and conflict["media_maximas_c"] is None
    print("Tres escenarios sintéticos verificados")
