"""Auditoría retrospectiva M0. Requiere ambos clones completos y sus objetos Git."""
import subprocess
import sys
from collections import Counter
from pathlib import Path

web = Path(sys.argv[1])
auto = Path.cwd()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def tree(root, ref):
    files = {}
    for line in git(root, "ls-tree", "-r", "-z", ref).split(b"\0"):
        if line:
            mode_and_hash, path = line.split(b"\t", 1)
            files[path.decode()] = mode_and_hash
    return files


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


a, o, h, b = (tree(auto, rev) for rev in ("8e826cd", "2822cec", "4e217ad", "1df831e"))
check(a == tree(auto, "4c919af") | {k: v for k, v in a.items() if k.startswith("docs/refactor/")}, "base HIGH")
check(tree(auto, "4c919af") == tree(auto, "98e9cdb"), "main y ancestro")
diff = {k for k in a.keys() | o.keys() if a.get(k) != o.get(k)}
ledger = Path(__file__).with_name("M0-FILES.md").read_text(encoding="utf-8-sig")
rows = [line.split("|")[1:5] for line in ledger.splitlines() if line.startswith("|") and line.split("|")[1].isdigit()]
check(len(rows) == len(diff) == 65 and {r[2] for r in rows} == diff, "inventario")
profile = "scripts/start_24x7_production.ps1"
for _, state, key, origin in rows:
    check(state == ("A" if key not in a else "D" if key not in o else "M"), key)
    check(origin == ("P" if key == profile else "O" if key in o else "H"), key)
docs = {k: v for k, v in h.items() if k.startswith(("docs/refactor/", "docs/analytics/"))}
check(not docs.keys() & o.keys() and len(docs) == 22, "colisiones")
expected = o | docs
check(expected.keys() == b.keys(), "rutas imprevistas")
check(all(b[k] == v for k, v in expected.items() if k != profile), "contenido o modo")
old = b'$env:MORNING_BRIEF_ENABLED = "true"'
for before, after in (("2822cec", "1df831e"), ("8e826cd", "4e217ad")):
    text = git(auto, "show", before + ":" + profile)
    check(text.count(old) == 1 and text.replace(old, old.replace(b"true", b"false")) ==
          git(auto, "show", after + ":" + profile), "perfil")
check(git(auto, "rev-parse", "1df831e^") == git(auto, "rev-parse", "2822cec"), "padre")
webbase, webhigh = (tree(web, r) for r in ("73487c5", "c89d0f3"))
check(all(webhigh.get(k) == v for k, v in webbase.items()), "web histórica")
check(all(k.startswith("docs/refactor/") for k in webhigh.keys() - webbase.keys()), "web extra")
for name in ("CONTRACT.md", "contract.json"):
    key = "docs/refactor/evidence/" + name
    check(b[key] == webhigh[key], name)
for root, base in ((auto, b), (web, webhigh)):
    current = tree(root, "HEAD")
    outside = [k for k in current.keys() | base.keys()
               if not k.startswith("docs/") and current.get(k) != base.get(k)]
    check(not outside, "HEAD cambió fuera de docs respecto de M0")
print("Conciliación verificada", dict(Counter(r[3] for r in rows)), "docs HIGH", len(docs),
      "web adicional", len(webhigh.keys() - webbase.keys()))
