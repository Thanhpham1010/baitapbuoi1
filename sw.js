// Cho phép chơi khi mất mạng: lưu sẵn các tệp của game trên máy.
// Có mạng thì luôn lấy bản mới nhất (tối đa chờ 3 giây), mất mạng thì dùng bản đã lưu.
const CACHE = 'baucua-v7';
const FILES = ['./', 'index.html', 'ghichu.html', 'baucua-aothuat.html', 'dieukhien.html', 'neon.html', 'hoangkim.html', 'sacxuan.html', 'vip.html', 'toigian.html', 'sankhau.html', 'peerjs.min.js',
  'icons/icon-32.png', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png',
  ...['dong','vui','hoa'].flatMap(d => ['deer','gourd','rooster','fish','crab','shrimp'].map(n => `img/${d}/${n}.webp`)),
  ...['neon','hoangkim','sacxuan','vip','toigian','sankhau'].flatMap(t => [32, 180, 192].map(n => `icons/${t}-${n}.png`)),
  'img/deer.webp', 'img/gourd.webp', 'img/rooster.webp', 'img/fish.webp', 'img/crab.webp', 'img/shrimp.webp', 'img/flower.svg', 'img/dao.svg'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(FILES.map(f => c.add(f).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const net = fetch(req, { cache: 'no-cache' }).then(res => { if (res.ok) cache.put(req, res.clone()); return res; });
    const timeout = new Promise(r => setTimeout(r, 3000));
    try {
      const res = await Promise.race([net, timeout]);
      if (res) return res;
    } catch (err) {}
    const hit = await cache.match(req, { ignoreSearch: true });
    return hit || net;
  })());
});
