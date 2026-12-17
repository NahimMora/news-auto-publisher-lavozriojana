"""Tabla de rendimiento ANTES/DESPUÉS del laboratorio de movimiento.

Para cada caso del índice de evidencia renderiza el Reel de producción
(ANTES) y el del laboratorio (DESPUÉS) con la misma voz en caché, midiendo
tiempo, memoria pico y CPU del árbol de procesos, y después mide los MP4
con ffmpeg (peso, ritmo de cortes, movimiento, cuadros congelados, audio).

    venv\\Scripts\\python.exe -m lab.motion.bench            # renderiza y mide
    venv\\Scripts\\python.exe -m lab.motion.bench --no-render # sólo mide los MP4

No llama a IA (la voz y el guion salen de la caché del insumo) ni publica.
Escribe lab/motion/out/bench.json y docs/.../claude-motion-lab/rendimiento.md.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "lab" / "motion" / "out"
EVID = ROOT / "docs" / "refactor" / "evidence" / "claude-motion-lab"


def _measure(cmd: list[str]) -> dict:
    """Corre cmd y muestrea el árbol de procesos cada 0,25 s (memoria y CPU aproximadas)."""
    started = time.monotonic()
    proc = psutil.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    cpu: dict[int, float] = {}
    peak = 0
    while proc.poll() is None:
        rss = 0
        try:
            tree = [proc, *proc.children(recursive=True)]
        except psutil.Error:
            tree = []
        for p in tree:
            try:
                rss += p.memory_info().rss
                t = p.cpu_times()
                cpu[p.pid] = max(cpu.get(p.pid, 0.0), t.user + t.system)
            except psutil.Error:
                pass
        peak = max(peak, rss)
        time.sleep(0.25)
    out = proc.stdout.read().decode("utf-8", "replace") if proc.stdout else ""
    if proc.returncode:
        raise SystemExit(f"Falló {' '.join(cmd)}:\n{out[-3000:]}")
    wall = time.monotonic() - started
    total_cpu = sum(cpu.values())
    return {"wall_s": round(wall, 1), "peak_rss_mb": round(peak / 2**20), "cpu_s": round(total_cpu, 1),
            "cores_avg": round(total_cpu / wall, 2) if wall else 0}


def _ff(args: list[str]) -> str:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stderr + r.stdout


def video_metrics(path: Path) -> dict:
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size,bit_rate",
                                       "-show_entries", "stream=codec_name,width,height,r_frame_rate", "-of", "json", str(path)],
                                      capture_output=True, text=True, check=True).stdout)
    dur = float(probe["format"]["duration"])
    # Movimiento: diferencia media de luminancia entre cuadros consecutivos (0-255) y saturación media.
    stats = _ff(["-i", str(path), "-an", "-vf", "scale=270:480,signalstats,metadata=print:file=-", "-f", "null", "-"])
    ydif = [float(x) for x in re.findall(r"lavfi\.signalstats\.YDIF=([\d.]+)", stats)]
    sat = [float(x) for x in re.findall(r"lavfi\.signalstats\.SATAVG=([\d.]+)", stats)]
    # Cambios de plano: picos del puntaje de escena (> 0,08) separados al menos 0,4 s, para
    # contar también barridos y transiciones, no sólo cortes secos.
    scn = _ff(["-i", str(path), "-an", "-vf", "scale=270:480,select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"])
    scores = [float(x) for x in re.findall(r"lavfi\.scene_score=([\d.]+)", scn)]
    cuts, last = 0, -99
    for i, v in enumerate(scores):
        if v > 0.08 and i - last >= 12:
            cuts, last = cuts + 1, i
    frz = _ff(["-i", str(path), "-an", "-vf", "scale=270:480,freezedetect=n=0.003:d=0.5", "-f", "null", "-"])
    frozen = sum(float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", frz))
    loud = _ff(["-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud)
    quiet = sum(1 for v in ydif if v < 0.5)
    return {
        "seconds": round(dur, 2),
        "mb": round(int(probe["format"]["size"]) / 2**20, 2),
        "kbps": round(int(probe["format"]["bit_rate"]) / 1000),
        "cuts": cuts,
        "cuts_per_min": round(cuts / dur * 60, 1),
        "seconds_per_shot": round(dur / max(1, cuts + 1), 2),
        "motion_ydif": round(sum(ydif) / max(1, len(ydif)), 2),
        "still_frames_pct": round(100 * quiet / max(1, len(ydif)), 1),
        "frozen_s": round(frozen, 2),
        "saturation": round(sum(sat) / max(1, len(sat)), 1),
        "lufs": float(lufs[-1]) if lufs else None,
        "true_peak_dbfs": float(tp[-1]) if tp else None,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args(argv)
    index = json.loads((EVID / "index.json").read_text(encoding="utf-8"))
    cases = index["cases"] if isinstance(index, dict) else index
    rows = []
    for c in cases:
        man = json.loads((EVID / c["case"] / "manifest.json").read_text(encoding="utf-8"))
        row = {"case": c["case"], "kind": man["kind"], "section": man["note"].get("section"), "title": man["note"]["title"]}
        for side in ("before", "after"):
            if not args.no_render:
                print(f"[{c['case']}] render {side}…", flush=True)
                row[f"render_{side}"] = _measure([sys.executable, "-m", "lab.motion.run", "--kind", man["kind"], "--url", man["url"], f"--{side}"])
            row[side] = video_metrics(OUT / c["case"] / f"{side}.mp4")
        rows.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
    meta = {"cpu": platform.processor(), "cores": psutil.cpu_count(), "ram_gb": round(psutil.virtual_memory().total / 2**30),
            "os": platform.platform(), "before_concurrency": "por defecto de Remotion (mitad de los núcleos)", "after_concurrency": 4,
            "after_gl": "angle"}
    prev = OUT / "bench.json"
    if args.no_render and prev.is_file():  # conserva las mediciones de render anteriores
        old = {r["case"]: r for r in json.loads(prev.read_text(encoding="utf-8"))["rows"]}
        for r in rows:
            for k in ("render_before", "render_after"):
                if k in old.get(r["case"], {}):
                    r[k] = old[r["case"]][k]
    prev.write_text(json.dumps({"meta": meta, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    write_md(meta, rows)
    return 0


def _avg(rows, key, sub):
    vals = [r[key][sub] for r in rows if key in r and r[key].get(sub) is not None]
    return sum(vals) / len(vals) if vals else None


def write_md(meta: dict, rows: list[dict]) -> None:
    def fmt(v, d=1):
        return "—" if v is None else f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def delta(a, b):
        if a in (None, 0) or b is None:
            return "—"
        return f"{(b - a) / abs(a) * 100:+.0f} %"

    lines = ["# Rendimiento: ANTES (FormatReel de producción) vs DESPUÉS (motion-lab/4)", "",
             f"Equipo: {meta['cpu']} · {meta['cores']} hilos · {meta['ram_gb']} GB · {meta['os']}.",
             f"Render ANTES: concurrencia {meta['before_concurrency']}; DESPUÉS: concurrencia {meta['after_concurrency']}, GL {meta['after_gl']}.",
             "Memoria y CPU: muestreo del árbol de procesos cada 0,25 s (aproximado). Sin IA: voz y guion de la caché.", "",
             "## Promedio de los casos", "", "| Métrica | ANTES | DESPUÉS | Cambio |", "|---|---:|---:|---:|"]
    spec = [("Tiempo de render (s)", "render_", "wall_s", 1), ("Render ÷ duración (veces tiempo real)", None, "rt", 2),
            ("Memoria pico (MB)", "render_", "peak_rss_mb", 0), ("CPU total (s)", "render_", "cpu_s", 0),
            ("Núcleos promedio", "render_", "cores_avg", 2), ("Duración (s)", "", "seconds", 1), ("Peso (MB)", "", "mb", 2),
            ("Bitrate (kbps)", "", "kbps", 0), ("Cambios de plano por minuto", "", "cuts_per_min", 1),
            ("Segundos por plano", "", "seconds_per_shot", 2), ("Movimiento (dif. media de luz por cuadro)", "", "motion_ydif", 2),
            ("Cuadros casi quietos (%)", "", "still_frames_pct", 1), ("Tiempo congelado (s)", "", "frozen_s", 2),
            ("Saturación media", "", "saturation", 1), ("Loudness (LUFS)", "", "lufs", 1), ("Pico real (dBFS)", "", "true_peak_dbfs", 1)]
    for label, pre, sub, d in spec:
        if sub == "rt":
            a = _avg([{"x": {"v": r["render_before"]["wall_s"] / r["before"]["seconds"]}} for r in rows if "render_before" in r], "x", "v")
            b = _avg([{"x": {"v": r["render_after"]["wall_s"] / r["after"]["seconds"]}} for r in rows if "render_after" in r], "x", "v")
        else:
            a = _avg(rows, f"{pre}before", sub)
            b = _avg(rows, f"{pre}after", sub)
        lines.append(f"| {label} | {fmt(a, d)} | {fmt(b, d)} | {delta(a, b) if sub not in ('lufs', 'true_peak_dbfs') else '—'} |")
    lines += ["", "## Por caso", "",
              "| Caso | Sección | Render A/D (s) | Memoria A/D (MB) | Peso A/D (MB) | Cortes/min A/D | Movimiento A/D | Quietos % A/D | LUFS A/D |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        ra, rd = r.get("render_before", {}), r.get("render_after", {})
        a, b = r["before"], r["after"]
        lines.append(f"| {r['title'][:52]} | {r['section']} | {fmt(ra.get('wall_s'))} / {fmt(rd.get('wall_s'))} | "
                     f"{fmt(ra.get('peak_rss_mb'), 0)} / {fmt(rd.get('peak_rss_mb'), 0)} | {fmt(a['mb'], 2)} / {fmt(b['mb'], 2)} | "
                     f"{fmt(a['cuts_per_min'])} / {fmt(b['cuts_per_min'])} | {fmt(a['motion_ydif'], 2)} / {fmt(b['motion_ydif'], 2)} | "
                     f"{fmt(a['still_frames_pct'])} / {fmt(b['still_frames_pct'])} | {fmt(a['lufs'])} / {fmt(b['lufs'])} |")
    lines += ["", "Estas cifras miden el render y el ritmo visual, no la retención: el efecto en la audiencia",
              "sólo se sabrá publicando y midiendo. Estado: pendiente de aprobación visual del responsable.", ""]
    (EVID / "rendimiento.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
