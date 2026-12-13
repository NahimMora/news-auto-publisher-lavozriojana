"""Compara PNG originales y fotogramas extraídos de cada MP4 por tiempo real."""
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
styles = """
*{box-sizing:border-box}body{margin:0;background:#edefef;color:#101e31;font-family:Arial;padding:44px 54px 34px}
header,section,footer{display:flex;align-items:center;justify-content:space-between}
header{border-top:9px solid #152134;padding-top:19px}
b{font-size:27px;letter-spacing:1.3px}em{color:#b53321;font-style:normal}
h1{font:700 68px/1.05 Georgia;margin:13px 0 26px;letter-spacing:-2px}
section{border-top:2px solid #8d999f;padding:16px 0 10px;font-weight:700;font-size:24px}
section span{color:#41566a;font-size:22px;font-weight:400}
.row{display:grid;grid-template-columns:126px repeat(4,1fr);gap:16px;margin-bottom:15px}
figure{margin:0}img{width:100%;display:block}small{display:block;font-size:20px;padding-top:6px;color:#384757}
aside{font-weight:bold;font-size:24px;line-height:1.2;border-top:5px solid;padding-top:12px}
aside small{font-weight:400;font-size:19px}aside.new{color:#007369}
.videos{display:grid;grid-template-columns:repeat(2,1fr);gap:26px;margin:10px 0 28px}
.videos div{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
h3{font-size:23px;margin:0 0 10px}.videos small{font-size:17px}
footer{font-size:20px;border-top:2px solid #101e31;padding-top:14px}
"""


def frame(name, at):
    if at is None:
        return here/f"cover{name[-1]}.png"
    target = tmp/f"{name}-{at}.png"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(at),"-i",str(here/f"{name}.mp4"),
                    "-frames:v","1",str(target)],check=True)
    return target


def tile(file, label):
    return f'<figure><img src="{file.as_uri()}"><small>{label}</small></figure>'


html = f"""<!doctype html><meta charset="utf-8"><style>{styles}</style>
<header><b>LA VOZ RIOJANA &nbsp; / &nbsp; INSTAGRAM</b><b><em>SIMULACIÓN</em> &nbsp; 13 DIC 2026</b></header>
<h1>Ocho noticias, seis diseños y cuatro videos</h1>"""
for label, cases in [("01 &nbsp; Cambios de composición",[1,9,8,20]),("02 &nbsp; Territorio, causa judicial, economía y trámites",[11,2,7,3])]:
    html += f"<section>{label}<span>Placas 4:5 &nbsp; / &nbsp; 1080 × 1350</span></section>"
    for version, mark in [("A","Antes"), ("B","Ahora")]:
        info = json.loads((here/f"cards-{version}.json").read_text("utf8"))
        css = "new" if version == "B" else ""
        html += f'<div class="row"><aside class="{css}">{mark}</aside>'
        for i in cases:
            family = info[str(i)]["edition"]["family"].capitalize()
            html += tile(here/f"{version}{i}.png",f"{i:02} &nbsp; {family}")
        html += "</div>"

with TemporaryDirectory() as folder, sync_playwright() as pw:
    tmp = Path(folder)
    html += '<section>03 &nbsp; Reels y resumen del día<span>Video 9:16 &nbsp; / &nbsp; 540 × 960</span></section><article class="videos">'
    for name, label in zip(["reel0","reel1","reel2","edicion"],["Taller de lectura","Senda en Chilecito","Tango en la plaza","Resumen"]):
        length = float(json.loads((here/f"{name}.json").read_text())["streams"][0]["duration"])
        html += f'<main><h3>{label} · {length:.1f} s</h3><div>'
        for instant in ([2,13,24,31] if name == "edicion" else [None,2,6,9]):
            html += tile(frame(name,instant),f"00:{instant:02}" if instant else "Portada")
        html += "</div></main>"
    html += "</article><footer>Selección automática con el mismo material por columna · Ilustraciones propias y voz sintética local<span>QA editorial &nbsp; / &nbsp; Sin publicación</span></footer>"
    path = tmp/"index.html"
    path.write_text(html,encoding="utf8")
    browser = pw.chromium.launch(executable_path=str(Path(os.environ["ProgramFiles"])/"Google/Chrome/Application/chrome.exe"))
    page = browser.new_page(viewport={"width":1760,"height":800},device_scale_factor=2)
    page.goto(path.as_uri())
    assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)") and page.locator("img").count()==32
    page.screenshot(path=str(here/"comparacion.jpg"),type="jpeg",quality=95,full_page=True)
    browser.close()
