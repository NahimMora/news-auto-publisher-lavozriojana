"""Piloto HIGH sin red ni persistencia. Datos sintéticos por estación y día."""
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from utils.weather_pilot import resumen

if __name__ == "__main__":
    a, b = date(2026, 12, 1), date(2026, 12, 2)
    base = [("A", a, 33), ("A", a, 33), ("B", b, 20)]
    assert resumen(base, "A", a, 2) == dict(validos=1, esperados=2, conflictos=0, media_maximas_c=None)
    assert resumen(base + [("A", b, 31)], "A", a, 2)["media_maximas_c"] == 32
    conflict = resumen(base + [("A", a, 30)], "A", a, 2)
    assert conflict["conflictos"] == 1 and conflict["media_maximas_c"] is None
    print("Tres escenarios sintéticos verificados")
