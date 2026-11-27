from django.http import HttpResponse, JsonResponse
from django.templatetags.static import static
from django.views.decorators.cache import never_cache

THEME = "#2e7d32"


def manifest(request):
    data = {
        "name": "Expense Tracker",
        "short_name": "Expenses",
        "description": "Track expenses, budgets and spending charts.",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": THEME,
        "icons": [
            {"src": static("pwa/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("pwa/icon-512.png"), "sizes": "512x512", "type": "image/png"},
            {"src": static("pwa/icon-512.png"), "sizes": "512x512", "type": "image/png",
             "purpose": "maskable"},
        ],
    }
    return JsonResponse(data, content_type="application/manifest+json")


SERVICE_WORKER_JS = """
const CACHE = "expense-tracker-static-v1";

const OFFLINE_HTML = `<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Offline - Expense Tracker</title>
<style>body{font-family:sans-serif;text-align:center;padding:3rem 1rem;color:#333}h1{color:#2e7d32}</style>
</head><body><h1>You are offline</h1>
<p>Expense Tracker needs a connection. Check your internet and try again.</p>
<button onclick="location.reload()">Retry</button></body></html>`;

self.addEventListener("install", () => self.skipWaiting());

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  // Pages: always try the network; show the offline page if it fails
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req).catch(() => new Response(OFFLINE_HTML, {
        headers: { "Content-Type": "text/html; charset=utf-8" },
      }))
    );
    return;
  }

  // Static files: network first, cached copy when offline
  const url = new URL(req.url);
  if (url.origin === self.location.origin && url.pathname.startsWith("/static/")) {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put(req, copy));
          }
          return res;
        })
        .catch(() => caches.match(req))
    );
  }
});
"""


@never_cache
def service_worker(request):
    return HttpResponse(SERVICE_WORKER_JS, content_type="application/javascript")
