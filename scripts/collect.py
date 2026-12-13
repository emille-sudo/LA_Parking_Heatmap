"""Save one snapshot of LADOT meter occupancy into data/history.json, keeping the last 5 days.

Each snapshot is one character per space, in the order of history["ids"]:
O = occupied, V = vacant, U = unknown or missing. Run it every 15 minutes
(the GitHub Actions workflow in .github/workflows/snapshot.yml does this).
"""
import json, os, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, "data", "inventory.json")
HIST = os.path.join(ROOT, "data", "history.json")
URL = "https://data.lacity.org/resource/e7h6-4a3e.json?$limit=50000&$select=spaceid,occupancystate"
KEEP = 5 * 86400 + 3600

ids = [row[0] for row in json.load(open(INV))["spaces"]]
req = urllib.request.Request(URL, headers={"User-Agent": "parking-map-snapshot"})
rows = json.load(urllib.request.urlopen(req, timeout=60))
state = {r["spaceid"]: r.get("occupancystate", "") for r in rows}
code = {"OCCUPIED": "O", "VACANT": "V"}

try:
    hist = json.load(open(HIST))
except (OSError, ValueError):
    hist = {"ids": ids, "snaps": []}

if hist["ids"] != ids:  # inventory changed: re-map old snapshots onto the new order
    old = {i: n for n, i in enumerate(hist["ids"])}
    hist["snaps"] = [[t, "".join(s[old[i]] if i in old else "U" for i in ids)] for t, s in hist["snaps"]]
    hist["ids"] = ids

now = int(time.time())
hist["snaps"].append([now, "".join(code.get(state.get(i), "U") for i in ids)])
hist["snaps"] = [s for s in hist["snaps"] if now - s[0] <= KEEP]

with open(HIST, "w") as f:
    json.dump(hist, f, separators=(",", ":"))
print(f"saved snapshot {now}: {len(hist['snaps'])} kept")
