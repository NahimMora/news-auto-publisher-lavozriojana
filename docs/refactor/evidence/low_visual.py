"""Repetir la comparación local con el ejecutable de Chrome como argumento."""
import subprocess
import sys
import tempfile
from pathlib import Path

from bench import root, rr


def main(browser):
    image, _ = rr._render_still_via_subprocess("AutomaticInstagramCardV2", {
        "titulo": "Una guía para recorrer los senderos de la sierra",
        "locality": "Chilecito", "seccion": "interior", "layout": "papel",
        "deck": "Muestra de diseño con una ilustración ficticia.",
        "deckRequired": True, "growth": True, "dateLabel": "EJEMPLO"},
        asset_paths={"assetFile": str(root / "montes.svg")}, scale=0.5)
    with tempfile.TemporaryDirectory() as tmp:
        paper = Path(tmp) / "papel.png"
        paper.write_bytes(image)
        page = Path(tmp) / "index.html"
        paths = [paper, root / "localidad.png", root / "bloque.png"]
        page.write_text('<body style="margin:0;display:flex">' + "".join(
            f'<img width="360" height="450" src="{p.as_uri()}">' for p in paths
        ), encoding="utf8")
        subprocess.run([browser, "--disable-gpu", "--window-size=1080,450",
                        f"--screenshot={root / 'low-360.png'}", page.as_uri()],
                       check=True, timeout=45)


if __name__ == "__main__":
    main(sys.argv[1])
