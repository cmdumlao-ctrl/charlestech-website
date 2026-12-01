"""Cache monochrome manufacturer symbols from Simple Icons, with attribution.
Unlisted or unavailable logos retain the text fallback. No fabricated logos."""
import json
import pathlib
import urllib.request
import xml.etree.ElementTree as ET
import re

root = pathlib.Path(__file__).resolve().parents[1]
folder = root / "car-logos"
folder.mkdir(exist_ok=True)
mapping = json.loads((root / "vehicle-logo-map.json").read_text())
available = {}
for name, slug in mapping.items():
    path = folder / (slug + ".svg")
    if not path.exists():
        url = "https://cdn.simpleicons.org/" + slug
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "CharlesTech website logo catalogue"})
            with urllib.request.urlopen(req, timeout=12) as response:
                raw = response.read(100000)
            node = ET.fromstring(raw)
            if node.tag != "{http://www.w3.org/2000/svg}svg":
                raise ValueError("Not SVG")
            # Rebuild only path geometry: no scripts, events, foreign objects or external resources.
            paths = [p.attrib["d"] for p in node.iter() if p.tag == "{http://www.w3.org/2000/svg}path" and "d" in p.attrib]
            if not paths or any(not re.fullmatch(r"[0-9eE.,+\\-\\sMmLlHhVvCcSsQqTtAaZz]+", p) for p in paths):
                raise ValueError("Unexpected geometry")
            svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>'+slug+'</title>'+''.join('<path fill="#172b40" d="'+p+'"/>' for p in paths)+'</svg>'
            path.write_text(svg, encoding="utf-8")
        except Exception as exc:
            print(f"{name}: logo unavailable ({exc})")
    if path.exists():
        available[name] = slug
(folder / "available.json").write_text(json.dumps(available, indent=2)+"\n")
print(f"Cached {len(available)} manufacturer symbols out of {len(mapping)}")
if not available:
    raise SystemExit("No logos retrieved")
