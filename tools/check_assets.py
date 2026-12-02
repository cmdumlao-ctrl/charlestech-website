"""Report website asset sizes; budgets flag regressions, not actual network speed."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
rows=[]
for f in sorted(ROOT.rglob("*")):
    if not f.is_file() or any(part in f.relative_to(ROOT).parts for part in (".git", "cloudflare-dist")): continue
    if f.suffix.lower() not in (".html",".css",".js",".svg",".webp",".png",".json"): continue
    if f.relative_to(ROOT).as_posix().startswith("artwork/artwork/"): continue
    rows.append({"path":f.relative_to(ROOT).as_posix(),"bytes":f.stat().st_size})
budgets={"index.html":100000,"smart-key-fob.html":100000,"alcantara-gallery.js":15000,"shorts-gallery.js":15000,"privacy-center.js":12000,"social-share.js":12000,"app-detail.css":12000,"app-downloads.js":15000,"app-gallery.js":12000,"release-analytics.js":12000,"screenshot-manager.js":12000,"application-publishing.js":12000,"provider-review.js":10000}
for r in rows:
    if r["path"].startswith("artwork/alcantara/") and r["path"].endswith(".svg"): budgets[r["path"]]=100000
    if r["path"].startswith("artwork/social/"): budgets[r["path"]]=350000
errors=[r["path"] for r in rows if r["path"] in budgets and r["bytes"]>budgets[r["path"]]]
print("Largest website assets:")
for r in sorted(rows,key=lambda x:x["bytes"],reverse=True)[:12]: print(f'{r["bytes"]:>9,} bytes  {r["path"]}')
print("Total checked assets:",len(rows))
print("Core asset budget violations:",len(errors))
for path in errors: print("FAIL:",path)
raise SystemExit(bool(errors))
