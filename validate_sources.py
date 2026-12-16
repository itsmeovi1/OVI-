#!/usr/bin/env python3
"""Validate sources.json before deploying.  Usage: python validate_sources.py [sources.json] [--check-urls]
Applies the same rules as the app: provider + license required, https (or same-site relative paths) only,
embed hosts must be listed in embedHosts, subtitles must be .vtt."""
import json, re, sys, urllib.request
from urllib.parse import urlparse

path = next((a for a in sys.argv[1:] if not a.startswith("--")), "sources.json")
check = "--check-urls" in sys.argv
cfg = json.load(open(path, encoding="utf-8"))
hosts, errors, urls = set(cfg.get("embedHosts", [])), [], []

def ok_url(u, embed=False):
    if not isinstance(u, str) or not u: return False
    if re.match(r"^(//|[a-z][a-z0-9+.-]*:)", u, re.I):
        p = urlparse(u)
        return p.scheme == "https" and (not embed or p.hostname in hosts)
    return not embed

for tid, t in cfg.get("titles", {}).items():
    if not tid.isdigit(): errors.append(f"title key '{tid}' must be an AniList ID"); continue
    if not t.get("provider") or not t.get("license"): errors.append(f"{tid}: provider and license are required")
    for n, e in t.get("episodes", {}).items():
        where = f"{tid} ep {n}"
        if not n.isdigit(): errors.append(f"{where}: episode key must be a number")
        if e.get("type") not in ("hls", "mp4", "embed"): errors.append(f"{where}: type must be hls, mp4 or embed")
        elif not ok_url(e.get("url"), e["type"] == "embed"): errors.append(f"{where}: bad url (https required; embeds need an allowed host)")
        else: urls.append((where, e["url"]))
        for s in e.get("subtitles", []):
            if not ok_url(s.get("src")) or not re.search(r"\.vtt(\?|$)", s.get("src", ""), re.I): errors.append(f"{where}: subtitle must be a .vtt https/relative url")

if check:
    for where, u in urls:
        if not u.startswith("https://"): continue
        try:
            code = urllib.request.urlopen(urllib.request.Request(u, method="HEAD"), timeout=10).status
            if code >= 400: errors.append(f"{where}: {u} returned {code}")
        except Exception as ex: errors.append(f"{where}: {u} unreachable ({ex})")

print("\n".join("ERROR " + e for e in errors) or f"OK: {sum(len(t.get('episodes', {})) for t in cfg.get('titles', {}).values())} episode source(s) valid")
sys.exit(1 if errors else 0)
