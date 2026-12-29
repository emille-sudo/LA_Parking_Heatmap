# LA parking map

A live map of open metered parking in LA, drawn from LADOT's street sensors: numbered bubbles split
into single spaces as you zoom in. It's Emi's personal portfolio piece, and visitors should see where
they can park within 5 seconds.

## Commands
There is nothing to install, build or lint, and there are no tests. Python scripts use only the standard library.
- Run the site: `python3 -m http.server 8766`, then open http://localhost:8766 (ran it, works).
  Opening `index.html` as a file fails, because it fetches `data/*.json`.
- `python3 scripts/collect.py` adds a snapshot to `data/history.json` (ran it in a copy, works).
- `python3 scripts/build_inventory.py` adds, refreshes and removes meters in `data/inventory.json` (ran it in a copy, works).
- To try either script, copy `scripts/` and `data/` to a temp folder and run it there.

## Where things live
- `index.html` is the whole site: styles, markup and script.
- `data/inventory.json` is the saved meter list. Only status is live, fetched by the browser each minute:
  open, taken or "No signal" (`s` is -1: the feed says UNKNOWN or has no row; about 10% of meters on 2026-12-28).
  Emi chose to hide "No signal" meters on the map and in the totals until they report again.
- Both data files belong to GitHub jobs that commit to `main`: `snapshot.yml` writes `history.json` all day,
  `meters.yml` writes `inventory.json` once a day.
- Live site: https://emille-sudo.github.io/LA_Parking_Heatmap/ (GitHub Pages, from `main`). The repo is public.

## Done means
After any change to `index.html`:
1. You looked at it in the browser in landscape and portrait. Layout follows screen shape, not width.
   If you touched the bubbles, also drag and zoom the map and watch for jiggle.
2. The big number and "Last updated" fill in with live data.
3. The console has no errors.
4. Your part of `git diff` is only what Emi asked for. Run `git status` before you start: there may be earlier
   uncommitted work. Leave it alone, and stage only your own files.
5. Emi has looked at it on their phone. Before a push, that's `http://<Mac's Wi-Fi IP>:8766` on the same Wi-Fi.
   You can't do this one, so leave the server running and say it's still open.

## Ask me first
- Committing or pushing. Emi previews first, then says "push". A push to `main` updates the live site.
- Any visual or behavior change Emi didn't ask for. Suggest it in words and leave the code alone. If a requested change
  has an unavoidable side effect, such as a different total, go ahead and tell Emi.
- Changing the rules in `build_inventory.py`. It removes a meter only if it's missing from the feed now and silent in
  every saved snapshot (about 5 days).

## Never
- Never slip in extras, even good ones or bug fixes: report those instead. This is Emi's biggest worry, and here it
  beats the general "fix obvious problems" rule. The look is settled: colors, fonts, margins,
  flat straight-down map, bubbles that don't animate, and a panel docked left (landscape) or bottom (portrait)
  that starts open. If Emi asks to change one of these, do it, and mention the earlier choice.
- Never bring back what Emi removed: 3D buildings or tilt, address search, "Use my location".
- Never put a CSS `transition`, `transform`, `scale` or `translate` on `.bub`. MapLibre positions bubbles with an inline
  `transform`, so these make them jiggle or shift. If Emi asks for bubble motion, animate a child element inside `.bub`,
  and move the number into it, because `drawBubbles` resets `textContent` on every frame. The leftover `.bub:hover`
  rule does nothing, since the inline style wins.
- Never run the data scripts inside the project. The data files change on GitHub, so a local edit
  causes merge conflicts.
- Never delete a meter from `inventory.json` just because it's missing from the feed right now. Sensors drop out for
  hours and come back.
- Never push without pulling first, because the jobs keep adding commits. After committing, run
  `git pull --rebase --autostash && git push`. Plain `--rebase` stops if other files have uncommitted edits.
- Never put a token or key in the repo or the chat. The repo is public.
- Never read the feed's `eventtime` as local time. It's UTC with no "Z", so 8 PM there is noon in LA.
- Never hide the map credits. OpenStreetMap's license requires them.

## Looks wrong but isn't
- "History is still being collected" often shows. The comparison needs a snapshot from an earlier day within 45 minutes
  of the current time, and GitHub runs the 15-minute job only about every 5 hours.
- Koreatown is empty: it has no live sensors. Most are in Downtown and Hollywood.
- There's no parallel vs. straight-in filter: the city's data doesn't include it, and Emi chose to drop it.

## Not settled yet
- Outside timer: Emi wants cron-job.org to trigger the snapshot job every 15 minutes. As of 2026-12-28 it isn't set up.
  Emi creates the token and the account.
- The daily meter job was pushed 2026-12-28 after passing in a local copy. Check the Actions tab or the log for an
  "Update meter list" commit to see whether it has worked on GitHub yet.
- Known bug, reported and not fixed: `refresh()` only updates meters in the response, so one that drops out of the feed
  keeps its last open/taken status in an open tab until reload.

## Read when needed
- `README.md`: the public description and data source links. Update it when a feature or file changes.
