"""Rebuild data/inventory.json: every meter in LADOT's live occupancy feed, joined to its
location, rate and time limit from the LADOT Metered Parking Inventory. Run it now and then;
meters with sensors change rarely."""
import json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "parking-map"}), timeout=120))
occ = get("https://data.lacity.org/resource/e7h6-4a3e.json?$limit=50000&$select=spaceid")
inv = get("https://data.lacity.org/resource/s49e-q6j2.json?$limit=100000")
by = {r["spaceid"]: r for r in inv if "latlng" in r}
out = sorted(
    [r["spaceid"], round(float(r["latlng"]["latitude"]), 6), round(float(r["latlng"]["longitude"]), 6),
     r.get("blockface", ""), r.get("raterange", ""), r.get("timelimit", ""), r.get("ratetype", ""), r.get("metertype", "")]
    for r in (by.get(o["spaceid"]) for o in occ) if r
)
json.dump({"fields": ["id", "lat", "lng", "block", "rate", "limit", "rateType", "meterType"], "spaces": out},
          open(os.path.join(ROOT, "data", "inventory.json"), "w"), separators=(",", ":"))
print(len(out), "meters")
