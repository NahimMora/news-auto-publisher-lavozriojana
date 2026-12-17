"""Laboratorio audiovisual: una nota real → ANTES (motor vigente) y DESPUÉS (motor nuevo).

    venv\\Scripts\\python.exe -m lab.motion.run --url https://lavozriojana.com/noticias/<slug> --kind um|du [--before] [--after]

1. ``prepare``  insumo normalizado con el código de producción (guion, voz, medios).
2. ``before``   Reel de formato de producción (``FormatReel``) con ese insumo, sin tocarlo.
3. ``plan``     plan audiovisual automático (``lab/motion/planner.py``), determinista.
4. ``after``    render del plan con el motor nuevo (``MotionLabReel``: Remotion + PixiJS + Three.js).

No publica, no escribe en ``data/`` productivo (estado aislado en ``lab/motion/out/state``) y
toda llamada facturable pasa por ``lab/motion/budget.py``.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "lab" / "motion" / "out"


def _isolate(env_file: Path | None) -> None:
    state = OUT / "state"
    for name in ("DATA", "LOGS", "OUTPUT", "FOTOS"):
        path = state / name.lower()
        path.mkdir(parents=True, exist_ok=True)
        os.environ[f"LVR_{name}_DIR"] = str(path)
    if env_file and env_file.is_file():
        from dotenv import load_dotenv

        load_dotenv(env_file, override=False)  # sólo la clave de Gemini y modelos; nunca se imprime
    for name in [k for k in os.environ if k.startswith(("FB_", "IG_", "META_", "R2_", "WEBAPP_", "WHATSAPP_", "TIKTOK_"))]:
        os.environ.pop(name, None)  # el laboratorio no necesita (ni puede usar) credenciales de publicación
    os.environ.setdefault("FORMAT_REELS_UM_PHOTO_ENABLED", "true")
    aligner = ROOT / "tools" / "whisper"
    if not aligner.is_dir() and Path(r"C:\LVR\tools\whisper").is_dir():
        os.environ.setdefault("NIGHTLY_NEWSCAST_ALIGNER_DIR", r"C:\LVR\tools\whisper")
    sys.path.insert(0, str(ROOT))


def _cand(data: dict):
    import utils.nightly_newscast as nn

    n = data["note"]
    return nn.Candidate(id="n1", title=n["title"], section=n["section"], source=n["source"], web_url=data["url"],
                        published_at=n["published_at"], body=n["body"], photo_url=n["photo_url"], video_url=n["video_url"],
                        localities=n["localities"], source_url=n["source_url"])


def _plan(data: dict):
    import utils.format_reels as fr

    raw = dict(data["plan"])
    beats = [fr.Beat(**{**b, "items": [tuple(x) for x in b.get("items") or []]}) for b in raw.pop("beats")]
    return fr.Plan(beats=beats, **raw)


def render_before(manifest: Path) -> Path:
    """Reel de formato de producción, con el mismo guion, voz y medios del insumo."""
    import utils.format_reels as fr
    import utils.nightly_newscast as nn

    data = json.loads(manifest.read_text(encoding="utf-8"))
    case_dir = manifest.parent
    work = case_dir / "before"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    # Regla de producción (meta/run_format_reels.py): UM usa el video del lugar si lo hay; si no,
    # la foto y, con 2+ fotos de la galería original, una por tramo. DU usa sólo la foto de la nota.
    photos = data["media"]["photos"]
    first = photos[0]
    shutil.copyfile(case_dir / first["file"], work / "foto.jpg")
    media = {"type": "photo", "file": str(work / "foto.jpg"), "width": first["width"], "height": first["height"]}
    cand = _cand(data)
    if data["kind"] == "um":
        video = data["media"].get("video")
        if video:
            shutil.copyfile(case_dir / video["file"], work / "escena.mp4")
            media = {"type": "video", "file": str(work / "escena.mp4"), "width": video["width"], "height": video["height"],
                     "credit": f"VIDEO: {cand.source_name.upper()}" if cand.source_name else ""}
        else:
            media["credit"] = f"FOTO: {cand.source_name.upper()}" if cand.source_name else ""
            gallery = [p for p in photos if p["origin"] == "galeria"]
            if len(gallery) >= 2:
                files = []
                for p in gallery:
                    shutil.copyfile(case_dir / p["file"], work / p["file"])
                    files.append(str(work / p["file"]))
                media["gallery"] = files
    raw_voice = case_dir.parent / "_voces" / data["voice"]["raw_cache"]

    def cached_synth(text, dest, **_kw):
        shutil.copyfile(raw_voice, dest)
        return nn.media_duration(dest)

    original = nn.synthesize
    nn.synthesize = cached_synth
    try:
        rendered = fr.render(_plan(data), cand, media, str(work))
    finally:
        nn.synthesize = original
    out = OUT / data["case"]
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(rendered.video, out / "before.mp4")
    shutil.copyfile(work / "props.json", out / "before_props.json")
    return out / "before.mp4"


def stage_emoji(plan: dict) -> None:
    """Copia a public/lab/_emoji los stickers que usa el plan (Fluent Emoji 3D, MIT)."""
    src = ROOT / "remotion" / "node_modules" / "@lobehub" / "fluent-emoji-3d" / "assets"
    dst = ROOT / "remotion" / "public" / "lab" / "_emoji"
    dst.mkdir(parents=True, exist_ok=True)
    files: set[str] = set()

    def walk(v) -> None:
        if isinstance(v, str) and v.startswith("lab/_emoji/"):
            files.add(v.rsplit("/", 1)[1])
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)

    walk([sc["graphics"] for sc in plan["scenes"]] if "scenes" in plan else plan)
    for name in files:
        if not (src / name).is_file():
            raise SystemExit(f"Falta el emoji {name} en @lobehub/fluent-emoji-3d (npm ci en remotion/)")
        shutil.copyfile(src / name, dst / name)


TRUE_PEAK_MAX = -1.5  # dBFS, medido después del AAC (Instagram recomienda ≤ −1)


def true_peak(path: Path) -> float:
    """Pico real (dBTP, sobremuestreado) del audio ya codificado, con el ebur128 de ffmpeg."""
    import re

    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    found = re.findall(r"Peak:\s+(-?[\d.]+|-inf)\s+dBFS", res.stderr)
    return float(found[-1]) if found and found[-1] != "-inf" else -99.0


def finish_audio(src: Path, final: Path) -> float:
    """Loudnorm a −14 LUFS + limitador, y control del pico real DESPUÉS de codificar.
    Con el audio crudo de Remotion (sobrepicos en float) la primera pasada puede dejar
    picos > 0 dBFS; una segunda pasada de la misma cadena sobre el resultado ya nivelado
    los deja bajo el máximo sin perder volumen. Si aun así no alcanza, se baja la ganancia
    lo justo. El video siempre se copia. Devuelve el pico final."""
    chain = "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=0.7:level=false"
    tmp = final.with_name(final.stem + "_pass.mp4")
    source, gain, tp = src, 0.0, 99.0
    for attempt in range(4):
        af = chain + (f",volume={gain:.2f}dB" if gain else "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-movflags", "+faststart", str(final)], check=True)
        tp = true_peak(final)
        if tp <= TRUE_PEAK_MAX:
            break
        shutil.copyfile(final, tmp)
        source = tmp
        if attempt >= 1:
            gain = -(tp - TRUE_PEAK_MAX + 0.3)
    tmp.unlink(missing_ok=True)
    return tp


def render_after(manifest: Path, *, seed: int = 7) -> Path:
    from lab.motion import planner

    data = json.loads(manifest.read_text(encoding="utf-8"))
    plan = planner.build(data, case_dir=manifest.parent, seed=seed)
    out = OUT / data["case"]
    out.mkdir(parents=True, exist_ok=True)
    stage_emoji(plan)
    props = manifest.parent / "after_props.json"
    props.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    (out / "after_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    raw = out / "after_raw.mp4"
    npx = "npx.cmd" if os.name == "nt" else "npx"
    cmd = [npx, "remotion", "render", "src/index.ts", "MotionLabReel", str(raw), "--codec=h264", "--crf=19",
           f"--props={props}", "--gl=angle", "--concurrency=4", "--timeout=120000"]
    started = time.monotonic()
    result = subprocess.run(cmd, cwd=ROOT / "remotion", capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise SystemExit(f"Render DESPUÉS falló:\n{(result.stderr or result.stdout)[-3000:]}")
    final = out / "after.mp4"
    finish_audio(raw, final)
    raw.unlink()
    (out / "after_render.json").write_text(json.dumps({"seconds": round(time.monotonic() - started, 1), "command": cmd[1:]},
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    return final


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--kind", choices=("um", "du"), required=True)
    ap.add_argument("--prod-data", default=r"C:\LVR\data", help="estado productivo (sólo lectura) para ubicar la nota")
    ap.add_argument("--env", default=r"C:\LVR\.env", help="archivo con GEMINI_API_KEY (no se imprime)")
    ap.add_argument("--before", action="store_true")
    ap.add_argument("--after", action="store_true")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    _isolate(Path(args.env))
    from lab.motion import budget, prepare

    budget.install()
    manifest = prepare.prepare(args.url, args.kind, Path(args.prod_data))
    print(f"insumo: {manifest}  (gasto de IA acumulado del laboratorio: USD {budget.spent():.4f})")
    if args.plan_only:
        from lab.motion import planner

        data = json.loads(manifest.read_text(encoding="utf-8"))
        print(json.dumps(planner.build(data, case_dir=manifest.parent, seed=args.seed), ensure_ascii=False, indent=1)[:6000])
        return 0
    if args.before:
        print("ANTES:", render_before(manifest))
    if args.after:
        print("DESPUÉS:", render_after(manifest, seed=args.seed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
