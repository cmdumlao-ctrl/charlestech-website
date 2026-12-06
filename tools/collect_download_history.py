"""Record public GitHub installer counters, never estimated or partial snapshots."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
def get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "CharlesTech-download-history"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)

def collect(apps, fetch=get):
    assets = {}
    for repo in sorted({a["repository"] for a in apps}):
        for page in range(1, 6):
            releases = fetch(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
            if not isinstance(releases, list):
                raise ValueError("Invalid release response")
            for r in releases:
                if r.get("draft") or r.get("prerelease"):
                    continue
                tag = r.get("tag_name", "")
                app = next((a for a in apps if a["repository"] == repo and tag.startswith(a["id"] + "-v")), None)
                if not app:
                    continue
                for a in r.get("assets", []):
                    name = a.get("name", "")
                    platform = "Android" if name.lower().endswith(".apk") else "Windows" if name.lower().endswith((".exe", ".msi")) else None
                    if not platform or a.get("state") != "uploaded":
                        continue
                    if not isinstance(a.get("size"), int) or a["size"] <= 0:
                        raise ValueError("Invalid installer size")
                    if not a.get("browser_download_url", "").startswith(f"https://github.com/{repo}/releases/download/{quote(tag, safe='')}/"):
                        raise ValueError("Invalid installer URL")
                    count, aid = a.get("download_count"), a.get("id")
                    if type(count) is not int or count < 0 or type(aid) is not int or aid <= 0:
                        raise ValueError("Incomplete installer counter or identity")
                    key = f"{repo}/{aid}"
                    identity = f"{tag}/{name}/{a['size']}/{a.get('digest') or 'no-digest'}"
                    row = [key, app["id"], platform, count, identity]
                    if key in assets and assets[key] != row:
                        raise ValueError("Conflicting asset observation")
                    assets[key] = row
            if len(releases) < 100:
                break
        else:
            raise ValueError("Incomplete release pagination")
    if not assets:
        raise ValueError("No installer assets returned; refusing to record empty snapshot")
    return [assets[k] for k in sorted(assets)]

def main():
    path = ROOT / "download-history.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    apps = json.loads((ROOT / "application-catalogue.json").read_text(encoding="utf-8"))["applications"]
    assets = collect(apps)
    now = dt.datetime.now(dt.timezone.utc)
    date = now.date().isoformat()
    if any(o["date"] == date for o in data["observations"]):
        print("UTC date already recorded; preserving first observation")
        return
    data["observations"].append({"date": date, "observed_at": now.isoformat(timespec="seconds"), "assets": assets})
    data["observations"] = sorted(data["observations"], key=lambda o: o["date"])[-120:]
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Recorded {len(assets)} public installer counters")

if __name__ == "__main__":
    main()
