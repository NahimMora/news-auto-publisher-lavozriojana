"""Comparativa local. Ejecutar desde la raíz del clon de QA."""
import json
import sys
import time
from pathlib import Path

import psutil

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[2]))
from utils import remotion_renderer as rr


def sample():
    info = rr._read_server_info() or {}
    if not info.get("pid"):
        return {}
    parent = psutil.Process(info["pid"])
    out = {}
    for proc in [parent, *parent.children(recursive=True)]:
        try:
            cpu = proc.cpu_times()
            out[proc.pid] = (cpu.user + cpu.system, proc.memory_info().rss)
        except psutil.NoSuchProcess:
            pass
    return out


if __name__ == "__main__":
    rows = []
    for index, layout in enumerate(["papel", "localidad", "bloque"] * 3):
        before = sample()
        started = time.perf_counter()
        image, _ = rr.render_still("AutomaticInstagramCardV2", {
            "titulo": "Una guía para recorrer los senderos de la sierra",
            "locality": "Chilecito", "seccion": "interior", "layout": layout,
            "deck": "Muestra de diseño con una ilustración ficticia.",
            "growth": True, "dateLabel": "EJEMPLO"},
            asset_paths={"assetFile": str(root / "montes.svg")}, scale=0.5)
        elapsed = time.perf_counter() - started
        after = sample()
        rows.append(dict(layout=layout, ms=round(elapsed*1000),
                         rssMiB=round(sum(v[1] for v in after.values())/2**20) if after else None,
                         cpuMs=round(1000*sum(v[0]-before.get(k,(0,))[0] for k,v in after.items())) if after else None))
        if index < 3:
            (root / (layout+".png")).write_bytes(image)
    (root / "bench.json").write_text(json.dumps(rows, indent=2) + "\n")
