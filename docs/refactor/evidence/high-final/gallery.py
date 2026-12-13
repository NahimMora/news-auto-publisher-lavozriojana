"""QA de Remotion con ilustraciones geométricas sintéticas, sin publicación."""
import json
import sys
import tempfile
import time
from pathlib import Path
from dotenv import load_dotenv

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[3]))
load_dotenv(dotenv_path=here/"none")
from utils.edition import choose
from utils import remotion_renderer as rr

cases=[
 ("agenda","9 a 13","El jueves abre la inscripción al taller","Llevá el documento al centro barrial."),
 ("cifra","18 de 24","La biblioteca recuperó seis salas menos de las previstas","Balance ficticio al cierre del mes."),
 ("documento","El acto se posterga","La escuela cambió la fecha del encuentro","Comunicado de ejemplo del centro."),
 ("cultura","","Vuelve la feria del libro","Poesía y teatro en la plaza."),
 ("registro","","La causa sigue en investigación","El informe preliminar no identifica responsables."),
 ("territorio","Chilecito","Habilitan una senda al pie del cerro","Recorrido guiado con reserva previa."),
 ("agenda","Sábado","Cómo retirar la tarjeta del colectivo sin hacer dos viajes","Pedí turno y llevá una constancia."),
 ("cifra","3 días","El corte afecta al sector norte","Hay dos puntos para retirar agua."),
 ("documento","No habrá atención","El municipio reprogramó los turnos","Aviso ficticio del área de salud."),
 ("cultura","","Una noche de tango","Dos voces en el teatro."),
 ("registro","","Rectificación del horario del operativo de vacunación en el oeste","La atención termina al mediodía. El dato anterior quedó sin efecto."),
 ("territorio","La Rioja","Una nueva línea une dos barrios","La prueba empieza el lunes a las 8."),
]


def art(i):
    palette=["#ffc171","#d65b3e","#243254","#fae7c5"] if i<6 else ["#70ced6","#22567c","#163332","#f7b457"]
    a,b,c,d=palette
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 900">
    <rect width="900" height="900" fill="{a}"/><circle cx="{240+i*31}" cy="320" r="184" fill="{d}"/>
    <path d="M0 410L300 240L740 490L900 300V900H0" fill="{b}"/>
    <path d="M0 540L440 430L700 545L900 480V900H0" fill="{c}"/>
    <path d="M600 490Q200 530 430 600T180 900H470Q830 680 550 610T600 490" fill="{d}"/></svg>"""


def sample(i,folder):
    family,value,title,deck=cases[i]
    label=["SERVICIO","DATOS","FUENTES","CULTURA","ACTUALIZACIÓN","INTERIOR"][i%6]
    asset=family in ("territorio","cultura")
    path=folder/f"art{i}.svg"
    path.write_text(art(i),encoding="utf8")
    rights=dict(credit="ILUSTRACIÓN PROPIA   /   EJEMPLO",license="propia",evidence="gallery.py",scope=["ig"],
                expires="2099-01-01T00:00:00Z",origin="QA",status="verified")
    spec=dict(family=family,label=label,value=value,deck=deck,source="SIMULACIÓN   /   LA VOZ RIOJANA",
              evidence=value,rights=rights,factId=str(i))
    article=dict(edition=spec,titulo=title,import_id=f"demo:{i}",revision=1)
    args=choose(article,"asset" if asset else "")
    return args,{"assetFile":str(path)} if asset else {},label


if __name__=="__main__":
    rows=[]
    html=['<meta charset="utf-8"><title>V2 y V3 · muestras sintéticas</title><style>body{font:18px system-ui;background:#eee}img{max-width:48%;vertical-align:top}</style>']
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(len(cases)):
            args,assets,label=sample(i,Path(tmp))
            html.append(f"<h2>{i+1} · V2 / {args['templateId']}</h2>")
            for tag in ("v2","v3"):
                props=dict(titulo=args["titulo"],deck=args["deck"],seccion=label,growth=True,dateLabel="EJEMPLO")
                if tag=="v3":props.update(args)
                start=time.perf_counter()
                image,_=rr.render_still("AutomaticInstagramCardV2",props,asset_paths=assets,scale=1)
                elapsed=round((time.perf_counter()-start)*1000)
                name=f"{tag}-{i}.png"
                (here/name).write_bytes(image)
                rows.append(dict(case=i,variant=tag,ms=elapsed,file=name,template=args["templateId"] if tag=="v3" else "v2"))
                print(i,tag,elapsed,flush=True)
            for size in ([320,360,480] if i in (0,3,10) else [360]):
                html.append("".join(f'<img width="{size}" src="{tag}-{i}.png" alt="{tag} {cases[i][2]}">' for tag in ("v2","v3"))+"<br>")
    (here/"gallery.html").write_text("\n".join(html),encoding="utf8")
    (here/"gallery.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")
