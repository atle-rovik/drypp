const C='drypp-3c53fc2e4f',F=["./", "manifest.webmanifest", "gabarito.woff2", "icon-192.png", "icon-512.png", "apple-touch-icon.png"];
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('drypp-')&&x!==C).map(x=>caches.delete(x)))).then(()=>clients.claim())));
/* siden hentes fra nettet når det svarer raskt, ellers fra telefonen */
addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){const k=caches.open(C).then(c=>c.match('./'));e.respondWith(Promise.race([fetch(r).then(x=>x.ok?x:Promise.reject()),new Promise((_,n)=>setTimeout(n,2500))]).catch(()=>k.then(x=>x||fetch(r))));return}
 e.respondWith(caches.open(C).then(c=>c.match(r)).then(x=>x||fetch(r)))});
