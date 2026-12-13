"""Compara las plantillas locales con el mismo material sintético."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from utils.remotion_renderer import render_still
from utils.visual_v2_props import reel_props_v2


if __name__ == "__main__":
    title = "Una guía para recorrer los senderos de la sierra"
    item = {"titulo":title,"seccion":"interior","locality":"Chilecito",
            "reel_deck":"Muestra de diseño con una ilustración ficticia.","reel_credit":"ILUSTRACIÓN DE PRUEBA"}
    props = reel_props_v2(item,duration_frames=120,asset_type="image",asset_file="",asset_size=(1200,800))
    for template,values in [("ReelCoverV2",props),("PremiumSlide",
            {"slideType":"cover","template":"lvr_cronica","title":title,"locality":"Chilecito",
             "section":"interior","highlightTerms":["senderos"],"assetOrientation":"landscape"})]:
        png, _ = render_still(template,values,asset_paths={"assetFile":str(here/"montes.svg")},scale=0.5)
        (here/(template+".png")).write_bytes(png)
    project = here.parents[2]/"remotion"
    with tempfile.TemporaryDirectory(dir=project/"public") as work:
        folder = Path(work)
        shutil.copyfile(here/"montes.svg",folder/"montes.svg")
        props["assetFile"] = folder.name+"/montes.svg"
        config = folder/"input.json"
        config.write_text(json.dumps(props),encoding="utf8")
        dest = here/"reel-qa.mp4"
        started = time.monotonic()
        subprocess.run([shutil.which("npx.cmd" if os.name=="nt" else "npx"),"--no-install","remotion",
                        "render","src/index.ts","EditorialReelV2",str(dest),"--props="+str(config),
                        "--scale=0.5","--concurrency=2","--muted"],cwd=project,check=True,timeout=300)
        print("Segundos",round(time.monotonic()-started,2))
        subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,duration,nb_frames",
                        "-of","json",str(dest)],check=True)
