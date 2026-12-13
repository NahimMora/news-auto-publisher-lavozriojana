"""Reconstrucción local de las solicitudes, huellas y costos. Nunca accede a la red."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
rows = json.loads((here/"gemini.json").read_text("utf8"))
cases = json.loads((here/"prompts.json").read_text("utf8"))
assert len(rows) == len({r["id"] for r in rows}) == sum(map(len,cases.values())) == 296
totals = {}
for r in rows:
    band, key = r["id"].split("-",1)
    task = cases[band][key]
    sysmsg, user = task["messages"]
    payload = {
        "systemInstruction":{"parts":[{"text":sysmsg["content"]}]},
        "contents":[{"role":"user","parts":[{"text":user["content"]}]}],
        "generationConfig":{"temperature":task["temperature"],"maxOutputTokens":task["max_tokens"],
                            "responseMimeType":"application/json","thinkingConfig":{"thinkingLevel":"minimal"}},
    }
    raw = json.dumps(payload,ensure_ascii=False).encode()
    assert hashlib.sha256(raw).hexdigest()==r["sha256"]
    assert r["model"]=="gemini-3.1-flash-lite" and r["finish"]=="STOP"
    usage = r["usage"]
    inputs = usage["promptTokenCount"]
    outputs = usage["totalTokenCount"]-inputs
    assert inputs+6*outputs == r["units"] <= r["reserve"] == len(raw)+1024+6*(task["max_tokens"]+512)
    group = totals.setdefault(band,dict(calls=0,inputs=0,outputs=0,units=0))
    for k, amount in zip(group,[1,inputs,outputs,r["units"]]):
        group[k]+=amount
for k,group in totals.items():
    group["usd"]=group["units"]/4_000_000
total = sum(group["units"] for group in totals.values())/4_000_000
assert total<=.50
for p, q in [("A","B"),("E","F")]:
    assert cases[p].keys()==cases[q].keys()
    for key in cases[p]:
        for param in ("temperature","max_tokens"):
            assert cases[p][key][param]==cases[q][key][param]
print(json.dumps(dict(groups=totals,usd=total),indent=2))
