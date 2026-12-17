"""Laboratorio de placas de Instagram: ANTES (producción) y DESPUÉS (plantillas nuevas).

    venv\\Scripts\\python.exe -m lab.ig.run            # todos los casos del laboratorio audiovisual
    venv\\Scripts\\python.exe -m lab.ig.run --no-render # sólo props

Toma las mismas notas reales del laboratorio audiovisual (``remotion/public/lab/<caso>/input.json``,
con la foto ya descargada y controlada) y para cada una:

1. ``meta``   localidad y bajada con el generador de producción
              (``openIA.caption_generator.generate_locality_and_deck``), una vez y en caché;
              toda llamada pasa por el tope de gasto del laboratorio.
2. ``before`` props exactos de producción (``instagram_props_v2`` + reglas de crecimiento T02
              + rotación T02 con los flags vigentes) → ``AutomaticInstagramCardV2``.
3. ``after``  plan determinista (``lab/ig/planner.py``) → ``IgCardLab``.

No publica, no escribe en ``data/`` productivo y no usa el servidor de render persistente:
cada placa se renderiza con ``npx remotion still`` sobre el bundle de esta rama.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "lab" / "ig" / "out"
LAB_PUBLIC = ROOT / "remotion" / "public" / "lab"

# Flags de producción que deciden la placa (valores vigentes en el host; no son secretos).
PROD_FLAGS = {"VISUAL_STYLE_VERSION": "v2", "GROWTH_IMAGE_RULES_ENABLED": "true",
              "GROWTH_IMAGE_RULES_WORKFLOWS": "instagram,og", "T02_LAYOUT_ROTATION_ENABLED": "true"}


def _isolate() -> None:
    from lab.motion.run import _isolate as motion_isolate

    motion_isolate(Path(r"C:\LVR\.env"))
    os.environ.update(PROD_FLAGS)


def article_for(case_dir: Path) -> dict:
    data = json.loads((case_dir / "input.json").read_text(encoding="utf-8"))
    note = data["note"]
    paragraphs = [p.strip() for p in str(note.get("body") or "").split("\n") if p.strip()]
    return {
        "titulo": note["title"], "seccion": note["section"], "parrafos": paragraphs, "url": data["url"],
        "canonical_url": data["url"], "breaking": False, "_case": data["case"], "_kind": data["kind"],
        "_photo": f"lab/{data['case']}/{data['media']['photos'][0]['file']}" if data["media"].get("photos") else "",
        "_place": data.get("place"),
    }


def meta_for(article: dict) -> dict:
    """Localidad y bajada como las genera producción, en caché por caso."""
    cache = OUT / article["_case"] / "meta.json"
    if cache.is_file():
        return json.loads(cache.read_text(encoding="utf-8"))
    from openIA.caption_generator import generate_locality_and_deck

    got = generate_locality_and_deck(article) or {}
    meta = {"locality": str(got.get("locality") or ""), "deck": str(got.get("deck") or "")}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def photo_size(rel: str) -> tuple[int, int] | None:
    if not rel:
        return None
    from PIL import Image

    with Image.open(ROOT / "remotion" / "public" / rel) as im:
        return im.size


def before_props(article: dict) -> dict:
    """Mismo armado que ``layout.image_generator._generate_instagram_remotion`` (rama V2)."""
    from layout.image_generator import _apply_growth_rules
    from utils.growth_image_rules import rotation_layout
    from utils.visual_v2_props import instagram_props_v2

    size = photo_size(article["_photo"])
    props = instagram_props_v2(article, asset_file=article["_photo"], asset_size=size)
    props["imageTreatment"] = "auto"
    props["publicationStyle"] = "automatic"
    rules = _apply_growth_rules(props, "instagram")
    if rules and size and size[0] / max(1, size[1]) < 1.3:
        props["assetFocusY"] = 35
    layout = rotation_layout(article, has_photo=bool(article["_photo"]), locality=str(props.get("locality") or ""))
    if layout:
        props["layout"] = layout
    props["dateLabel"] = ""  # la fecha cambia por día: fuera de la comparación
    return props


def render(composition: str, props: dict, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    pfile = dest.with_suffix(".props.json")
    pfile.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    npx = "npx.cmd" if os.name == "nt" else "npx"
    res = subprocess.run([npx, "remotion", "still", "src/index.ts", composition, str(dest), f"--props={pfile}", "--image-format=jpeg",
                          "--jpeg-quality=92", "--gl=angle"], cwd=ROOT / "remotion", capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise SystemExit(f"Render {composition} falló:\n{(res.stderr or res.stdout)[-2500:]}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--only", default="", help="subcadena del caso")
    ap.add_argument("--after-only", action="store_true")
    args = ap.parse_args(argv)
    _isolate()
    from lab.motion import budget

    from lab.ig import planner

    budget.install()
    cases = sorted(p for p in LAB_PUBLIC.iterdir() if (p / "input.json").is_file() and args.only in p.name)
    index = []
    for case_dir in cases:
        article = article_for(case_dir)
        article.update(meta_for(article))
        before = before_props(article)
        after = planner.build(article, before)
        out = OUT / article["_case"]
        out.mkdir(parents=True, exist_ok=True)
        if after.get("emoji"):
            from lab.motion.run import stage_emoji

            stage_emoji(after)
        (out / "after_plan.json").write_text(json.dumps(after, ensure_ascii=False, indent=1), encoding="utf-8")
        if not args.no_render:
            if not args.after_only:
                render("AutomaticInstagramCardV2", before, out / "before.jpg")
            render("IgCardLab", after, out / "after.jpg")
        index.append({"case": article["_case"], "before_layout": before.get("layout"), "after_kind": after["kind"],
                      "title": before["titulo"], "deck": before.get("deck"), "locality": before.get("locality")})
        print(f"{article['_case'][:48]:48}  ANTES {before.get('layout'):9}  DESPUÉS {after['kind']}")
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"gasto de IA acumulado del laboratorio: USD {budget.spent():.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
