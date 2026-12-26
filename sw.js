const C='drypp-5f4eb353a9',F=["./", "ocr.js", "manifest.webmanifest", "gabarito.woff2", "icon-192.png", "icon-512.png", "apple-touch-icon.png"];
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('drypp-')&&x!==C||x.startsWith('dryppocr')).map(x=>caches.delete(x)))).then(()=>clients.claim())));
/* siden hentes fra nettet når det svarer raskt, ellers fra telefonen */
addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){const k=caches.open(C).then(c=>c.match('./'));e.respondWith(Promise.race([fetch(r).then(x=>x.ok?x:Promise.reject()),new Promise((_,n)=>setTimeout(n,2500))]).catch(()=>k.then(x=>x||fetch(r))));return}
 if(r.url.endsWith('/kaffe.json')){e.respondWith(caches.open('drypples-1').then(c=>fetch(r,{cache:'no-cache'}).then(async x=>{if(!x.ok)throw 0;await c.put(r,x.clone());return x}).catch(()=>c.match(r).then(h=>h||new Response('{"k":[]}')))));return}
 /* tekstleseren er stor, så den hentes først når den brukes, og beholdes ved oppdateringer */
 if(r.url.includes('/ocr/')){e.respondWith(caches.open('drypples-1').then(async c=>{const h=await c.match(r);if(h)return h;const x=await fetch(r);if(x.ok)await c.put(r,x.clone());return x}));return}
 e.respondWith(caches.open(C).then(c=>c.match(r)).then(x=>x||fetch(r)))});
