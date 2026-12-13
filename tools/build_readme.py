"""Builds README.md from README.template.md + links.json.
A banner becomes clickable only when links.json has a verified URL for it (demo wins over repo)."""
import json, os, re
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
links = json.load(open(os.path.join(root, "links.json")))
tpl = open(os.path.join(root, "README.template.md"), encoding="utf-8").read()
def sub(m):
    key, fn, alt = m.group(1), m.group(2), m.group(3)
    lk = links.get(key, {}); url = lk.get("demo") or lk.get("repo")
    img = f'<img src="assets/{fn}" width="100%" alt="{alt}">'
    return f'<a href="{url}">{img}</a>' if url else img
out = re.sub(r"\{\{BANNER ([^|]+)\|([^|]+)\|([^}]+)\}\}", sub, tpl)
open(os.path.join(root, "README.md"), "w", encoding="utf-8").write(out)
print("README.md built;", sum(1 for k, v in links.items() if v.get("repo") or v.get("demo")), "banner(s) linked")
