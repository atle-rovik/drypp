"""Lager den installerbare utgaven fra kilde/index.html."""
import hashlib,json,re,sys,pathlib
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R));sys.dont_write_bytecode=True;from oppdater import BILDE;A=R.parent;s=(R/'index.html').read_text()
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
s,n=re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>\n','',s);assert n==1
a='<meta name="viewport" content="width=device-width,initial-scale=1">';assert a in s
s=s.replace(a,'''<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'self';script-src 'self' 'unsafe-inline';style-src 'self' 'unsafe-inline';img-src 'self' data: blob: '''+' '.join('https://'+b for b in BILDE)+''';base-uri 'none';form-action 'none'">
<meta name="description" content="Oppskrift og tidtaker for kaffebrygging.">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Drypp"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#6fe3ee" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#07586b" media="(prefers-color-scheme: dark)">
<style>@font-face{font-family:Gabarito;src:url(gabarito.woff2) format('woff2');font-weight:400 900;font-display:swap}</style>
<script>window.DRYPP_APP=1</script>''')
s=s.replace('padding-bottom:104px}','padding-bottom:calc(104px + env(safe-area-inset-bottom,0px));-webkit-tap-highlight-color:transparent}',1)
(A/'index.html').write_text(s)
(A/'manifest.webmanifest').write_text(json.dumps({'id':'./','name':'Drypp kaffebrygging','short_name':'Drypp','lang':'nb','start_url':'./','scope':'./','display':'standalone','background_color':'#6fe3ee','theme_color':'#6fe3ee','icons':[{'src':'icon-192.png','sizes':'192x192','type':'image/png'},{'src':'icon-512.png','sizes':'512x512','type':'image/png'},{'src':'icon-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},ensure_ascii=False,indent=1))
(A/'kaffe.json').write_text((R/'kaffe.json').read_text());(A/'ocr.js').write_text((R/'ocr.js').read_text());(A/'ocr/les.mjs').write_text((R/'les.mjs').read_text())
F=['index.html','ocr.js','manifest.webmanifest','gabarito.woff2','icon-192.png','icon-512.png','apple-touch-icon.png']
v=hashlib.sha256(b''.join((A/f).read_bytes() for f in F)).hexdigest()[:10]
(A/'sw.js').write_text('''const C='drypp-%s',F=%s,B=%s;
addEventListener('install',e=>{skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(f=>new Request(f,{cache:'reload'})))))});
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('drypp-')&&x!==C||x.startsWith('dryppocr')).map(x=>caches.delete(x)))).then(()=>clients.claim())));
/* siden hentes fra nettet når det svarer raskt, ellers fra telefonen */
addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET')return;
 /* posebilder beholdes, så hylla ser lik ut uten nett */
 if(r.destination==='image'&&B.includes(u.hostname)){e.respondWith(caches.open('drypples-1').then(async c=>{const h=await c.match(r.url);if(h)return h;const x=await fetch(r);if(x.ok||x.type==='opaque')await c.put(r.url,x.clone());return x}));return}
 if(u.origin!==location.origin)return;
 if(r.mode==='navigate'){const k=caches.open(C).then(c=>c.match('./'));e.respondWith(Promise.race([fetch(r).then(x=>x.ok?x:Promise.reject()),new Promise((_,n)=>setTimeout(n,2500))]).catch(()=>k.then(x=>x||fetch(r))));return}
 if(r.url.endsWith('/kaffe.json')){e.respondWith(caches.open('drypples-1').then(c=>fetch(r,{cache:'no-cache'}).then(async x=>{if(!x.ok)throw 0;await c.put(r,x.clone());return x}).catch(()=>c.match(r).then(h=>h||new Response('{"k":[]}')))));return}
 /* tekstleseren er stor, så den hentes først når den brukes, og beholdes ved oppdateringer */
 if(r.url.includes('/ocr/')){e.respondWith(caches.open('drypples-1').then(async c=>{const h=await c.match(r);if(h)return h;const x=await fetch(r);if(x.ok)await c.put(r,x.clone());return x}));return}
 e.respondWith(caches.open(C).then(c=>c.match(r)).then(x=>x||fetch(r)))});
'''%(v,json.dumps(['./']+F[1:]),json.dumps(BILDE)))
print(v)
