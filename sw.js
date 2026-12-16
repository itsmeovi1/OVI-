/* OVI service worker: app-shell caching + offline fallback.
   The AniList API (graphql.anilist.co) is NEVER intercepted or cached here.
   API data is cached by the app itself (memory + localStorage, with TTLs). */
const VERSION = "3.0.0";
const SHELL_CACHE = `ovi-shell-${VERSION}`;
const IMG_CACHE = "ovi-img-v1";
const FONT_CACHE = "ovi-font-v1";
const KEEP = [SHELL_CACHE, IMG_CACHE, FONT_CACHE];
const SHELL = ["./", "./index.html", "./manifest.json", "./icons/icon-192.png", "./icons/icon-512.png",
  "./icons/icon-maskable-192.png", "./icons/icon-maskable-512.png", "./icons/apple-touch-icon.png"];
const IMG_LIMIT = 150;

const OFFLINE_HTML = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OVI is offline</title><body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#07030f;color:#f4eeff;font-family:system-ui,sans-serif;text-align:center;padding:24px">
<div><h1 style="font-size:40px;margin:0 0 8px;color:#c084fc">OVI</h1><p>You’re offline and the app files aren’t saved yet.<br>Reconnect once and reopen OVI.</p>
<button onclick="location.reload()" style="margin-top:16px;padding:12px 24px;border:0;border-radius:99px;background:#7c3aed;color:#fff;font-size:16px">Try again</button></div>`;

self.addEventListener("install", e => {
  e.waitUntil(caches.open(SHELL_CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => !KEEP.includes(k)).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

async function trim(name, max) {
  const c = await caches.open(name), keys = await c.keys();
  for (let i = 0; i < keys.length - max; i++) await c.delete(keys[i]);
}
async function staleWhileRevalidate(req, cacheName) {
  const c = await caches.open(cacheName), hit = await c.match(req);
  const net = fetch(req).then(res => { if (res && (res.ok || res.type === "opaque")) c.put(req, res.clone()); return res; }).catch(() => null);
  return hit || (await net) || Response.error();
}
async function cacheFirst(req, cacheName, limit) {
  const c = await caches.open(cacheName), hit = await c.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res && (res.ok || res.type === "opaque")) { c.put(req, res.clone()); if (limit) trim(cacheName, limit); }
    return res;
  } catch (e) { return Response.error(); }
}
async function networkFirst(req) {
  try {
    const res = await fetch(req, { cache: "no-cache" });
    if (res.ok) (await caches.open(SHELL_CACHE)).put(req, res.clone());
    return res;
  } catch (e) { return (await caches.match(req)) || Response.error(); }
}
async function navigate(req) {
  try {
    const res = await fetch(req);
    const p = new URL(req.url).pathname;
    if (res.ok && (p.endsWith("/") || p.endsWith("/index.html"))) (await caches.open(SHELL_CACHE)).put("./index.html", res.clone());
    return res;
  } catch (e) {
    return (await caches.match("./index.html")) || new Response(OFFLINE_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
  }
}

self.addEventListener("fetch", e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET") return;                       // POST (GraphQL) passes straight to the network
  if (url.hostname === "graphql.anilist.co") return;      // never touch the API
  // Never cache video/audio/subtitles or Range requests: streams must always come live from the authorized source.
  if (req.headers.has("range") || ["video", "audio", "track"].includes(req.destination)) return;
  if (url.origin === location.origin && url.pathname.endsWith("/sources.json")) return e.respondWith(networkFirst(req));
  if (req.mode === "navigate") return e.respondWith(navigate(req));
  if (url.origin === location.origin) return e.respondWith(staleWhileRevalidate(req, SHELL_CACHE));
  if (url.hostname === "fonts.googleapis.com" || url.hostname === "fonts.gstatic.com") return e.respondWith(staleWhileRevalidate(req, FONT_CACHE));
  if (req.destination === "image" && /(^|\.)anilist\.co$/.test(url.hostname)) return e.respondWith(cacheFirst(req, IMG_CACHE, IMG_LIMIT));
});
