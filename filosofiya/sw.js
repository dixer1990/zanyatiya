// Хранит файлы приложения «Философия науки» в телефоне, чтобы оно открывалось без интернета.
// Работает только внутри своей папки и трогает только свой запас (кэш) — «Учёт занятий» и другие приложения на этом адресе не затрагиваются.
const PREFIX = 'filosofiya-';
const CACHE = PREFIX + 'v1';
const FILES = ['./', './index.html', './data.js', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable.png'];

const fill = () => caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))));

self.addEventListener('install', e => { e.waitUntil(fill().then(() => self.skipWaiting())); });

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// страница просит проверить запас: если его стёрло другое приложение, собираем заново
self.addEventListener('message', e => {
  if (e.data === 'ensure') e.waitUntil(caches.has(CACHE).then(ok => ok ? caches.open(CACHE).then(c => c.match('./data.js')).then(m => m || fill()) : fill()).catch(() => {}));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin || !url.pathname.startsWith(new URL('./', self.registration.scope).pathname)) return;
  const key = req.mode === 'navigate' ? './index.html' : req;
  e.respondWith(
    caches.open(CACHE).then(async cache => {
      const cached = await cache.match(key, { ignoreSearch: true });
      const fresh = fetch(req, { cache: 'no-cache' }).then(res => {
        if (res && res.ok) cache.put(key, res.clone());
        return res;
      }).catch(() => null);
      if (cached) { e.waitUntil(fresh); return cached; }
      return (await fresh) || new Response('Нет сети', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
    })
  );
});
