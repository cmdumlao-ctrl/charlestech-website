"""Report website asset sizes; budgets flag regressions, not actual network speed."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
rows=[]
for f in sorted(ROOT.rglob("*")):
    if not f.is_file() or ".git" in f.parts: continue
    if f.suffix.lower() not in (".html",".css",".js",".svg",".webp",".png",".json"): continue
    if f.relative_to(ROOT).as_posix().startswith("artwork/artwork/"): continue
    rows.append({"path":f.relative_to(ROOT).as_posix(),"bytes":f.stat().st_size})
budgets={"index.html":350000,"smart-key-fob.html":180000,"alcantara-gallery.js":25000,"shorts-gallery.js":35000}
errors=[r["path"] for r in rows if r["path"] in budgets and r["bytes"]>budgets[r["path"]]]
print("Largest website assets:")
for r in sorted(rows,key=lambda x:x["bytes"],reverse=True)[:12]: print(f'{r["bytes"]:>9,} bytes  {r["path"]}')
print("Total checked assets:",len(rows))
print("Core asset budget violations:",len(errors))
for path in errors: print("FAIL:",path)
raise SystemExit(bool(errors))
