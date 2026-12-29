"""Bring data/inventory.json up to date with the meters that actually report.

Adds meters that are in LADOT's live occupancy feed but not in the list, refreshes every meter's
location, rate and time limit, and removes meters that have gone silent. A meter counts as silent
only if it is missing from the feed now AND has no reading in any snapshot in data/history.json
(the last 5 days), because sensors often drop out for a few hours and come back.

If the city's data looks broken, it stops with an error and leaves the list alone.
.github/workflows/meters.yml runs this once a day.
"""
import json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, "data", "inventory.json")
HIST = os.path.join(ROOT, "data", "history.json")
FEED_URL = "https://data.lacity.org/resource/e7h6-4a3e.json?$limit=50000&$select=spaceid"
CITY_URL = "https://data.lacity.org/resource/s49e-q6j2.json?$limit=100000"
FIELDS = ["id", "lat", "lng", "block", "rate", "limit", "rateType", "meterType"]

MIN_FEED = 0.5            # stop if the feed has fewer meters than this share of the list
MAX_REMOVED = 0.25        # stop if more than this share of the list would be removed
MIN_SNAPSHOTS = 5         # remove nothing until the history has this many snapshots...
MIN_SPAN = 3 * 86400      # ...covering at least this many seconds


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "parking-map"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def city_row(r):
    """One row of the city's meter inventory in our format, or None if it has no usable location."""
    try:
        lat, lng = round(float(r["latlng"]["latitude"]), 6), round(float(r["latlng"]["longitude"]), 6)
    except (KeyError, TypeError, ValueError):
        return None
    if not (33.6 < lat < 34.45 and -118.95 < lng < -117.95):  # the map's bounds in index.html
        return None
    return [r["spaceid"], lat, lng, r.get("blockface", ""), r.get("raterange", ""),
            r.get("timelimit", ""), r.get("ratetype", ""), r.get("metertype", "")]


def silent_ids(hist):
    """Meters with no reading in any saved snapshot. Empty if there is too little history to judge."""
    snaps = hist["snaps"]
    if len(snaps) < MIN_SNAPSHOTS or snaps[-1][0] - snaps[0][0] < MIN_SPAN:
        return set()
    return {i for n, i in enumerate(hist["ids"]) if all(s[n] == "U" for _, s in snaps)}


def update(old, feed, city, hist):
    """Return (new rows, added ids, removed ids, refreshed ids). Raises ValueError if the data looks broken."""
    if not feed or len(feed) < MIN_FEED * len(old):
        raise ValueError(f"the live feed has only {len(feed)} meters, but the list has {len(old)}")
    removed = {i for i in old if i not in feed} & silent_ids(hist)
    if len(removed) > MAX_REMOVED * len(old):
        raise ValueError(f"this would remove {len(removed)} of {len(old)} meters")
    new = {i: city.get(i, row) for i, row in old.items() if i not in removed}
    added = {i for i in feed if i not in old and i in city}
    new.update((i, city[i]) for i in added)
    refreshed = {i for i in new if i in old and new[i] != old[i]}
    return sorted(new.values()), added, removed, refreshed


def main():
    old = {r[0]: r for r in load(INV, {"spaces": []})["spaces"]}
    feed = {r["spaceid"] for r in fetch(FEED_URL) if r.get("spaceid")}
    city = {row[0]: row for row in map(city_row, fetch(CITY_URL)) if row}
    hist = load(HIST, {"ids": [], "snaps": []})
    try:
        rows, added, removed, refreshed = update(old, feed, city, hist)
    except ValueError as e:
        sys.exit(f"Stopped, inventory.json not changed: {e}")
    if added or removed or refreshed:
        with open(INV, "w") as f:
            json.dump({"fields": FIELDS, "spaces": rows}, f, separators=(",", ":"))
    print(f"{len(rows)} meters: {len(added)} added, {len(removed)} removed, {len(refreshed)} refreshed; "
          f"{len(old.keys() - feed - removed)} missing now but kept, "
          f"{len(feed - city.keys())} in the feed without a location")


if __name__ == "__main__":
    main()
