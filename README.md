# OVI 3.0 – Your Anime Universe

Installable anime discovery and watch app (PWA). Catalog data from AniList. Video plays only from authorized
sources you configure in `sources.json` (shipped empty).

## Deploy on Netlify Drop
1. Unzip this archive (the files must end up directly inside one folder, with `index.html` at its top level).
2. Open https://app.netlify.com/drop and drag the **folder** (or the ZIP itself) onto the page.
3. Open the `https://….netlify.app` address Netlify gives you.

## Install on Android (Chrome)
Open the site, wait a few seconds for the "Install OVI" banner (or Chrome menu ⋮ → Install app / Add to Home screen).
The app then opens full-screen from its home-screen icon.

## Files
| File | Purpose |
|---|---|
| `index.html` | The app (UI, AniList client, player, watchlist, profile) |
| `manifest.json` | PWA manifest (name, colors, icons, shortcuts) |
| `sw.js` | Service worker: app-shell cache, offline fallback. Never caches the AniList API or video |
| `sources.json` | Authorized video sources. Empty by default. See `SOURCES.md` |
| `SOURCES.md` | How to configure authorized sources |
| `icons/` | App icons (192, 512, maskable, Apple touch icon) |
| `_headers` | Netlify cache headers (keeps updates fresh) |
| `make_icons.py`, `validate_sources.py` | Optional tools (not needed to run the site) |
