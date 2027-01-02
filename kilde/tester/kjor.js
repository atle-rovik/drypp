/* Kjører testene av appen i en iPhone-stor nettleser. Bruk:
     node kilde/tester/kjor.js            alle som virker uten nett
     node kilde/tester/kjor.js 38 39      bare disse
     node kilde/tester/kjor.js --nett     også testen som henter bilder fra brenneriene
   Bygg appen først: python3 kilde/build.py. Testene bruker en fast kaffeliste (kaffe-prove.json), så de ikke endrer seg når listen oppdateres. */
const fs=require('fs'),os=require('os'),path=require('path'),{spawn}=require('child_process'),{pathToFileURL}=require('url');
const T=__dirname,K=path.dirname(T),R=path.dirname(K),arg=process.argv.slice(2),nr=arg.filter(a=>/^\d+$/.test(a)).map(a=>a.padStart(2,'0'));
const filer=fs.readdirSync(T).filter(f=>/^\d\d-.*\.js$/.test(f)&&(nr.length?nr.includes(f.slice(0,2)):arg.includes('--nett')||!f.includes('-nett'))).sort();
const UT=fs.mkdtempSync(path.join(os.tmpdir(),'drypp-'))+path.sep,app=path.join(UT,'prvapp','app');fs.mkdirSync(app,{recursive:true});
for(const f of fs.readdirSync(R))if(!/^(\.|kilde$|node_modules$)/.test(f)&&f!=='kaffe.json')fs.cpSync(path.join(R,f),path.join(app,f),{recursive:true});
fs.copyFileSync(path.join(T,'kaffe-prove.json'),path.join(app,'kaffe.json'));
const env={...process.env,DRYPP_UT:UT,DRYPP_BILDER:path.join(T,'bilder')+path.sep,DRYPP_KILDE:pathToFileURL(K).href};
/* testene skriver ut det de ser. Godkjent = ingen FEIL eller tidsavbrudd, og tom feilliste på siste linje */
const en=f=>new Promise(ok=>{const t=Date.now(),p=spawn(process.execPath,['-r',path.join(T,'tilpass.js'),path.join(T,f)],{env,detached:process.platform!=='win32'});let u='',treg=false;
 const stopp=setTimeout(()=>{treg=true;try{process.platform==='win32'?p.kill():process.kill(-p.pid,'SIGKILL')}catch{}},120000);p.stdout.on('data',d=>u+=d);p.stderr.on('data',d=>u+=d);
 p.on('close',kode=>{clearTimeout(stopp);const bra=!treg&&!kode&&!/FEIL|Timeout/.test(u)&&/\[\]\s*$/.test(u);fs.writeFileSync(UT+f+'.txt',u);console.log(`${bra?'ok  ':'FEIL'} ${f.slice(0,-3)} (${Math.round((Date.now()-t)/1000)} s)${bra?'':'\n'+(treg?'Brukte for lang tid\n':'')+u.split('\n').filter(l=>/FEIL|Timeout|waiting|Error/.test(l)).slice(0,6).map(l=>'       '+l.slice(0,220)).join('\n')}`);ok(bra)})});
(async()=>{const ko=[...filer],svar=[];await Promise.all(Array.from({length:Math.min(4,Math.max(1,os.cpus().length))},async()=>{while(ko.length)svar.push(await en(ko.shift()))}));const n=svar.filter(x=>!x).length;
console.log(`\n${svar.length-n} av ${svar.length} tester er godkjent. Utskrifter og skjermbilder: ${UT}`);process.exitCode=n||!svar.length?1:0})();
