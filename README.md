# Ever struggle to find parking in LA? 

This is a live map of open metered parking in Los Angeles.
Bubbles show how many spots are open nearby and split apart as you zoom in, down to single
spaces you can click for rate, time limit and how long they've been open or taken.

- **Live data:** [LADOT Parking Meter Occupancy](https://data.lacity.org/Transportation/LADOT-Parking-Meter-Occupancy/e7h6-4a3e), refreshed every minute in the browser.
- **Locations, rates, limits:** [LADOT Metered Parking Inventory](https://data.lacity.org/Transportation/LADOT-Metered-Parking-Inventory/s49e-q6j2), joined by space ID and saved in `data/inventory.json`.
- **Map:** MapLibre GL with OpenFreeMap's Positron tiles, recolored.

## Files

| File | What it does |
| --- | --- |
| `index.html` | The whole site: map, panel, filters |
| `data/inventory.json` | The sensor-equipped meters with location, rate and time limit |
| `data/history.json` | Snapshots of every meter's state over the last 5 days |
| `scripts/collect.py` | Adds one snapshot to `history.json` and drops anything older than 5 days |
| `scripts/build_inventory.py` | Updates `inventory.json`: adds new meters, refreshes rates and limits, removes meters silent for 5 days |
| `.github/workflows/snapshot.yml` | Runs `collect.py` on GitHub, scheduled every 15 minutes (GitHub often runs it later) |
| `.github/workflows/meters.yml` | Runs `build_inventory.py` on GitHub once a day |
