"""Motor nuevo de los Reels de formato (``MotionLabReel``, motion-lab/5.1).

Aprobado por el responsable el 2026-12-18 ("acepto el formato y la edición") sobre las
comparaciones del laboratorio (``lab/motion``). Reemplaza sólo el render: guion, voz,
alineamiento, medios, caption y publicación siguen siendo los de ``utils/format_reels.py``.

* ``FORMAT_REELS_ENGINE`` = ``motion`` (Último momento y Dato útil con el motor nuevo) o
  ``format`` (default: la plantilla ``FormatReel`` de siempre). Efemérides siguen con
  ``FormatReel``: el planificador nuevo no tiene su formato.
* Si el motor nuevo falla, el Reel sale con ``FormatReel`` (queda en el log): una falla
  del diseño nuevo nunca deja una noticia sin publicar.

El plan es determinista (``lab/motion/planner.py``) y no llama a ninguna IA.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from utils.logging_setup import setup_logger

logger = setup_logger("motion_reels", "format_reels.log")

KINDS = {"um", "du"}
COMPOSITION = "MotionLabReel"
FPS = 30


def engine_for(kind: str) -> str:
    raw = str(os.getenv("FORMAT_REELS_ENGINE") or "format").strip().lower()
    return "motion" if raw == "motion" and kind in KINDS else "format"


def _size(path: str) -> tuple[int, int] | None:
    from PIL import Image

    try:
        with Image.open(path) as im:
            return im.size
    except (OSError, ValueError):
        return None


def _inside(work: str, path: str) -> str:
    """Nombre del archivo dentro de la carpeta del Reel (se copia si está afuera)."""
    name = os.path.basename(path)
    dest = os.path.join(work, name)
    if os.path.abspath(path) != os.path.abspath(dest):
        shutil.copyfile(path, dest)
    return name


def build_input(plan, cand, media: dict, work: str, *, rel: str, tokens: list, beats: list, total: int, place: dict | None) -> dict:
    """Insumo del planificador (mismo formato que ``lab/motion/prepare.py``) desde las piezas de producción."""
    photos: list[dict] = []
    seen: set[str] = set()

    def add_photo(path: str, origin: str) -> None:
        if not path or not os.path.isfile(path):
            return
        name = _inside(work, path)
        size = _size(os.path.join(work, name))
        if name in seen or not size:
            return
        seen.add(name)
        photos.append({"file": name, "width": size[0], "height": size[1], "origin": origin})

    video = None
    if media.get("type") == "video":
        video = {"file": _inside(work, media["file"]), "width": int(media["width"]), "height": int(media["height"])}
        add_photo(os.path.join(work, "foto.jpg"), "nota")  # la foto de la nota ya pasó el control de foto fuerte
    else:
        add_photo(media["file"], "nota")
    for path in media.get("gallery") or []:
        add_photo(path, "galeria")
    if not photos:
        raise RuntimeError("motor nuevo: sin foto utilizable de la nota")
    return {
        "version": "motion-lab-input/1",
        "case": os.path.basename(work.rstrip("/\\")), "rel": rel, "kind": plan.kind, "url": cand.web_url,
        "note": {"title": cand.title, "section": cand.section, "source": cand.source, "source_name": cand.source_name,
                 "localities": list(cand.localities or []), "published_at": cand.published_at, "body": cand.body,
                 "photo_url": cand.photo_url, "video_url": cand.video_url, "source_url": cand.source_url},
        "media": {"photos": photos, "video": video, "rejected": []},
        "plan": dataclasses.asdict(plan),
        "voice": {"file": "voz.wav"},
        "tokens": [{"t": t.text, "s": int(t.start_ms), "e": int(t.end_ms)} for t in tokens],
        "beats": beats, "totalFrames": total,
        "place": ({"label": place.get("label") or plan.place, "x": float(place["x"]), "y": float(place["y"])}
                  if place and "x" in place else None),
    }


def _seed(url: str) -> int:
    return int(hashlib.sha1(str(url).encode("utf-8")).hexdigest()[:6], 16) % 997 + 1


def render(plan, cand, media: dict, work: str, *, tokens: list, beats: list, total: int, place: dict | None):
    """MP4 + portada con el motor nuevo. ``RuntimeError`` si algo falla (el llamador cae a FormatReel)."""
    from lab.motion import planner
    from lab.motion.run import finish_audio, stage_emoji
    from utils.format_reels import Rendered
    from utils.remotion_renderer import REMOTION_DIR
    from utils.video_renderer import _npx_args, _reel_render_tuning

    public = os.path.join(REMOTION_DIR, "public")
    rel = os.path.relpath(work, public).replace("\\", "/")
    data = build_input(plan, cand, media, work, rel=rel, tokens=tokens, beats=beats, total=total, place=place)
    started = time.monotonic()
    try:
        props = planner.build(data, case_dir=Path(work), seed=_seed(cand.web_url))
        stage_emoji(props)
    except (KeyError, ValueError, TypeError, IndexError, OSError, SystemExit) as exc:
        raise RuntimeError(f"motor nuevo: plan inválido: {type(exc).__name__}: {exc}") from exc
    props_path = os.path.join(work, "motion_props.json")
    with open(props_path, "w", encoding="utf-8") as fh:
        json.dump(props, fh, ensure_ascii=False)
    raw = os.path.join(work, "reel_motion_raw.mp4")
    tuning, priority_flags = _reel_render_tuning()
    args = ["remotion", "render", "src/index.ts", COMPOSITION, raw, "--codec=h264", "--crf=19", "--gl=angle", "--timeout=120000",
            f"--props={props_path}", *tuning]
    result = subprocess.run(_npx_args(args), cwd=REMOTION_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace",
                            timeout=1800, creationflags=priority_flags)
    if result.returncode != 0 or not os.path.isfile(raw):
        raise RuntimeError(f"motor nuevo: remotion: {(result.stderr or result.stdout)[-300:]}")
    video = os.path.join(work, "reel.mp4")
    try:
        finish_audio(Path(raw), Path(video))
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"motor nuevo: audio: {exc}") from exc
    finally:
        Path(raw).unlink(missing_ok=True)
    scenes = props.get("scenes") or []
    hook_end = scenes[1]["from"] / FPS if len(scenes) > 1 else 1.5
    cover = os.path.join(work, "portada.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.5, hook_end - 0.2):.2f}", "-i", video, "-frames:v", "1", "-q:v", "2", cover],
                   capture_output=True, timeout=60)
    logger.info("Reel %s con el motor nuevo (%s, %.0f s de render): %s", plan.kind.upper(), props.get("version"),
                time.monotonic() - started, cand.title[:70])
    return Rendered(video=video, cover=cover if os.path.isfile(cover) else "", duration=total / FPS, work=work)


# ── Emojis 3D para el servidor de render persistente (placas IG) ─────────
_CODE = re.compile(r"\b[0-9a-f]{4,5}(?:-[0-9a-f]{4,5})*\b")


def stage_all_emoji() -> int:
    """Copia a ``public/lab/_emoji`` todos los emojis que pueden usar los planificadores.

    El servidor de render persistente empaqueta ``public/`` al arrancar: lo que se copia
    después no lo ve. Se llama en el despliegue, antes de reiniciarlo."""
    root = Path(__file__).resolve().parents[1]
    src = root / "remotion" / "node_modules" / "@lobehub" / "fluent-emoji-3d" / "assets"
    dst = root / "remotion" / "public" / "lab" / "_emoji"
    dst.mkdir(parents=True, exist_ok=True)
    codes: set[str] = set()
    for module in ("lab/motion/style.py", "lab/motion/planner.py", "lab/ig/planner.py"):
        codes |= set(_CODE.findall((root / module).read_text(encoding="utf-8")))
    copied = 0
    for code in sorted(codes):
        f = src / f"{code}.webp"
        if f.is_file():
            shutil.copyfile(f, dst / f.name)
            copied += 1
    return copied
