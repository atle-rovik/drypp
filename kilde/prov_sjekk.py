"""Prøver sikkerhetssjekkene i oppdater.py mot lister som er ødelagt med vilje."""
import copy,json,pathlib,io,contextlib,sys
sys.dont_write_bytecode=True;import oppdater as o
G=json.loads((pathlib.Path(__file__).parent/'kaffe.json').read_text())['k'];D=max(k['d'] for k in G)
def frisk(f=lambda K:K,treff=True):
    K=copy.deepcopy(G)
    for k in K:k['d']=D+7
    K=f(K) or K
    T={r:[k['n'] for k in K if k.get('r')==r and k['d']==D+7] for r in o.VERT} if treff else None
    with contextlib.redirect_stdout(io.StringIO()):return o.sjekk(G,K,T)
def sett(nr,**x):
    def f(K):K[nr].update(x)
    return f
def uten(r):
    def f(K):
        for k in K:
            if k['r']==r:k['d']=D
    return f
def mange(felt,v,n):
    def f(K):
        for k in [k for k in K if k.get(felt) not in(None,v)][:n]:k[felt]=v
    return f
ny=lambda n:lambda K:K+[{'n':f'Ny kaffe {i}','r':'Pala','o':'Kenya','u':f'https://pala.no/products/x{i}','d':D+7} for i in range(n)]
P=[('uendret',frisk(),False,0),('5 nye',frisk(ny(5)),False,0),('200 nye',frisk(ny(200)),True,None),('3 endret',frisk(mange('p','Honey',3)),False,0),('60 endret',frisk(mange('p','Honey',60)),True,None),('tom liste',o.sjekk(G,[]),True,None),
('halve listen borte',frisk(lambda K:K[:70]),True,None),('lenke til annet sted',frisk(sett(3,u='https://example.com/a')),True,None),('lenke som etterligner',frisk(sett(3,u='https://pala.no.example.com/a')),True,None),('javascript-lenke',frisk(sett(3,u='javascript:alert(1)')),True,None),
('kode i navn',frisk(sett(3,n='<img src=x>')),True,None),('nettadresse i navn',frisk(sett(3,n='Kjøp på www.example.com')),True,None),('ukjent prosess',frisk(sett(3,p='Tull')),True,None),('brenning 9',frisk(sett(3,b=9)),True,None),('ukjent brenneri',frisk(sett(3,r='Ukjent')),True,None),('bilde fra annet sted',frisk(sett(3,i='https://example.com/a.png')),True,None),('bilde fra brenneriet',frisk(sett(3,i='https://pala.no/images/a?w=240')),False,0),('ekstra felt',frisk(sett(3,z=1)),True,None),
('Pala uten treff',frisk(uten('Pala')),False,1),('Talormade uten treff',frisk(uten('Talormade')),False,1)]
def alle(K):
    for k in K:
        if k['r'] not in('Pala','Kaffa'):k['d']=D
    K[0]['d']=D
P.append(('nesten alle uten treff',frisk(alle),True,None))
f=0
for n,(S,M),stopp,m in P:
    ok=bool(S)==stopp and(m is None or len(M)==m);f+=not ok;print('ok  ' if ok else 'FEIL',n,'→',S[:1] or M)
r=o.robots('User-agent: x\nDisallow: /\n\nUser-agent: *\nDisallow: /a/*.json\nAllow: /a/b.json$\nDisallow: /priv')
for p,v in(('/a/c.json',False),('/a/b.json',True),('/priv/x',False),('/ok',True)):f+=r(p)!=v;print('ok  ' if r(p)==v else 'FEIL','robots',p)
print(f,'feil');sys.exit(f>0)
