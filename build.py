#!/usr/bin/env python3
"""Assemble site/index.html: template + inlined engine.js + inlined data.json."""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
tpl = (ROOT / "build" / "template.html").read_text(encoding="utf-8")
engine = (ROOT / "engine" / "engine.js").read_text(encoding="utf-8")
themes = json.loads((ROOT / "site" / "themes.json").read_text(encoding="utf-8"))
data = json.loads((ROOT / "site" / "data.json").read_text(encoding="utf-8"))

if "</script" in engine.lower():
    sys.exit("engine contains </script> — cannot inline naively")

out = tpl.replace("/*__ENGINE__*/", engine)
out = out.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
out = out.replace("/*__THEMES__*/", json.dumps(themes, ensure_ascii=False, separators=(",", ":")))

gist_file = ROOT / "site" / "gist_url.txt"
gist = gist_file.read_text(encoding="utf-8").strip() if gist_file.exists() else "https://gist.github.com/Natetgmaxwell"
out = out.replace("/*__GIST__*/", gist)
target = ROOT / "site" / "index.html"
target.write_text(out, encoding="utf-8")
print(f"wrote {target} ({target.stat().st_size/1024:.1f} KB)")
print("slides:", len(re.findall(r'<section class="slide', out)))
print("placeholders left:", out.count("__ENGINE__"), out.count("__DATA__"))
