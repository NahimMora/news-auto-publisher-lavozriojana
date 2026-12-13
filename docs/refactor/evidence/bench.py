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
    cold = "--cold" in sys.argv
    render = rr._render_still_via_subprocess if cold else rr.render_still
    rows = []
    for index, layout in enumerate(["papel", "localidad", "bloque"] * (1 if cold else 3)):
        before = {} if cold else sample()
        started = time.perf_counter()
        image, _ = render("AutomaticInstagramCardV2", {
            "titulo": "Una guía para recorrer los senderos de la sierra",
            "locality": "Chilecito", "seccion": "interior", "layout": layout,
            "deck": "Muestra de diseño con una ilustración ficticia.",
            "growth": True, "dateLabel": "EJEMPLO"},
            asset_paths={"assetFile": str(root / "montes.svg")}, scale=0.5)
        elapsed = time.perf_counter() - started
        after = {} if cold else sample()
        rows.append(dict(layout=layout, ms=round(elapsed*1000),
                         rssMiB=round(sum(v[1] for v in after.values())/2**20) if after else None,
                         cpuMs=round(1000*sum(v[0]-before.get(k,(0,))[0] for k,v in after.items())) if after else None))
        if cold:
            import io
            from PIL import Image
            with Image.open(io.BytesIO(image)) as new, Image.open(root / (layout+".png")) as old:
                assert new.size == old.size == (540, 675)
                a, b = new.convert("RGB").tobytes(), old.convert("RGB").tobytes()
                rows[-1]["meanAbsRGB"] = round(sum(abs(x-y) for x,y in zip(a,b))/len(a), 4)
            (root / (layout + "-cold.png")).write_bytes(image)
            rows[-1]["sameBytes"] = image == (root / (layout+".png")).read_bytes()
        elif index < 3:
            (root / (layout+".png")).write_bytes(image)
    (root / ("cold.json" if cold else "bench.json")).write_text(json.dumps(rows, indent=2) + "\n")
