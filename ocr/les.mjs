/* Finner og leser tekst i et bilde. Kjører i egen tråd på telefonen. Modeller: PP-OCRv6 small (PaddleOCR, Apache 2.0), beskåret til latinske tegn. */
import * as ort from './ort.min.mjs';
const hent=async f=>{const r=await fetch(new URL(f,import.meta.url));if(!r.ok)throw new Error('nett');return r.arrayBuffer()};
let klar;const last=()=>klar??=(async()=>{let n=0;const ett=async f=>{const b=await hent(f);postMessage({hent:++n/4});return b};
 const[gz,det,rec,tg]=await Promise.all(['ort.wasm.gz','finn.onnx','les.onnx','tegn.json'].map(ett));
 let w=new Uint8Array(gz);if(w[0]===0x1f)w=new Uint8Array(await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
 ort.env.wasm.wasmBinary=w;ort.env.wasm.numThreads=1;ort.env.logLevel='error';const o={executionProviders:['wasm']};
 return{det:await ort.InferenceSession.create(new Uint8Array(det),o),rec:await ort.InferenceSession.create(new Uint8Array(rec),o),T:JSON.parse(new TextDecoder().decode(tg))}})().catch(e=>{klar=null;throw e});
function tensor(c,w,h,W=w){const d=c.getContext('2d',{willReadFrequently:true}).getImageData(0,0,w,h).data,n=W*h,f=new Float32Array(3*n);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,j=y*W+x;f[j]=d[i+2]/127.5-1;f[n+j]=d[i+1]/127.5-1;f[2*n+j]=d[i]/127.5-1}return new ort.Tensor('float32',f,[1,3,h,W])}
/* minste omsluttende rektangel */
function rekt(P){P.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const k=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),H=q=>{const r=[];for(const p of q){while(r.length>1&&k(r.at(-2),r.at(-1),p)<=0)r.pop();r.push(p)}r.pop();return r};const h=[...H(P),...H([...P].reverse())];let B=null;
 for(let i=0;i<h.length;i++){const a=h[i],b=h[(i+1)%h.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(!L)continue;const u=[(b[0]-a[0])/L,(b[1]-a[1])/L];let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const p of h){const x=p[0]*u[0]+p[1]*u[1],y=-p[0]*u[1]+p[1]*u[0];x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}const A=(x1-x0)*(y1-y0);if(!B||A<B.A)B={A,u,x0,x1,y0,y1}}
 if(!B)return null;const cx=(B.x0+B.x1)/2,cy=(B.y0+B.y1)/2;let w=B.x1-B.x0,h2=B.y1-B.y0,v=Math.atan2(B.u[1],B.u[0]);const x=cx*B.u[0]-cy*B.u[1],y=cx*B.u[1]+cy*B.u[0];
 while(v>Math.PI/4){v-=Math.PI/2;[w,h2]=[h2,w]}while(v<=-Math.PI/4){v+=Math.PI/2;[w,h2]=[h2,w]}return{x,y,w,h:h2,v}}
async function les(blob,maks,rot){const{det,rec,T}=await last();let im=await createImageBitmap(blob);if(rot){const s=rot%180!==0,t=new OffscreenCanvas(s?im.height:im.width,s?im.width:im.height),g=t.getContext('2d');g.translate(t.width/2,t.height/2);g.rotate(rot*Math.PI/180);g.drawImage(im,-im.width/2,-im.height/2);im=t.transferToImageBitmap()}
 const s=Math.min(maks/Math.max(im.width,im.height),Math.max(1,736/Math.min(im.width,im.height))),w=Math.max(32,Math.round(im.width*s/32)*32),h=Math.max(32,Math.round(im.height*s/32)*32),c=new OffscreenCanvas(w,h);c.getContext('2d',{willReadFrequently:true}).drawImage(im,0,0,w,h);
 const p=(await det.run({x:tensor(c,w,h)}))[det.outputNames[0]].data,M=new Uint8Array(w*h);for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(p[y*w+x]>.3){M[y*w+x]=1;if(x+1<w)M[y*w+x+1]=1;if(y+1<h)M[(y+1)*w+x]=1}
 const R=[],st=new Int32Array(w*h);for(let i=0;i<w*h;i++)if(M[i]===1){let n=0,q=0,sum=0;const K=[];st[q++]=i;M[i]=2;while(n<q){const j=st[n++],x=j%w,y=j/w|0;sum+=p[j];let kant=x===0||y===0||x===w-1||y===h-1;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+b;if(X<0||Y<0||X>=w||Y>=h)continue;const z=Y*w+X;if(M[z]===1){M[z]=2;st[q++]=z}else if(!M[z])kant=true}if(kant)K.push([x,y])}
  if(q<20||sum/q<.5)continue;const r=rekt(K);if(!r||Math.min(r.w,r.h)<3)continue;const e=(r.w+1)*(r.h+1)*1.6/(2*(r.w+r.h+2));r.w+=2*e;r.h+=2*e;if(Math.min(r.w,r.h)>6)R.push(r)}
 const kx=im.width/w,ky=im.height/h,L=[];let N=0;for(const r of R.slice(0,120)){const st=r.h>r.w*1.5,bw=st?r.h:r.w,bh=st?r.w:r.h,k=48/bh,W=Math.max(16,Math.min(1600,Math.round(bw*k))),t=new OffscreenCanvas(W,48),g=t.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';g.translate(W/2,24);g.scale(W/bw,k);g.rotate(-r.v+(st?Math.PI/2:0));g.translate(-r.x,-r.y);g.scale(1/kx,1/ky);g.drawImage(im,0,0);
  const o=(await rec.run({x:tensor(t,W,48,Math.max(W,96))}))[rec.outputNames[0]],[,n,C]=o.dims,d=o.data;let tx='',f=0,m=0,pr=0;for(let i=0;i<n;i++){let b=0,z=-1;for(let j=0;j<C;j++)if(d[i*C+j]>z){z=d[i*C+j];b=j}if(b&&b!==pr){tx+=T[b];f+=z;m++}pr=b}
  tx=tx.trim();if(m&&f/m>.6&&tx)L.push({t:tx,c:f/m*100,h:bh/h,x:(r.x-r.w/2)/w,y:(r.y-r.h/2)/h,w:r.w/w,b:st?1:0,v:r.v});postMessage({les:++N/R.length})}
 im.close();return L}
onmessage=async e=>{try{postMessage({id:e.data.id,L:await les(e.data.blob,e.data.maks||960,e.data.rot||0)})}catch(x){postMessage({id:e.data.id,feil:String(x&&x.message||x)})}};
