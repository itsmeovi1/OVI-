# Configuring authorized video sources in OVI

OVI plays video **only** from `sources.json`, which you fill in with content you own or are licensed to stream.
It ships empty. Without entries, OVI shows official provider buttons (from AniList) and a clear
"No legal streaming source" message. OVI never guesses, scrapes or invents sources.

## 1. Get the rights first
Add a title only if you have a license, a distribution agreement, or you are the rights holder
(your own productions, Creative Commons / public-domain works you are allowed to host, or a partner agreement
that lets you stream in your own player). Do not add pirate sites, rips, or links to services that don't permit embedding.
OVI does not and must not bypass DRM, paywalls or regional restrictions.

## 2. Find the AniList ID
Open the title in OVI: the URL ends in `#title-<ID>`. That number is the key in `sources.json`.

## 3. Edit sources.json
```json
{
  "version": 1,
  "embedHosts": ["www.youtube-nocookie.com"],
  "titles": {
    "<ANILIST_ID>": {
      "provider": "Name of the licensor or your studio",
      "license": "Short statement, e.g. 'Licensed to Example Ltd. for web streaming, contract 2025-017'",
      "episodes": {
        "1": {
          "type": "hls",
          "url": "https://your-cdn.example/anime/ep1/master.m3u8",
          "poster": "https://your-cdn.example/anime/ep1/poster.jpg",
          "subtitles": [{ "label": "English", "lang": "en", "src": "https://your-cdn.example/anime/ep1/en.vtt" }]
        },
        "2": { "type": "mp4", "url": "media/ep2.mp4" },
        "3": { "type": "embed", "url": "https://www.youtube-nocookie.com/embed/VIDEO_ID" }
      }
    }
  }
}
```
(The values above are placeholders: replace them with your real, authorized URLs.)

| Field | Rules |
|---|---|
| `provider`, `license` | **Required.** Shown under the player as credit. Entries without them are ignored. |
| `type` | `hls` (.m3u8, played with hls.js), `mp4`, or `embed` (iframe). |
| `url` | `https://` only, or a relative path to a file on your own site. |
| `embed` hosts | Must be listed in `embedHosts`. Use only official, embeddable players you are permitted to use. Embeds are sandboxed. |
| `subtitles` | WebVTT (`.vtt`) only. Cross-origin files need CORS headers. |
| Episode keys | Episode numbers as strings: `"1"`, `"2"`... |

Invalid entries are skipped and reported in the browser console.

## 4. Validate and deploy
```
python validate_sources.py                 # checks the rules above
python validate_sources.py --check-urls    # also sends a HEAD request to each https URL
```
Deploy every file in the same folder over HTTPS: `index.html`, `manifest.json`, `sw.js`, `sources.json`, `icons/`.
Your video host must allow playback from your site's origin (CORS), and if you use a Content-Security-Policy,
allow `media-src`/`frame-src` for your video hosts and `script-src https://cdnjs.cloudflare.com` for hls.js
(or self-host hls.js and change the URL in `loadHls()`).

## How it behaves
* Episode with a source -> **Play** opens the in-app player (resume, subtitles, previous/next, autoplay next).
* Episode with an AniList provider link -> **Watch on {provider}** opens the official site in a new tab.
* Otherwise -> "No legal source", plus any title-level official links.
* "Watched" progress, resume positions and Continue Watching are stored only in this browser.
* The service worker never caches video, subtitles or Range requests, and always fetches `sources.json` fresh when online.
