"""Manifiesto técnico reproducible de cada caso (sin medios de terceros).

    python -m lab.motion.evidence

Por caso escribe ``docs/refactor/evidence/claude-motion-lab/<caso>/``:
``manifest.json`` (URL, commit, semilla, versiones, comandos, hashes de entrada,
de medios, de voz, de plan y de los MP4) y ``plan.json`` (el plan del motor).
Los MP4 y las fotos quedan fuera del repositorio público.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "lab" / "motion" / "out"
PUB = ROOT / "remotion" / "public" / "lab"
DEST = ROOT / "docs" / "refactor" / "evidence" / "claude-motion-lab"


def sha(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict | None:
    if not path.is_file():
        return None
    res = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate",
                          "-of", "json", str(path)], capture_output=True, text=True, check=False)
    try:
        info = json.loads(res.stdout or "{}")
    except json.JSONDecodeError:
        return None
    streams = info.get("streams") or []
    v = next((s for s in streams if s.get("width")), {})
    a = next((s for s in streams if s.get("sample_rate")), {})
    return {"seconds": round(float((info.get("format") or {}).get("duration") or 0), 2), "video": v.get("codec_name"),
            "size": f"{v.get('width')}x{v.get('height')}", "fps": v.get("r_frame_rate"), "audio": a.get("codec_name"),
            "sample_rate": a.get("sample_rate"), "bytes": path.stat().st_size, "sha256": sha(path)}


def versions() -> dict:
    pkg = json.loads((ROOT / "remotion" / "package.json").read_text(encoding="utf-8"))
    deps = pkg.get("dependencies") or {}
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False).stdout.strip()
    from lab.motion import planner

    return {"commit": git, "planner": planner.VERSION, "python": sys.version.split()[0],
            "remotion": deps.get("remotion"), "pixi.js": deps.get("pixi.js"), "three": deps.get("three")}


def main() -> int:
    ver = versions()
    holdout = json.loads((DEST / "holdout.json").read_text(encoding="utf-8")) if (DEST / "holdout.json").is_file() else {}
    held = {h["case"] for h in holdout.get("cases") or []}
    index = []
    for case_dir in sorted(p for p in OUT.iterdir() if p.is_dir() and (p / "after_plan.json").is_file()):
        case = case_dir.name
        inp = json.loads((PUB / case / "input.json").read_text(encoding="utf-8"))
        plan = json.loads((case_dir / "after_plan.json").read_text(encoding="utf-8"))
        flags = f"--kind {inp['kind']} --url {inp['url']}"
        manifest = {
            "case": case, "kind": inp["kind"], "url": inp["url"], "holdout": case in held,
            "note": {k: inp["note"].get(k) for k in ("title", "published_at", "section", "source_name") if k in inp["note"]},
            "seed": plan.get("seed"), "versions": ver,
            "commands": {"prepare+before+after": f"python -m lab.motion.run {flags} --before --after",
                         "plan_only": f"python -m lab.motion.run {flags} --plan-only"},
            "input_sha256": sha(PUB / case / "input.json"),
            "media": [{"file": p["file"], "origin": p.get("origin"), "sha256": p.get("sha256"), "size": f"{p.get('width')}x{p.get('height')}"}
                      for p in (inp.get("media") or {}).get("photos") or []],
            "voice": {k: inp["voice"].get(k) for k in ("model", "voice", "tempo", "seconds", "sha256")},
            "alignment": inp.get("alignment_method"),
            "plan_hash": plan["meta"]["plan_hash"],
            "plan_meta": {k: plan["meta"][k] for k in ("tone", "alert", "sensitive", "layouts", "caption_styles", "transitions", "scene_count", "components")},
            "before": probe(case_dir / "before.mp4"),
            "after": probe(case_dir / "after.mp4"),
            "after_render": json.loads((case_dir / "after_render.json").read_text(encoding="utf-8")) if (case_dir / "after_render.json").is_file() else None,
        }
        dest = DEST / case
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        (dest / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        index.append({"case": case, "holdout": case in held, "plan_hash": manifest["plan_hash"],
                      "after_sha256": (manifest["after"] or {}).get("sha256"), "before_sha256": (manifest["before"] or {}).get("sha256")})
    budget = OUT / "budget.json"
    if budget.is_file():
        b = json.loads(budget.read_text(encoding="utf-8"))
        (DEST / "budget.json").write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding="utf-8")
    (DEST / "index.json").write_text(json.dumps({"versions": ver, "cases": index}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(index)} casos → {DEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
