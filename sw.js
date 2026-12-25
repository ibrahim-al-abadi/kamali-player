/* Keeps the app itself on the phone so it opens at once, also offline. The lessons are never stored: they stream.
   tools/dist.py replaces dev with a hash of the files, so each new version is fetched whole and swapped in together. */
const V = 'kamali-dev', SHELL = ['./', 'style.css', 'data.js', 'maghamsi.js', 'nabulsi.js', 'shaarawi.js', 'ayman.js', 'art.js', 'app.js', ...['arabic', 'latin'].flatMap(s => [400, 600, 700].map(w => `fonts/plex-${s}-${w}.woff2`)), 'manifest.webmanifest', 'icons/180.png', 'icons/192.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('kamali-') && x !== V).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return; // audio and YouTube go straight to the network
  e.respondWith((async () => {
    const c = await caches.open(V), key = e.request.mode === 'navigate' ? './' : e.request, hit = await c.match(key); if (hit) return hit;
    const r = await fetch(e.request); if (r.ok && r.status === 200 && u.pathname.includes('/covers/')) c.put(key, r.clone()); return r;
  })());
});
