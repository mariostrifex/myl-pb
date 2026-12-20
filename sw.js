const V='oraculo-pb-2026.12.20-0358';
const FILES=['./','./index.html','./data.js','./cartas.js','./xlsx.full.min.js','./manifest.webmanifest','./icon-192.png','./icon-512.png','./bg.jpg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:'reload'}))).then(()=>c.add('./aprendido.js').catch(()=>{}))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
if(/version\.json$/.test(new URL(e.request.url).pathname))return;
if(e.request.mode==='navigate'||/\/(index\.html)?$/.test(new URL(e.request.url).pathname)){e.respondWith(fetch(e.request,{cache:'no-store'}).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put('./index.html',cp))}return res}).catch(()=>caches.match('./index.html')));return}
if(/(aprendido|biblioteca|cartas-mod)\.js$/.test(new URL(e.request.url).pathname)){e.respondWith(fetch(e.request).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(e.request,cp))}return res}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||new Response(/aprendido/.test(e.request.url)?'window.MYL_APRENDIDO=window.MYL_APRENDIDO||[];':'',{headers:{'Content-Type':'text/javascript'}}))));return}
e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request).then(res=>{if(res.ok&&(new URL(e.request.url).origin===location.origin||/fonts\.(googleapis|gstatic)\.com/.test(e.request.url))){const cp=res.clone();caches.open(V).then(c=>c.put(e.request,cp))}return res}).catch(()=>caches.match('./index.html'))))});
