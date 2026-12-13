"""Render local. Generar las tres voces con voice.ps1 en un directorio privado."""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from art import art
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[4]))
from dotenv import load_dotenv
load_dotenv(dotenv_path=here/"none")
from utils.visual_v2_props import reel_props_v2
from utils.remotion_renderer import render_still

qa=Path(sys.argv[1])
project=here.parents[4]/"remotion"
os.environ["EDITORIAL_DESIGN_V3"]="true"
stories=json.loads((here.parent/"stories.json").read_text("utf8"))
notes=[["Jueves","Centro barrial","De 9 a 13","Llevá tu documento"],
       ["Chilecito","Recorrido guiado","Reserva previa","Sin fecha confirmada"],
       ["Tango","Sábado","Clase abierta","Sin pareja previa"]]
indexes=[[0,9,15,18],[0,10,14,16],[0,8,12,20]]
rights=dict(credit="QA",license="prueba local",evidence="voice.ps1",scope=["ig"],expires="2099-01-01T00:00:00Z",origin="QA",status="verified")


def run(comp,props,name):
    if len(sys.argv)>2 and name not in sys.argv[2:]:
        return
    config=folder/"input.json"
    config.write_text(json.dumps(props),encoding="utf8")
    with (qa/(name+".log")).open("w",encoding="utf8") as log:
        subprocess.run([shutil.which("npx.cmd"),"--no-install","remotion","render","src/index.ts",comp,
                        str(qa/(name+".mp4")),"--props="+str(config),"--scale=0.5","--concurrency=2",
                        "--overwrite"],cwd=project,check=True,timeout=480,stdout=log,stderr=subprocess.STDOUT)
    out=here/(name+".mp4")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(qa/(name+".mp4")),"-af",
                    "loudnorm=I=-14:TP=-2:LRA=8","-c:v","copy","-c:a","aac","-ar","48000",str(out)],check=True)
    data=subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=codec_name,width,height,duration,nb_frames","-of","json",str(out)])
    (here/(name+".json")).write_bytes(data)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(out),"-vf",
        "fps=1/3,scale=180:320,tile="+("5x3" if name=="edicion" else "4x1"),"-frames:v","1",str(qa/(name+".jpg"))],check=True)
    print(name,flush=True)


with tempfile.TemporaryDirectory(dir=project/"public") as work:
    folder=Path(work)
    start=0
    vs=[]
    parts=[]
    captions=[]
    for i,story in enumerate(stories):
        voice=qa/f"{i}.wav"
        with wave.open(str(voice)) as wav:
            duration=math.ceil(wav.getnframes()*30/wav.getframerate())
        shutil.copyfile(voice,folder/voice.name)
        wavfile=folder.name+"/"+voice.name
        vs.append(dict(file=wavfile,durationInFrames=duration,**{"from":start}))
        cues=[{"from":round(int(t)*.03*16000/wav.getframerate()),"text":text} for t,text in (
            line.split("\t") for line in (qa/f"{i}.tsv").read_text("utf8").splitlines())]
        scenes=[dict(kind=story["kind"] if j==0 else "paso" if i==0 else "estado",value=text,
                 factId=str(j),**{"from":cues[indexes[i][j]]["from"] if j else 0}) for j,text in enumerate(notes[i])]
        file=folder/f"scene{i}.svg"
        file.write_text(art(i),encoding="utf8")
        asset=folder.name+"/"+file.name
        plan=dict(credit="SIMULACIÓN · VOZ SINTÉTICA LOCAL",voice=wavfile,cues=cues,scenes=scenes)
        item=dict(titulo=story["title"],seccion="cultura" if i==2 else "interior",rights=rights,
                  voice_rights=rights,narrative=plan,facts={str(j):[x] for j,x in enumerate(notes[i])})
        props=reel_props_v2(item,duration_frames=duration,asset_type="image",asset_file=asset,asset_size=(900,900))
        if len(sys.argv)==2:
            cover={**props,"assetFile":"","credit":plan["credit"]}
            del cover["narrative"]
            png,_=render_still("ReelCoverV2",cover,asset_paths={"assetFile":str(file)},scale=.5)
            (here/f"cover{i}.png").write_bytes(png)
        run("EditorialReelV2",props,f"reel{i}")
        for k in range(0,len(cues),3):
            group=cues[k:k+3]
            captions.append(dict(story=i,text=" ".join(c["text"] for c in group),
                words=[{"text":c["text"],"from":c["from"]+start,"key":j==1} for j,c in enumerate(group)],
                **{"from":start+group[0]["from"],"to":start+(cues[k+3]["from"] if k+3<len(cues) else duration)}))
        shots=[]
        for j,s in enumerate(scenes):
            stop=scenes[j+1]["from"] if j<3 else duration
            use=j==0 and i<2 or j==1 and i==1
            media=dict(id=f"{i}-{j}",note="Ejemplo",type="image",file=asset if j==0 else asset,
                       width=900,height=900,focusX=.5,focusY=.5,label="Ilustración",durationMs=0,sourceInFrames=0)
            shots.append(dict(kind="image" if use else "type",mode="full" if use else "type",
                media=media if use else None,framing="wide",durationInFrames=stop-s["from"],
                move=dict(s0=1,s1=1.08,x0=0,x1=0,y0=0,y1=0,r0=0,r1=0),**{"from":s["from"]}))
        parts.append(dict(index=i,ids=[str(i)],seccion="sociedad",tipo="local",lead=i==0,headline=story["title"],
            strip=story["title"],keyword="",tag=story["label"],lugar="",sensible=False,durationInFrames=duration,
            compactAt=99,shots=shots,wipe="slash",inserts=[dict(kind="data",text=s["value"],value="",
            at=s["from"],until=shots[j]["from"]+shots[j]["durationInFrames"]) for j,s in enumerate(scenes) if j>0],
            **{"from":start}))
        start+=duration
    params=dict(version="5",fps=30,totalFrames=start+65,edition=dict(brand="La Voz Riojana",kicker="Resumen local",
        region="La Rioja",dateLabel="EJEMPLO",count=3,handle="@lavozriojana.ok",testBanner="SIMULACIÓN · VOZ LOCAL"),
        opening=dict(style="headline",brandFrames=42,kicker="Resumen local",region="La Rioja",dateLabel="EJEMPLO",
        count=3,teasers=[],places=[]),stories=parts,voices=vs,captions=captions,music=None,sfx=[],
        outro=dict(durationInFrames=65,cta="Más en la web",site="lavozriojana.com",lines=[],tiles=[],voice=None,**{"from":start}))
    run("NightlyNewscastV5",params,"edicion")
