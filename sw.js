// Opens from the saved copy at once, online or not. The browser compares this file at every launch; when a release
// changes VERSION, the whole new set is fetched in the background and used from the next launch on, never half of it.
const CACHE='chord-guessing-df6735554f14',FILES=["./","index.html","manifest.webmanifest","music.js","dragon-tall.js","dragon-wide.js","icon-192.png","icon-512.png"];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'no-cache'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('chord-guessing-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(caches.open(CACHE).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)));
});
