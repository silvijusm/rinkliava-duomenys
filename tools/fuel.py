# LEA kainų Excel + OSM degalinės -> degalai.json. Naudojimas: fuel.py kainos.xlsx osm.json vietos.json degalai.json [--geo]
import sys,json,re,math,time,unicodedata,urllib.request,urllib.parse,os
import openpyxl
xl,osm,cache,out=sys.argv[1:5];GEO='--geo' in sys.argv
s=openpyxl.load_workbook(xl,read_only=True,data_only=True).worksheets[0]
import datetime
A={};last=''
for r in s.iter_rows(min_row=5,values_only=True):
    r=(tuple(r)+(None,)*6)[:6]
    if not r[0] or not r[2] or not re.match(r'20\d\d-\d\d-\d\d',str(r[5])):continue
    m=re.search(r'\d+(?:[.,]\d+)?',str(r[4]))
    if not m:continue                      # „nepateikė“
    p=float(m.group().replace(',','.'));d=str(r[5])[:10];last=max(last,d)
    i={'Dyzelinas':0,'95 benzinas':1,'SND':2}.get(r[3])
    if i is None or not .3<p<5:continue
    k=(r[0].strip(),re.sub(r'\s+',' ',r[2].replace('\xa0',' ')).strip())
    q=A.setdefault(k,[None]*3)
    if q[i] is None or q[i][1]<=d:q[i]=(round(p,3),d)
old=str(datetime.date.fromisoformat(last)-datetime.timedelta(7));S={}
for k,q in A.items():
    q=[x if x and x[1]>=old else None for x in q]
    if any(q):S[k]={'p':[x and x[0] for x in q],'d':max(x[1] for x in q if x)}
assert len(S)>400,"Per mažai kainų"
nz=lambda x:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',(x or '').lower()).encode('ascii','ignore').decode())
def street(x):
    x=re.sub(r'\b(g|gatve|gatvė|pr|pl|al|k|mstl|m|gyv|vs)\b\.?','',(x or '').lower());w=[nz(q) for q in re.split(r'[\s.\-]+',x)];w=[q for q in w if len(q)>2];return w[-1] if w else ''
def hav(a,b,c,d):
    r=math.radians;h=math.sin(r(c-a)/2)**2+math.cos(r(a))*math.cos(r(c))*math.sin(r(d-b)/2)**2;return 12742*math.asin(math.sqrt(h))
F=[]
for e in json.load(open(osm))['elements']:
    c=e.get('center',e);t=e['tags'];F.append((c['lat'],c['lon'],t.get('addr:postcode','').replace('LT-',''),street(t.get('addr:street') or t.get('addr:place') or t.get('addr:city')),nz(t.get('addr:housenumber')),nz(t.get('addr:city')),nz(' '.join(t.get(k,'') for k in('brand','operator','name')))))
BR={'viada':'viada','baltic petroleum':'balticpetroleum','circle':'circlek','neste':'neste','emsi':'emsi','orlen':'orlen','jozita':'jozita','stateta':'stateta','saurida':'saurida','alauša':'alausa','eniris':'eniris'}
brand=lambda c:next((v for k,v in BR.items() if k in c.lower()),nz(re.sub(r'UAB|AB|įmonė','',c)))
G=json.load(open(cache)) if os.path.exists(cache) else {}
st={'osm':0,'geo':0,'nera':0};L=[]
for (c,a),x in S.items():
    pc=(re.findall(r'\b(\d{5})\b',a) or [''])[-1];h=re.sub(r',?\s*\d{5}$','',a);P=[q.strip() for q in h.split(',')];city=nz(re.sub(r'\b(k|mstl|m|vs)\.?($|\s.*)','',P[0]));sp=P[-1]
    n=nz((re.findall(r'(\d+\s?[A-Za-z]?)\s*$',sp) or [''])[0]);sn=street(re.sub(r'\d+\s?[A-Za-z]?\s*$','',sp));b=brand(c);best=None
    for f in F:
        q=0
        if sn and f[3] and(sn==f[3]):q+=3
        if n and n==f[4]:q+=3
        elif n and re.sub(r'\D','',n)==re.sub(r'\D','',f[4]) and n[:1].isdigit():q+=2
        if pc and pc==f[2]:q+=4
        if city and city==f[5]:q+=2
        if b and b in f[6]:q+=2
        if best is None or q>best[0]:best=(q,f)
    q,f=best;pos=None
    if q>=9 or(q>=8 and sn==f[3]):pos=[f[0],f[1]];st['osm']+=1
    elif a in G:pos=G[a]
    elif GEO:
        for u in({'street':sp,'city':re.sub(r'\s(k|mstl|m)\.','',P[0])},{'q':h}):
            time.sleep(1.2)
            try:
                j=json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({**u,'countrycodes':'lt','format':'json','limit':1,'addressdetails':1}),headers={'User-Agent':'keliu-rinkliava-build/3.2'}),timeout=30))
            except Exception as ex:print('geo',ex);j=[]
            if j and j[0].get('addresstype') in('building','place','amenity','shop','house','road') or j and j[0].get('class') in('building','amenity','shop','highway'):
                la,lo=float(j[0]['lat']),float(j[0]['lon']);N=sorted((hav(la,lo,f[0],f[1])-(1 if b and b in f[6] else 0),f) for f in F if hav(la,lo,f[0],f[1])<1.5)
                exact=j[0].get('address',{}).get('house_number')
                pos=[N[0][1][0],N[0][1][1]] if N and(not exact or hav(la,lo,N[0][1][0],N[0][1][1])<.3) else ([la,lo] if exact else None);break
        G[a]=pos
    if pos:
        if q<8:st['geo']+=1
        L.append([round(pos[0],5),round(pos[1],5),c.replace('UAB ','').replace('AB ',''),h,*x['p'],*([x['d']] if x['d']!=last else [])])
    else:st['nera']+=1;print('NERASTA',c,a,q)
json.dump(G,open(cache,'w'),ensure_ascii=False,indent=0);json.dump({'d':last,'src':'LEA','s':L},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(last,len(S),st)
