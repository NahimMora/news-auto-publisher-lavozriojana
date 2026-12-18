"""Insumo normalizado del laboratorio a partir de una nota REAL de lavozriojana.com.

Usa exactamente las piezas de producción de los Reels de formato
(``utils/format_reels.py`` + ``meta/run_format_reels.py``): lectura de la nota,
foto y galería de la nota original con el control de foto fuerte, video del
lugar, guion validado por Gemini, voz Fenrir (gemini-3.8-flash-tts), recorte de
cola, alineamiento whisper.cpp y línea de tiempo. Nada se elige a mano: el
único dato de entrada es la URL y el formato (um | du).

Todo lo facturable pasa por ``lab.motion.budget`` y se cachea en
``remotion/public/lab/<caso>/`` (``input.json`` + medios): una segunda ejecución
no vuelve a llamar a la IA.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLIC_LAB = ROOT / "remotion" / "public" / "lab"


def sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def case_id(url: str, kind: str) -> str:
    slug = url.rstrip("/").rsplit("/", 1)[-1][:48]
    return f"{kind}-{slug}"


# ── Lectura (sólo lectura) del estado productivo ─────────────────────────
def production_record(url: str, prod_data: Path) -> dict:
    """Registro web publicado + categoría/localidades del archivo + video de la nota."""
    records = json.loads((prod_data / "noticias_web_publicadas.json").read_text(encoding="utf-8"))
    rec = next((r for r in records if isinstance(r, dict) and r.get("web_url") == url), None)
    info = {"category": "", "localities": []}
    row = None
    db = prod_data / "derived" / "editorial_context.sqlite3"
    if db.is_file():
        conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=10)
        try:
            row = conn.execute("select category, localities_json, title, published_at from archive_articles where canonical_url = ?", (url,)).fetchone()
        finally:
            conn.close()
        if row:
            info = {"category": (row[0] or "").lower(), "localities": [str(x) for x in json.loads(row[1] or "[]")][:3]}
    if not rec and row:
        # La cola web sólo guarda lo reciente: una nota publicada antes sale del archivo editorial.
        from datetime import datetime

        ts = datetime.fromisoformat(str(row[3]).replace("Z", "+00:00")).timestamp() if row[3] else 0
        rec = {"web_url": url, "titulo": row[2], "source": "archivo", "canonical_url": "", "url": url, "published_at_ts": ts}
    if not rec:
        raise SystemExit(f"La URL no figura en noticias_web_publicadas.json ni en el archivo editorial: {url}")
    video = ""
    meta_path = prod_data / "noticias_meta.json"
    if meta_path.is_file():
        for item in json.loads(meta_path.read_text(encoding="utf-8")):
            if isinstance(item, dict) and (item.get("canonical_url") in (rec.get("canonical_url"), rec.get("url"))
                                           or item.get("url") in (rec.get("canonical_url"), rec.get("url"))):
                video = str(item.get("video_url") or item.get("video_embed_url") or "").strip() or video
    keep = ("web_url", "titulo", "source", "canonical_url", "url", "published_at_ts")
    return {"record": {k: rec.get(k) for k in keep}, "category": info["category"], "localities": info["localities"], "video_url": video}


# ── Voz cacheada por texto/voz/modelo/ritmo/dirección ────────────────────
def voice_key(text: str, kind: str) -> str:
    import utils.format_reels as fr

    tempo = os.getenv(f"FORMAT_REELS_{kind.upper()}_TEMPO") or os.getenv("FORMAT_REELS_TEMPO") or fr.TEMPO_DEFAULT.get(kind, "1.0")
    model = os.getenv("FORMAT_REELS_TTS_MODEL", "gemini-3.8-flash-tts")
    return hashlib.sha1("|".join([model, fr.voice(), tempo, fr.DIRECTION, text]).encode("utf-8")).hexdigest()[:16]


def prepare(url: str, kind: str, prod_data: Path, *, force: bool = False) -> Path:
    import utils.format_reels as fr
    import utils.nightly_newscast as nn
    from utils.newscast_align import align_clip

    cid = case_id(url, kind)
    work = PUBLIC_LAB / cid
    manifest = work / "input.json"
    if manifest.is_file() and not force:
        return manifest
    work.mkdir(parents=True, exist_ok=True)
    prod = production_record(url, prod_data)
    rec = prod["record"]
    article = fr.fetch_note(url)
    if not article or not article.get("body"):
        raise SystemExit(f"Nota ilegible: {url}")
    cand = nn.Candidate(id="n1", title=article["title"], section=prod["category"] or nn._fold(article.get("section") or ""),
                        source=str(rec.get("source") or ""), web_url=url, published_at=float(rec.get("published_at_ts") or 0),
                        body=article["body"], photo_url=article.get("photo_url") or "", video_url=prod["video_url"],
                        localities=prod["localities"], source_url=str(rec.get("canonical_url") or ""))
    policial = cand.section == "policiales"

    # Medios elegibles: foto de la nota + galería de la nota original (control de foto fuerte).
    media: dict = {"photos": [], "video": None, "rejected": []}
    photo = work / "foto.jpg"
    size = nn.prepare_photo(cand.photo_url, str(photo)) if cand.photo_url else None
    if not size:
        raise SystemExit("La nota no tiene foto utilizable")
    ok, why = fr.strong_photo(str(photo), size, policial=policial)
    if not ok:
        raise SystemExit(f"Foto de la nota rechazada por el control de producción: {why}")
    media["photos"].append({"file": photo.name, "width": size[0], "height": size[1], "origin": "nota", "url": cand.photo_url,
                            "sha256": sha256(photo)})
    for i, src in enumerate(fr.source_gallery(cand.source_url, limit=fr._int("FORMAT_REELS_UM_GALLERY_MAX", 4))):
        dest = work / f"galeria_{i + 1}.jpg"
        gsize = nn.prepare_photo(src, str(dest))
        if not gsize:
            continue
        gok, gwhy = fr.strong_photo(str(dest), gsize, policial=policial)
        if gok:
            media["photos"].append({"file": dest.name, "width": gsize[0], "height": gsize[1], "origin": "galeria", "url": src,
                                    "sha256": sha256(dest)})
        else:
            media["rejected"].append({"url": src, "why": gwhy})
            dest.unlink(missing_ok=True)
    if cand.video_url and kind == "um":
        raw = work / "video_fuente.mp4"
        if nn.prepare_video(cand.video_url, str(raw), max_seconds=90, max_width=1080):
            clip, why = fr.scene_clip(str(raw), str(work))
            if clip:
                out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                      "-of", "csv=p=0", clip], capture_output=True, text=True, timeout=60)
                w, h = (int(x) for x in out.stdout.strip().split(","))
                shutil.move(clip, work / "escena.mp4")
                media["video"] = {"file": "escena.mp4", "width": w, "height": h, "sha256": sha256(work / "escena.mp4")}
            else:
                media["rejected"].append({"url": cand.video_url, "why": why})
        for junk in work.glob("*.mp4"):
            if junk.name != "escena.mp4":
                junk.unlink()
        for junk in list(work.glob("shot*.jpg")) + list(work.glob("chk*.jpg")) + list(work.glob("toma*")):
            junk.unlink()

    # Guion (Gemini, validado contra la nota por el código de producción).
    plan, warnings, _ = fr.write_plan(kind, cand)
    if not plan:
        raise SystemExit(f"Guion rechazado por los controles de producción: {warnings[:3]}")

    # Voz (Fenrir) cacheada por texto.
    cache = PUBLIC_LAB / "_voces"
    cache.mkdir(parents=True, exist_ok=True)
    cached = cache / f"voz_{voice_key(plan.text, kind)}.wav"
    tempo = os.getenv(f"FORMAT_REELS_{kind.upper()}_TEMPO") or os.getenv("FORMAT_REELS_TEMPO") or fr.TEMPO_DEFAULT.get(kind, "1.0")
    model = os.getenv("FORMAT_REELS_TTS_MODEL", "gemini-3.8-flash-tts")
    if not cached.is_file():
        nn.synthesize(plan.text, str(cached), direction=fr.DIRECTION, tempo=tempo, voice=fr.voice(), model=model)
    wav = work / "voz.wav"
    shutil.copyfile(cached, wav)
    seconds = fr.trim_tail_noise(str(wav), nn.media_duration(str(wav)))
    alignment = align_clip(str(wav), plan.text, int(seconds * 1000))
    if not alignment.ok:
        raise SystemExit(f"La voz no alinea con el guion: {alignment.errors[:2]}")
    fr.opening_gap(alignment.tokens)
    beats, total = fr.timeline(plan, alignment.tokens, int(seconds * 1000))
    from utils.newscast_v5 import locate

    place = locate(plan.place) if plan.place else None
    data = {
        "version": "motion-lab-input/1",
        "case": cid, "kind": kind, "url": url,
        "note": {"title": cand.title, "section": cand.section, "source": cand.source, "source_name": cand.source_name,
                 "localities": cand.localities, "published_at": cand.published_at, "body": cand.body,
                 "photo_url": cand.photo_url, "video_url": cand.video_url, "source_url": cand.source_url},
        "media": media,
        "plan": dataclasses.asdict(plan),
        "voice": {"file": "voz.wav", "raw_cache": cached.name, "seconds": seconds, "model": model, "voice": fr.voice(), "tempo": tempo,
                  "sha256": sha256(wav)},
        "tokens": [{"t": t.text, "s": int(t.start_ms), "e": int(t.end_ms)} for t in alignment.tokens],
        "alignment_method": alignment.method,
        "beats": beats, "totalFrames": total,
        "place": ({"label": place.get("label") or plan.place, "x": float(place["x"]), "y": float(place["y"])}
                  if place and "x" in place else None),
    }
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest
