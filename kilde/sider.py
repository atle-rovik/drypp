"""Gjør nedlastede produktsider om til merkede felt som katalog.mjs forstår. Bruk: sider.py <mappe med sider> <mappe for json>"""
import re,html,sys,glob,json,os
from urllib.parse import quote,unquote
D,UT=sys.argv[1:3]
def T(f):
    h=open(f,errors='ignore').read();x=re.sub(r'<(script|style|svg)[\s\S]*?</\1>','',h);x=html.unescape(re.sub(r'<[^>]+>','|',x));x=re.sub(r'\s+',' ',x);return re.sub(r'(\| ?)+','| ',x),h
R={}
def ut(d,n,u,i='',**f):R.setdefault(d,[]).append({'i':i,'n':n.strip(),'h':'','t':'kaffe','v':'','u':u,'a':'\n'.join(f'{k}: {v.strip()}' for k,v in f.items() if v and v.strip())})
def bilde(h):
    """liten utgave av produktbildet"""
    m=re.search(r'og:image" content="([^"]*)"',h) or re.search(r'src="(/Admin/Public/GetImage\.ashx[^"]*)"',h)
    if not m:return''
    u=html.unescape(m[1])
    if u.startswith('/Admin'):return'https://www.kaffebrenneriet.no'+re.sub(r'width=\d+','width=240',u)
    if '//shop.sh.no/Imagegallery/' in u:
        q='/systemimages/rescaled/'+unquote(u.split('shop.sh.no/')[1]).replace('/','_');return'https://shop.sh.no'+quote(q) if q.lower() in SHK else u
    if 'i1.vrs.gd' in u:return u.split('?')[0]+'?width=240&format=jpg&quality=80'
    if '/images/' in u:return u.split('?')[0].replace('//www.jacobsensvart.no','//jacobsensvart.no')+'?w=240&format=webp'
    return''
SHK=unquote(html.unescape(open(D+'/sh.k',errors='ignore').read())).lower() if os.path.exists(D+'/sh.k') else ''
def navn(f):return os.path.basename(f)[:-5]
for f in sorted(glob.glob(D+'/kb/*.html')):
    x,h=T(f);b=x[x.find('| Next| ')+8:];n=b.split('|')[0]
    if '&' in n:continue
    kort=b[:b.find('Innhold|')];inn=b[b.find('Innhold|'):].split(' kr|')[0];bes=b[b.find('Legg i kurv'):b.find('Anbefales til')]
    o=re.search(r'(?:kaffe fra|Kaffeblanding -)([^|]*)',kort,re.I);p='Vasket' if 'Tørket uten fruktkjøtt' in inn else 'Anaerob' if 'Anaerob' in inn else 'Naturell' if 'Bærtørket' in inn else ''
    m=re.search(r'fransk ?brent|italiensk ?brent|mørk ?brent',kort+bes,re.I);l=re.search(r'\blys ?brent',kort+bes,re.I);mi=re.search(r'mellom ?brent|middels ?brent',kort+bes,re.I);br=[t for t,q in(('mørkbrent',m),('lysbrent',l),('mellombrent',mi)) if q]
    sm=re.search(r'Smak av([^|]*)',kort)
    ut('www.kaffebrenneriet.no',n,'https://www.kaffebrenneriet.no/kaffe-i-loesvekt/'+navn(f),i=bilde(h),Opprinnelse=o and o[1] or '',Varietet=inn.split('|')[1] if 'Sesong' not in inn else '',Prosess=p,Brenning=br[0] if len(br)==1 else '',Smaksnoter=sm and sm[1] or '')
for f in sorted(glob.glob(D+'/sh/*.html')):
    if 'filtermalt' in f:continue
    x,h=T(f);i=x.find('Tilbehør| ',x.find('Din handlekurv | Kaffe'))+10;p=x[i:].split('| ');b=x[x.find('| Brenningsgrad |')+16:][:700]
    g=lambda k:(re.search(r'\| '+k+r' ?\| ([^|]*)',b) or ['',''])[1]
    pre=x[i:x.find('| Pris fra')];so=[q for q in pre.split('| ')[2:] if len(q)<190 and re.search(r'smak av|toner av|søt|floral|fruktig|saftig|fyldig|kremet|balansert|delikat|leskende|intens|elegant|krydret|særegen',q,re.I) and 'kaffeserien' not in q and not q.startswith(p[0])]
    pr=g('Prosess');pr='' if 'EA' in pr or 'Monsun' in pr else pr;br={'1':'lysbrent','2':'middels lys','3':'middels brent','4':'middels mørk','5':'mørkbrent'}[re.search(r'brenningsgrad-(\d)\.png',h)[1]]
    path=[q for q in open(D+'/sh.u').read().split() if q.endswith(navn(f))][0]
    ut('shop.sh.no',p[0],'https://shop.sh.no'+path,i=bilde(h),Opprinnelse=p[0]+' '+p[1],Varietet=g('Bønnetype'),Prosess=pr,Brenning=br,Smaksnoter=so[0] if so else '')
def felt(x,a,b=r'\|'):
    m=re.search(r'\| (?:'+a+r'):?\| ?([^|]*)',x);return m[1] if m else ''
for d,m,pre in(('pala.no','pala','https://pala.no/products/'),('jacobsensvart.no','js','https://www.jacobsensvart.no/products/'),('www.austraattkaffebrenneri.no','au','https://www.austraattkaffebrenneri.no/products/')):
    ll=dict((os.path.basename(u),n) for n,u in re.findall(r'- \[([^\]]*)\]\((https[^)]*/products/[^)]*)\)',open(f'{D}/{ {"pala":"pala","js":"js","au":"au"}[m]}.llms').read()))
    for f in sorted(glob.glob(f'{D}/{m}/*.html')):
        s=navn(f)
        if s not in ll or s in('coffee','general'):continue
        x,h=T(f);x=x.split('| Du liker kanskje også')[0];x='| '+x[x.find('inkl. mva'):] if 'inkl. mva' in x else x
        sn=re.search(r'\| Smaksnoter\| (.*?)(?:\| (?:På lager|Brenningsprofil|Omtaler|Utsolgt)|$)',x);pr=felt(x,'Prosessering|Prosess')
        if not pr:pr='Anaerob' if re.search(r'karbonisk maserasjon|anaerobt? ferment',x) else 'Vasket' if 'Bønnene er vasket' in x else ''
        ut(d,ll[s],pre+s,i=bilde(h),Opprinnelse=ll[s]+' '+(felt(x,'Opprinnelse')+' '+felt(x,'Land')+' '+(re.search(r'\| ([^|]{3,20})\| [\d ]+ kr',x) or ['',''])[1]),Varietet=felt(x,'Sort|Arabicasort|Kaffebær'),Prosess=pr,Brenning=felt(x,'Brenningsgrad'),Smaksnoter=(felt(x,'Smaksforventning')or(sn[1].replace('|',',') if sn else ''))[:200].replace('Honey',''))
for f in sorted(glob.glob(D+'/tal/*.html')):
    x,h=T(f);x=x[x.find('I want some stuff!| ')+20:].split('| Maybe one of these')[0];n=x.split('|')[0];intro=' '.join(x.split('|')[1:3])
    ut('talormade.no',n,'https://talormade.no/shop/coffee/'+navn(f),i=bilde(h),Opprinnelse=felt(x,'Country') or intro,Varietet=felt(x,'Varieties|Variety'),Prosess=felt(x,'Processing Method|Processing') or intro+(' natural' if 'processed as a natural' in x else ''),Smaksnoter=n)
for d,v in R.items():json.dump(v,open(f'{UT}/{d}.json','w'),ensure_ascii=False);print(d,len(v))
