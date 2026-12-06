// «Философия» переехала на /filosofiya/. Этот помощник убирает старую копию и отправляет на новый адрес.
// Общий запас 'filosofiya-v1' не удаляем целиком: в нём лежит и новое приложение — чистим только старые адреса.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  const old = new URL('./', self.registration.scope).pathname;
  for (const name of await caches.keys()) {
    if (!name.startsWith('filosofiya-')) continue;
    const c = await caches.open(name);
    for (const req of await c.keys()) if (new URL(req.url).pathname.startsWith(old)) await c.delete(req);
  }
  await self.registration.unregister();
  for (const cl of await self.clients.matchAll({ type: 'window' })) cl.navigate('/filosofiya/');
})()));
