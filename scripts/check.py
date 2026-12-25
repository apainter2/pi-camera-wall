"""Conservative publication checks. Run from a clean checkout."""
import re
from pathlib import Path
import hashlib
import sys
root = Path(__file__).resolve().parents[1]
bad = []
for p in root.rglob("*"):
    name = p.relative_to(root).as_posix()
    if ".git" in p.parts or "__pycache__" in p.parts or not p.is_file():
        continue
    if name == "logo.png" and not p.is_symlink():
        if hashlib.sha256(p.read_bytes()).hexdigest() != "73b04f49c5dd83157060cd5129ecb97d775f9aad56a3592a1c4d41ad40a4ff1b":
            bad.append(name)
        continue
    if p.is_symlink() or not (name in {".gitignore",".gitlab-ci.yml","install.py","scripts/check.py",
        "scripts/playback.py","examples/wall.example.yaml","examples/six-feed-wall.example.yaml",
        "docs/screenshots/example.svg","docs/screenshots/example-six.svg",
        "docs/screenshots/example-nine.svg"} or
        re.fullmatch(r"(?:docs/[\w/-]+|[\w-]+)\.md|tests/test_\w+\.py",name)):
        bad.append(name)
        continue
    s=p.read_text(encoding="utf8")
    if re.search(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)|-----BEGIN [A-Z ]+KEY|/home/[\w.-]+/|[A-Z]:\\Users\\|(?:[0-9a-f]{2}:){5}[0-9a-f]{2}",s,re.I):
        bad.append(name)
    for u in re.findall(r'rtsps?://([^\s"<>]+)',s):
        if not re.fullmatch(r"[a-z]+\.example\.invalid/demo",u):
            bad.append(name)
    if p.suffix==".md":
        for link in re.findall(r"\]\(([^)]+)\)",s):
            if not link.startswith(("https://","#")) and not (p.parent/link.split("#")[0]).is_file():
                bad.append(name)
if bad:
    sys.exit("Review files or broken links: "+", ".join(sorted(set(bad))))
print("Publication patterns and local links passed.")
