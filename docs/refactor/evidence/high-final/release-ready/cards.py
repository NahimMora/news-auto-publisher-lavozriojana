"""Entradas iguales para el selector de cada clon. El TSX es idéntico en ambos."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from art import art
from prepare import FLAGS, fixture, here, rw
from utils.visual_v2_props import instagram_props_v2
from utils.remotion_renderer import render_still

selected = [1, 9, 8, 20, 11, 2, 7, 3]
assets = {8: (2, 600, 900), 11: (1, 1500, 900)}
rights = dict(credit="SIMULACIÓN   /   ARTE PROPIO", license="propia", evidence="art.py",
              scope=["ig"], expires="2099-01-01T00:00:00Z", origin="QA", status="verified")


def collect():
    rows = {}
    for i in range(1, 31):
        if i == 6:
            continue
        item, response, _ = fixture(i)
        item.update(source="SIMULACIÓN")
        with patch.object(rw,"chat_completion",return_value=json.dumps(response)):
            article = rw.rewrite_noticia(item)
        size = None
        if i in assets:
            article.update(rights=rights)
            size = assets[i][1:]
        rows[str(i)] = instagram_props_v2(article, asset_file="", asset_size=size)
    return rows


def render(folder):
    for version in "AB":
        rows = json.loads((here/f"cards-{version}.json").read_text("utf8"))
        for i in selected:
            paths = {}
            if i in assets:
                k, w, h = assets[i]
                path = folder/f"art{i}.svg"
                path.write_text(art(k).replace("<svg ", f'<svg width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '),encoding="utf8")
                paths = {"assetFile":str(path)}
            png, _ = render_still("AutomaticInstagramCardV2",rows[str(i)],asset_paths=paths,scale=1)
            (here/f"{version}{i}.png").write_bytes(png)
            print(version,i,flush=True)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, patch.dict(os.environ, **FLAGS,LVR_DATA_DIR=tmp):
        version = sys.argv[1]
        if version in ("A","B"):
            (here/f"cards-{version}.json").write_text(json.dumps(collect(),ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        elif version == "render":
            render(Path(tmp))
