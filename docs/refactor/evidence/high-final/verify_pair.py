"""Comparar dos clones del corte de QA. No usa la red ni variables de producción."""
import os
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.devnull)
folder = Path(__file__).resolve().parent
roots = [folder.parents[3], Path(sys.argv[1]).resolve()]
evidence = Path("docs/refactor/evidence/high-final")
proof = json.loads((folder / "verification.json").read_text(encoding="utf8"))
if len(proof["findings"]) != 34:
    raise RuntimeError("Matriz incompleta")


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root).decode("utf8")


for index, root in enumerate(roots):
    directory = root / evidence
    base = proof["baseline"][index]
    git(root, "diff", "--check", base)
    paths = git(root, "diff", "--name-only", base).splitlines()
    if any(re.match(r"^(?:\.env$|data/|logs/|output/|FotosLVR/)", p) for p in paths):
        raise RuntimeError("Cambio en ruta protegida")
    blob = subprocess.check_output(["git", "show", "HEAD:docs/refactor/evidence/high-final/contract-v2.json"], cwd=root)
    if (directory / "contract-v2.json").read_bytes().replace(b"\r\n", b"\n") != blob:
        raise RuntimeError("El archivo de trabajo no corresponde al contrato versionado")
    digest = hashlib.sha256(blob).hexdigest()
    if digest != proof["contractSha256"]:
        raise RuntimeError("Diferencia de contrato")
    if json.loads((directory / "verification.json").read_text(encoding="utf8")) != proof:
        raise RuntimeError("Cortes distintos")
    for path in directory.glob("*.md"):
        for link in re.findall(r"\]\(([^#)]+)", path.read_text(encoding="utf8")):
            if "://" not in link and not (directory / link).is_file():
                raise RuntimeError(f"Enlace local roto en {path.name}")
            for target in roots:
                prefix = "https://github.com/NahimMora/"
                if link.startswith(prefix) and "/docs/refactor/evidence/high-final/" in link:
                    project = link.split(prefix)[1].split("/")[0]
                    repo = "news-auto-publisher-lavozriojana" if target == roots[0] else "lavozriojana-news-app"
                    if project == repo and not (target / evidence / link.split("/")[-1]).is_file():
                        raise RuntimeError(f"Referencia cruzada rota en {path.name}")
    print(f"Repositorio {index+1}. {len(paths)} archivos, contrato, matriz y enlaces verificados.")
