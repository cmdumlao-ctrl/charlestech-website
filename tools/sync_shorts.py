"""Synchronize public Shorts metadata only; never download video media."""
import json
import re
import subprocess
import sys
from pathlib import Path

target = Path(__file__).resolve().parents[1] / "key-fob-videos.json"
channel = "https://www.youtube.com/@charlestech0227/shorts"
result = subprocess.run(
    [sys.executable, "-m", "yt_dlp", "--ignore-config", "--flat-playlist",
     "--skip-download", "--dump-single-json", "--playlist-end", "60",
     "--socket-timeout", "20", "--retries", "2", channel],
    capture_output=True, text=True, timeout=240, check=True)
data = json.loads(result.stdout)
entries = data.get("entries")
if not isinstance(entries, list):
    raise RuntimeError("No channel Shorts listing returned")
videos, seen = [], set()
for item in entries:
    if not isinstance(item, dict):
        continue
    ident = item.get("id", "")
    if not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", ident) or ident in seen:
        continue
    url = item.get("url", "")
    if not isinstance(url, str) or "/shorts/" not in url:
        continue
    seen.add(ident)
    title = item.get("title") or "CharlesTech Short"
    videos.append({"id": ident, "title": str(title)[:250]})
if not videos:
    raise RuntimeError("No verified Shorts entries returned; retaining existing catalogue")
target.write_text(json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Synced {len(videos)} Shorts from {channel}")
