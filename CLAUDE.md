# slay-ride-2026

Trip page for Slay Ride IV, a two-day motorcycle ride near Phoenix (Dec 18 and 19, 2026). Meant for GitHub Pages at https://andrewsouth.github.io/slay-ride-2026/ and the travel atlas (`../travel`).

- Edit stops in `data/trip.json` and page text in `build.py`, then run `python3 build.py` and commit the built `index.html`. Styles are in `style.css` (based on `thailand-moto-loop`).
- **This site is public.** Never add the house address, rider or family names, clock times, the van plan, meeting points, or prices. `map/route.js` is trimmed so the lines stop 3 miles from downtown Gilbert; keep it that way.
- Photos must be openly licensed (Wikimedia Commons) and listed in `images/credits.json`. The private maps use some photos with no public license; don't copy those here.
- Private maps (with times, address, and all photos) and the Gaia GPX files are in `My Drive/Personal/Slay Ride IV/`. Don't publish them.
- `trip.json` is the travel atlas card: run `./travel add ../slay-ride-2026` from `../travel` once the site is live.
- `gpx/` holds the public Gaia files, written by `build.py` from `map/route.js`, `data/triangle-legs.json` and `data/trip.json` (trimmed, no times). Never replace them with the private Gaia files from Drive.
