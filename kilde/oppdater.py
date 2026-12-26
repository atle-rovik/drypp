"""Oppdaterer kaffelisten.
  oppdater.py UT          henter brennerienes sider og skriver UT/kaffe.json, hvis alle sjekker går bra
  oppdater.py --sjekk NY  sjekker bare NY mot listen som ligger her
Avslutter med feil, uten å skrive noe, hvis resultatet ser galt ut. Brennerier uten treff havner i UT/mangler.txt."""
import re,subprocess,pathlib,json,sys,tempfile,time,os,concurrent.futures as cf
from urllib.parse import urlsplit
R=pathlib.Path(__file__).resolve().parent;UA='drypp-katalog/1.0'
VERT={'Tim Wendelboe':'timwendelboe.no','Kaffa':'www.kaffa.no','Supreme Roastworks':'srw.no','Lippe':'lippe.no','Langøra':'langorakaffe.no','Fjellbrent':'www.fjellbrent.no','Fuglen':'fuglencoffee.no','Kaffebrenneriet':'www.kaffebrenneriet.no','Solberg & Hansen':'shop.sh.no','Pala':'pala.no','Jacobsen & Svart':'www.jacobsensvart.no','Austrått':'www.austraattkaffebrenneri.no','Talormade':'talormade.no'}
# bildene lastes av telefonen direkte herfra (brukes også av build.py)
BILDE=['timwendelboe.no','www.kaffa.no','srw.no','lippe.no','langorakaffe.no','www.fjellbrent.no','fuglencoffee.no','www.kaffebrenneriet.no','shop.sh.no','pala.no','jacobsensvart.no','www.austraattkaffebrenneri.no','i1.vrs.gd']
FELT='ovpbs'
def sjekk(gml,ny,treff=None):
    """gir (grunner til å stoppe, brennerier uten nok treff)"""
    S=[];nk=lambda k:(k['r'],k['n'].lower());G={nk(k):k for k in gml}
    if not isinstance(ny,list) or not ny:return['listen er tom'],[]
    for k in ny:
        n=str(k.get('n'))[:50];u=urlsplit(str(k.get('u')))
        if set(k)-set('nrovpbsudi') or k.get('r') not in VERT:S.append(f'ukjent felt eller brenneri: {n}');continue
        if u.scheme!='https' or u.netloc!=VERT[k['r']]:S.append(f'lenke til feil sted: {n}')
        if k.get('p') not in(None,'Vasket','Naturell','Honey','Anaerob') or k.get('b') not in(None,1,2,3,4,5) or type(k.get('d')) is not int:S.append(f'ugyldig verdi: {n}')
        if 'i' in k and not(isinstance(k['i'],str) and len(k['i'])<400 and re.fullmatch(r'https://([\w.]+)/[\w/.%+~?=&-]+',k['i']) and urlsplit(k['i']).netloc in BILDE):S.append(f'bilde fra feil sted: {n}')
        for f in 'novs':
            t=k.get(f)
            if t is None and f!='n':continue
            if not isinstance(t,str) or not 0<len(t)<=120 or re.search(r'[<>{}\\\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e]|https?:|www\.|@',t):S.append(f'mistenkelig tekst: {n}');break
    if S:return S[:10],[]
    idag=max(k['d'] for k in ny);sett=[k for k in ny if k['n'] in treff.get(k['r'],[])] if treff is not None else [k for k in ny if k['d']==idag];N={nk(k) for k in ny}
    borte=[k for k in gml if nk(k) not in N and idag-k['d']<700]
    if borte:S.append(f'{len(borte)} kaffer er borte')
    nye=[k for k in sett if nk(k) not in G]
    if len(nye)>max(40,len(gml)*.4):S.append(f'{len(nye)} nye kaffer på en gang')
    felles=[k for k in sett if nk(k) in G];endret=[k for k in felles if any(G[nk(k)].get(f) is not None and k.get(f)!=G[nk(k)][f] for f in FELT)]
    if len(endret)>max(8,len(felles)*.15):S.append(f'{len(endret)} av {len(felles)} kjente kaffer endret seg')
    M=[]
    for r in VERT:
        a=[k for k in gml if k['r']==r];sist=max((k['d'] for k in a),default=0);f=sum(k['d']==sist for k in a);t=sum(k['r']==r for k in sett)
        if t==0 or f>=6 and t<f*.4:M.append(f'{r}: {t} treff, sist {f}')
    if len(M)>len(VERT)/2:S.append('over halvparten av brenneriene ga ikke treff')
    print(f'{len(gml)} kaffer før, {len(ny)} nå, {len(endret)} endret');[print('ny:',k['r'],'|',k['n']) for k in nye];[print('endret:',k['r'],'|',k['n'],{f:(G[nk(k)].get(f),k.get(f)) for f in FELT if k.get(f)!=G[nk(k)].get(f)}) for k in endret]
    return S,M
def curl(u,f):
    f.parent.mkdir(parents=True,exist_ok=True)
    for n in range(2):
        r=subprocess.run(['curl','-sSL','--proto','=https','--proto-redir','=https','--max-filesize','8000000','-m','20','-A',UA,u,'-o',str(f),'-w','%{http_code}'],capture_output=True,text=True)
        if r.returncode==0 and r.stdout[:1] in'24':return int(r.stdout)
        time.sleep(2)
    raise RuntimeError(f'{u}: {r.stdout} {r.stderr.strip()[-90:]}')
def robots(t):
    """samme tolkning som i katalog.mjs: reglene for alle, der den lengste regelen gjelder"""
    L=[];alle=forrige=False
    for l in t.split('\n'):
        m=re.match(r'\s*([\w-]+)\s*:\s*(.*?)\s*$',re.sub('#.*','',l))
        if not m:continue
        k,v=m[1].lower(),m[2]
        if k=='user-agent':
            if not forrige:alle=False
            alle=alle or v=='*';forrige=True
        else:
            forrige=False
            if alle and k in('allow','disallow') and v:L.append((k=='allow',v))
    def ok(p):
        b=(True,0)
        for a,q in L:
            slutt=q.endswith('$');rx='.*'.join(map(re.escape,(q[:-1] if slutt else q).split('*')))+('$' if slutt else '')
            if re.match(rx,p) and (len(q)>b[1] or len(q)==b[1] and a):b=(a,len(q))
        return b[0]
    return ok
class Side:
    def __init__(s,D,base):
        s.D,s.base=D,base;f=D/(urlsplit(base).netloc+'.robots');k=curl(base+'/robots.txt',f);s.ok=robots(f.read_text(errors='ignore')) if k<300 else lambda p:True
    def hent(s,sti,f):
        if not s.ok(sti):raise RuntimeError(f'{s.base}{sti}: ikke tillatt i robots.txt')
        k=curl(s.base+sti,s.D/f)
        if k>=300:(s.D/f).unlink(missing_ok=True);raise RuntimeError(f'{s.base}{sti}: {k}')
        return(s.D/f).read_text(errors='ignore')
    def alle(s,m,stier,p):
        for x in stier[:80]:
            try:s.hent(x,f'{m}/{x.split("/")[-1]}.html')
            except RuntimeError as e:print('hoppet over',e)
            time.sleep(p)
trygg=lambda x:bool(re.fullmatch(r'/[\w/.%æøåÆØÅ-]+',x)) and '..' not in x
def kb(D):
    s=Side(D,'https://www.kaffebrenneriet.no');s.alle('kb',[q for q in(urlsplit(u).path for u in re.findall(r'<loc>([^<]*)',s.hent('/Sitemap.xml','kb.map'))) if q.startswith('/kaffe-i-loesvekt/') and trygg(q)],.4)
def sh(D):
    s=Side(D,'https://shop.sh.no');P=[q for q in sorted(set(re.findall(r"/produkt/kaffe/[^'\"]*",s.hent('/kategori/kaffe','sh.k')))) if trygg(q)];(D/'sh.u').write_text('\n'.join(P));s.alle('sh',P,1)
def tal(D):
    s=Side(D,'https://talormade.no');s.alle('tal',[q for q in sorted(set(re.findall(r'https://talormade\.no(/shop/coffee/[^"]*)',s.hent('/shop','tal.shop')))) if trygg(q)],.5)
def ll(m,base):
    def g(D):
        s=Side(D,base);x=s.hent('/llms.txt',m+'.llms');x=x[x.find('## Products'):];s.alle(m,['/products/'+q for q,t in re.findall(r'/products/([\w-]*)\):([^\n]*)',x) if re.search('roast|tasting',t,re.I) and 'abonnement' not in q],.5)
    return g
def main(ut):
    ut.mkdir(parents=True,exist_ok=True);T=pathlib.Path(tempfile.mkdtemp());D=T/'sider';J=T/'json';D.mkdir();J.mkdir()
    for f in('pala.llms','js.llms','au.llms','sh.u'):(D/f).touch()
    with cf.ThreadPoolExecutor(6) as e:
        F={n:e.submit(f,D) for n,f in {'Kaffebrenneriet':kb,'Solberg & Hansen':sh,'Talormade':tal,'Pala':ll('pala','https://pala.no'),'Jacobsen & Svart':ll('js','https://jacobsensvart.no'),'Austrått':ll('au','https://www.austraattkaffebrenneri.no')}.items()}
        for n,f in F.items():
            try:f.result()
            except Exception as x:print('FEIL',n,x)
    subprocess.run([sys.executable,str(R/'sider.py'),str(D),str(J)],check=True)
    gml=json.loads((R/'kaffe.json').read_text());(T/'kaffe.json').write_text(json.dumps(gml))
    subprocess.run(['node',str(R/'katalog.mjs')],check=True,env={**os.environ,'UT':str(T),'SIDER':str(J),'NODE_USE_ENV_PROXY':'1'},stdout=subprocess.DEVNULL)
    print((T/'status.json').read_text());S,M=sjekk(gml['k'],json.loads((T/'kaffe.json').read_text())['k'],json.loads((T/'treff.json').read_text()))
    if S:sys.exit('STOPPET, listen er ikke endret: '+'; '.join(S))
    (ut/'kaffe.json').write_text((T/'kaffe.json').read_text());(ut/'mangler.txt').write_text('\n'.join(M));print('mangler:',M or 'ingen')
if __name__=='__main__':
    if sys.argv[1]=='--sjekk':
        S,_=sjekk(json.loads((R/'kaffe.json').read_text())['k'],json.loads(pathlib.Path(sys.argv[2]).read_text())['k']);sys.exit('STOPPET: '+'; '.join(S) if S else 0)
    main(pathlib.Path(sys.argv[1]))
