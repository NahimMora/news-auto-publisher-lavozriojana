"""M0. Solo lectura local de agregados. Usar copia autorizada del estado privado."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from utils import growth_measurement as gm

data = Path(sys.argv[1])


def read(name, *_):
    return json.loads((data / name).read_text(encoding="utf-8-sig"))


gm._load = read
known = {item["media_id"] for item in gm.load_inventory()}
insights = read("ig_media_insights.json")["media"]
start, stop = 1794452400, 1797044400
jobs = read("format_reels.json")["items"]
ids = {str(x["ig_id"]): x["at"] for x in jobs.values()
       if x.get("ig_id") and start <= x.get("at", 0) < stop}
print("IG formato confirmados, fuera del inventario, con insights:",
      len(ids), len(ids.keys() - known), len(ids.keys() & insights.keys()))
for lo, hi in [(24, 30), (168, 192)]:
    print("Elegibles adicionales por marca previa al envío", lo,
          sum(ids[i] + hi * 3600 <= stop for i in ids.keys() - known))
renders = [x["growth_render"] for x in read("ig_posted.json")["posted"].values()
           if isinstance(x, dict) and x.get("growth_render") and start <= x.get("posted_at", 0) < stop]
print("Renders, con variante T02:", len(renders), sum("t02_layout" in x for x in renders))
