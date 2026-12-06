#!/usr/bin/env python3
"""Static CharlesTech website audit; no external Python dependencies."""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
errors = []
warnings = []
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.duplicates = []
        self.links = []
        self.viewport = False
        self.title = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ident = attrs.get("id")
        if ident:
            if ident in self.ids: self.duplicates.append(ident)
            self.ids.add(ident)
        if tag == "title": self.title = True
        if tag == "meta" and attrs.get("name") == "viewport": self.viewport = True
        for key in ("href", "src"):
            if attrs.get(key): self.links.append(attrs[key])

# Owner tooling must not be republished on GitHub Pages or in public builds.
private_names = {"developer.html", "release-analytics.js", "release-analytics.css",
                 "screenshot-manager.js", "screenshot-manager.css",
                 "application-publishing.js", "provider-review.js"}
for f in ROOT.rglob("*"):
    if any(part in f.relative_to(ROOT).parts for part in (".git", "cloudflare-dist")):
        continue
    if f.is_file() and f.name in private_names:
        errors.append(f"Owner-only toolkit asset in public source: {f.relative_to(ROOT)}")
pages = {}
for f in sorted(ROOT.rglob("*.html")):
    if any(part in f.relative_to(ROOT).parts for part in (".git", "cloudflare-dist")): continue
    p = Page()
    source = f.read_text(encoding="utf-8")
    p.feed(source)
    pages[f.resolve()] = p
    if not p.title or not p.viewport:
        errors.append(f"{f.relative_to(ROOT)}: missing title or viewport")
    for ident in p.duplicates:
        errors.append(f"{f.relative_to(ROOT)}: duplicate ID {ident}")
    if shutil.which("node"):
        for attrs, js in re.findall(r"<script\b([^>]*)>([\s\S]*?)</script>", source, re.I):
            if "application/ld+json" in attrs:
                try: json.loads(js)
                except ValueError: errors.append(f"{f.relative_to(ROOT)}: invalid structured data")
                continue
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "check.js"
                path.write_text(js, encoding="utf-8")
                proc = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
                if proc.returncode: errors.append(f"{f.relative_to(ROOT)}: JavaScript syntax error: {proc.stderr}")
for f, p in pages.items():
    for link in p.links:
        u = urlsplit(link)
        if Path(unquote(u.path)).name in private_names:
            errors.append(f"{f.relative_to(ROOT)}: public link to owner toolkit asset {link}")
        if u.scheme or u.netloc or not u.path and not u.fragment: continue
        target = (f.parent / unquote(u.path)).resolve() if u.path else f
        if target.is_dir(): target = target / "index.html"
        if not target.is_relative_to(ROOT) or not target.exists():
            errors.append(f"{f.relative_to(ROOT)}: missing local target {link}")
        elif u.fragment and target in pages and not u.fragment.startswith("app/") and u.fragment not in pages[target].ids:
            errors.append(f"{f.relative_to(ROOT)}: missing fragment {link}")
try:
    cfg = json.loads((ROOT / "site-config.json").read_text(encoding="utf-8"))
    for key in ("advertising", "contact", "screenshots", "featured", "news", "requirements"):
        if key not in cfg: errors.append(f"Configuration missing {key}")
    for key in cfg.get("featured", []):
        if not (ROOT / "apps" / (key + ".html")).is_file(): errors.append(f"Unknown featured app: {key}")
    for paths in cfg.get("screenshots", {}).values():
        for name in paths:
            target = (ROOT / name).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file(): errors.append(f"Missing screenshot: {name}")
except Exception as exc:
    errors.append(f"Invalid configuration: {exc}")
try:
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)
    base = "https://cmdumlao-ctrl.github.io/charlestech-website/"
    for loc in urls:
        url = loc.text or ""
        if not url.startswith(base): errors.append(f"Unexpected sitemap URL: {url}"); continue
        target = ROOT / (url[len(base):] or "index.html")
        if target.is_dir(): target = target / "index.html"
        if not target.is_file(): errors.append(f"Missing sitemap target: {url}")
except Exception as exc:
    errors.append(f"Invalid sitemap: {exc}")
# Keep the resource center synchronized with the registered catalogue.
try:
    resource = Page()
    resource.feed((ROOT / "application-resource-center.html").read_text(encoding="utf-8"))
    catalogue = json.loads((ROOT / "application-catalogue.json").read_text(encoding="utf-8"))
    for app in catalogue["applications"]:
        if app["id"] not in resource.ids: errors.append(f"Missing resource guide: {app['id']}")
except Exception as exc:
    errors.append(f"Resource center validation failed: {exc}")
# Validate dynamic image paths, not just HTML links.
for slug in ("yellow-brown","red","purple","navy-blue","light-blue","green","dark-gray","dark-blue","coffee-brown","brown","black"):
    asset = ROOT / "artwork" / "alcantara" / (slug + ".webp")
    if not asset.is_file(): errors.append(f"Missing Alcantara image: {asset.name}")
    elif asset.read_bytes()[:4] != b"RIFF" or asset.read_bytes()[8:12] != b"WEBP": errors.append(f"Invalid WebP: {asset.name}")
if shutil.which("node"):
    for path in ROOT.glob("*.js"):
        proc = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
        if proc.returncode: errors.append(f"{path.name}: {proc.stderr}")
# Verify social sharing images whenever present. Missing generated assets are a warning
# while the separate social-card generation workflow publishes them.
import struct
for slug in ("app-center","services","smart-key-fob","videos","computer-repair","laser-engraving", *sorted(p.stem for p in (ROOT/"apps").glob("*.html"))):
    asset = ROOT / "artwork" / "social" / (slug + ".png")
    if not asset.is_file():
        warnings.append(f"Social card awaiting generation: {asset.name}")
        continue
    data = asset.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", data[16:24]) != (1200,630):
        errors.append(f"Invalid social card: {asset.name}")
    if len(data) > 500_000: warnings.append(f"Large social card: {asset.name}")

# Check security baseline on public HTML pages (404 is a minimal static fallback).
for f in pages:
    if f.name == "404.html": continue
    source = f.read_text(encoding="utf-8")
    if 'Content-Security-Policy' not in source:
        warnings.append(f"{f.relative_to(ROOT)}: missing CSP meta policy")
    if 'name="referrer"' not in source:
        warnings.append(f"{f.relative_to(ROOT)}: missing explicit referrer policy")
# Public phone and SMS links must use the same authorized contact number.
for name in ("index.html","contact.html","smart-key-fob.html","services.html","computer-repair.html","laser-engraving.html","videos.html"):
    page = (ROOT / name).read_text(encoding="utf-8")
    for scheme in ("tel","sms"):
        if f'href="{scheme}:+16472671750"' not in page:
            errors.append(f"{name}: missing {scheme} inquiry link")
if not shutil.which("node"): warnings.append("Node.js unavailable; JavaScript syntax checks skipped.")
print(f"Inspected {len(pages)} HTML pages.")
for warning in warnings: print("WARNING:", warning)
for error in errors: print("FAIL:", error)
print(f"{len(errors)} static audit errors.")
raise SystemExit(bool(errors))
