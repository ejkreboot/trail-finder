"""Curate candidates -> trails.js (window.TRAIL_DATA)."""
from lib import *
import re,json
from shapely.geometry import Point,box
from shapely import line_merge,unary_union as uu
(pk,)=pickle.load(open('parks.pkl','rb'));pad,carl,ott,regs,used=pickle.load(open('b1.pkl','rb'))
WAT,RD,CO,TN=pickle.load(open('base.pkl','rb'))
WD={i:(t,P(g)) for i,t,g in D['ways']}
C={k.split()[0]:P(v) for k,v in D['counties'].items()};allc=uu(list(C.values()));prepare(allc)
DROP={'Gerber Scout Reservation','White Pine Trail State Park','Muskegon County Wastewater System Management Area','Camp Roger','Camp Geneva','The Meadows','MNRTF Parcel 15','Maranatha Bible and Missionary Conference','West Michigan Underwater Preserve','Caledonia Sportsmans Club','Zuidema Dredge Placement Facility','Shaggy Pines Dog Park','Cougar Athletic Trails','Northville Park Association Park','Ody Brook Nature Sanctuary','The Pine Grove','Carl Creek Crossings Preserve','VanSteeland Arboretum','Chinook Pier','Chinook Pier Park','Grand River Edges Trail','Fishermens Park','Premier Park','Meijer Sports Complex','North Shore Park','Jaycee Park','Wedgwood Park','Canal Street Park','Ah-Nab-Awen Park','Rix Robinson Park','Cannon Township Center Property'}
SMALL={'DeGraaf Nature Center','Kuits Bayou County Open Space','Spring Grove Park','Poppen Woods','Chief Hazy Cloud Park','Michael McGraw Park','Historic Ottawa Beach Parks - Black Lake Boardwalk East','North Beach Park'}
REN={'North Ottawa Dunes County Park':'North Ottawa Dunes','Cooper Woodland Presesrve':'Cooper Woodland Preserve','Hemlock Crossing':'Hemlock Crossing & Pine Bend','Wittenbach/Wege Agriscience & Environmental Education Center':'Wittenbach/Wege Center','Community Park':'Park Township Community Park','Connor Bayou County Park':'Connor Bayou','Ottawa Sands County Park':'Ottawa Sands','Van Raalte Farm City Park':'Van Raalte Farm','Pioneer County Park':'Pioneer Park','Riverside Park':None,'Maplewood Park':None,'Burr Oak Landing West Open Space Area':'Bur Oak Landing West','Kitchel Lindquist Dunes Preserve':'Kitchel-Lindquist-Hartger Dunes Preserve','Pickerel Lake Park':'Pickerel Lake Park (Fred Meijer Nature Preserve)','Mulligans Hollow':"Mulligan's Hollow",'Historic Ottawa Beach Parks - Mt. Pisgah':'Mt. Pisgah (Historic Ottawa Beach)','Historic Ottawa Beach Parks - Black Lake Boardwalk West':'Black Lake Boardwalk'}
# owner class, owner name (None = derive)
S,CY,L,F,V='State','County','Local','Federal','Private'
OWN={'Aman Park':(L,'City of Grand Rapids'),'John Ball Park':(CY,'Kent County'),'Byron Township Whistlestop Park':(L,'Byron Township'),'Grand River Riverfront Park':(L,'Lowell Charter Township'),'Mosquito Creek Trails':(CY,'Muskegon County'),'Luton Park':(CY,'Kent County'),'Palmer Park':(CY,'Kent County'),'Provin Trails Park':(CY,'Kent County'),'Duck Creek Natural Area':(L,'Fruitland Township'),'Crahen Valley Park':(L,'Grand Rapids Township'),'Dune Harbor Park':(CY,'Muskegon County'),'Howard Christensen Nature Center':(V,'Howard Christensen Nature Center (nonprofit-run)'),'Blandford Nature Center':(V,'Blandford Nature Center (nonprofit)'),'The Highlands':(V,'Land Conservancy of West Michigan & Blandford Nature Center'),'Frederik Meijer Gardens and Sculpture Park':(V,'Frederik Meijer Gardens (nonprofit)'),'Calvin Ecosystem Preserve':(V,'Calvin University'),'Wittenbach/Wege Agriscience & Environmental Education Center':(L,'Lowell Area Schools'),'Cooper Woodland Presesrve':(L,'Lowell School District'),'Covenant Park':(L,'City of Kentwood'),'Paw Paw Park':(CY,'Ottawa County'),'Eastmanville Farm':(CY,'Ottawa County'),'Pinery Park':(L,'City of Wyoming'),'Lamar Park':(L,'City of Wyoming'),'MacKay-Jaycee Park':(L,'City of Grand Rapids'),'Cascade Township Park':(L,'Cascade Township'),'Leslie E. Tassell Park':(L,'Cascade Township'),'Cascade Peace Park':(L,'Cascade Township'),'Schmidt Heritage Park':(L,'Grand Haven Charter Township'),'Prairie Wolf Park':(CY,'Kent County'),'Stearns Creek Park':(CY,'Ottawa County'),'Community Park':(L,'Park Township'),'Dwight Lydell Park':(CY,'Kent County'),'Kitchel Lindquist Dunes Preserve':(L,'City of Ferrysburg'),'Muskegon Lake Nature Preserve':(V,'MERES (nonprofit)'),'Bradford Dickinson White Nature Preserve':(V,'Land Conservancy of West Michigan'),'Maas Family Nature Preserve':(V,'Land Conservancy of West Michigan'),'Anderson Woods Nature Preserve':(V,'Land Conservancy of West Michigan'),'Kuker-Van Til Nature Preserve':(V,'Land Conservancy of West Michigan'),'SARA Sports Park':(L,'Sparta Area Recreation Authority'),'Geerlings Farm Park':(V,'Outdoor Discovery Center'),'Poppen Woods':(L,'Zeeland Township'),'Grand Rapids Township Park':(L,'Grand Rapids Township'),'Cal Plex':(L,'Caledonia Township'),'Algoma Sports Park':(L,'Algoma Township'),'Jamestown Township Community Park':(L,'Jamestown Charter Township'),'Rycenga Park':(L,'Spring Lake Township'),'Two Rivers Park':(CY,'Kent County'),'MCD Hunting Parcel 5':(L,'Muskegon Conservation District'),'Boy Scout Cabin Park':(L,'Municipal (city unconfirmed)'),'Windmill Island Gardens':(L,'City of Holland'),'Maplewood Park':(None,None),'Pere Marquette Park':(L,'City of Muskegon'),'Coast Guard Park':(L,'City of Ferrysburg'),'Muskegon State Park':(S,'Michigan DNR'),'Manhattan Park':(L,'City of East Grand Rapids'),'Dalton Equestrian Park':(L,'Dalton Township'),'Pinewood Park':(L,'City of Kentwood'),'Medbery Park':(L,'City of Montague'),'Thatcher Park':(L,'Municipal'),'Conklin Park':(L,'Municipal'),'Alpine Township Sports Complex':(L,'Alpine Township'),'Lange Park':(L,'Laketon Township'),'Drenthe Grove Park':(L,'Zeeland Township'),'Hawthorn Pond Natural Area':(CY,'Ottawa County & Holland Charter Township'),'George P. Tilma Nature Preserve':(L,'Municipal (owner unconfirmed)'),'Veterans Memorial Park':(None,None)}
PUB={'P.J. Hoffmaster State Park':(10,'Michigan DNR'),'North Ottawa Dunes':(10,'Ottawa County Parks'),'Muskegon State Park':(12,'Visit Muskegon')}
SOCIAL={'Lake Harbor Park','Coast Guard Park','Pere Marquette Park','Beachwood Park','Duck Lake State Park','Holland State Park','Ottawa Sands','Hofma Preserve'}
ROWN={'Fred Meijer White Pine Trail':(S,'Michigan DNR'),'Musketawa Trail':(S,'Michigan DNR'),'North Country Trail':(F,'National Park Service / NCTA; crosses state, county and private land'),'Fred Meijer Flat River Valley Rail Trail':(S,'Michigan DNR'),'Fred Meijer Pioneer Trail':(S,'Michigan DNR'),'Holton Loop Motorcycle Trail':(F,'US Forest Service'),'Cedar Creek Motorsport Trail':(F,'US Forest Service'),'Merrell Trail':(V,'Merrell / WMMBA; public access, landowner unconfirmed'),'Cannonsburg Ski Area mountain bike trails':(V,'Cannonsburg Ski Area / WMMBA'),"Robinette's trails":(V,"Robinette's Apple Haus"),'Spoonville Trail':(CY,'Ottawa County'),'Idema Explorers Trail':(CY,'Ottawa County'),'Kent Trails':(CY,'Kent County & partner cities'),'Fred Meijer M-6 Trail':(CY,'Kent County & partners'),'Paul Henry–Thornapple Trail':(CY,'Kent County & partners'),'Fred Meijer Berry Junction Trail':(CY,'Muskegon County'),'Upper Macatawa Greenway Trail':(CY,'Ottawa County & partners')}
def oname(s):
    s=re.sub(r'\s+',' ',s or '').strip().title() if (s or '').isupper() else (s or '').strip()
    s=s.replace('Ottowa','Ottawa').replace('HOlland','Holland')
    if re.search('Ottawa County|County of Ottawa',s,re.I): return 'Ottawa County'
    if re.search('Kent County',s,re.I): return 'Kent County'
    if re.search('Muskegon County|County of Muskegon',s,re.I): return 'Muskegon County'
    if re.search('Natural Resources|DNR|^Michigan$|State of Mich|Nat Res',s): return 'Michigan DNR'
    return s
def owner(p):
    n=p['name']
    if OWN.get(n,(None,))[0]: return OWN[n]
    op=p['t'].get('operator','')
    if 'State Game Area' in n or 'State Park' in n or re.search('Michigan D',op): return S,'Michigan DNR'
    if re.search('Conservancy|Nature Association',op): return V,op.replace('Convervancy','Conservancy').replace('Wesst','West')
    o=p['ott']
    if o:
        d=o['ParkDesignation']
        if d=='County': return CY,'Ottawa County'
        if d=='State': return S,'Michigan DNR'
        if d in('Township','City','Village'): return L,o['LocalUnit']
    for q,a,b in((p['pad'],'Own_Type','Loc_Own'),(p['carl'],'own_type','loc_own')):
        if not q: continue
        nm=oname(q[b])
        if q[a]=='STAT': return S,'Michigan DNR'
        if q[a] in('NGO','PVT'): return V,nm
        if nm in('Municipal','Unknown'): continue
        return (CY if re.match(r'(Ottawa|Kent|Muskegon) County$',nm) else L),(nm if re.search('City|Township|Village|Twp|Park Commission',nm,re.I) else ('City of '+nm if nm=='Grand Haven' else nm))
    if op: return (CY if 'County' in op else L),oname(op)
    return L,'Municipal (owner unconfirmed)'
PAV={'asphalt','concrete','paved','paving_stones','brick','concrete:plates','bricks'}
def facts(seg):
    tot=pv=nt=bk=hs=sk=mt=0;nm=collections.Counter()
    for t,l in seg:
        s=t.get('surface');h=t.get('highway');tot+=l
        mtb=any(k.startswith('mtb') for k in t)
        if s in PAV: pv+=l
        elif s or h in('path','track','bridleway') or mtb: nt+=l
        if h=='cycleway' or t.get('bicycle') in('yes','designated'): bk+=l
        if t.get('horse') in('yes','designated') or h=='bridleway': hs+=l
        if t.get('piste:type'): sk+=l
        if mtb: mt+=l
        if t.get('name'): nm[t['name']]+=l
    return tot,pv/tot,nt/tot,bk/tot,hs/tot,sk/tot,mt/tot,nm
def enc(v):
    v=~(v<<1) if v<0 else v<<1;o=''
    while v>=32:o+=chr((32|v&31)+63);v>>=5
    return o+chr(v+63)
def poly(cs):
    px=py=0;o=''
    for x,y in cs:
        a,b=round(y*1e5),round(x*1e5);o+=enc(a-py)+enc(b-px);py,px=a,b
    return o
def geom(gs,tol):
    m=line_merge(uu(gs));ls=[g for g in getattr(m,'geoms',[m]) if g.geom_type=='LineString' and g.length>15]
    return [poly(U(g.simplify(tol)).coords) for g in ls]
PKG=[(t,P(Point(x,y))) for i,t,x,y in D['nodes'] if t.get('amenity')=='parking' or t.get('highway')=='trailhead']
PKG=[(t,p) for t,p in PKG if t.get('access') not in('private','no','customers','permit','employees','residents') and t.get('parking')!='street_side']
ptree=STRtree([p for t,p in PKG])
def access(lines,area=None,linear=False):
    z=uu(lines);out=[]
    for k in ptree.query(z.buffer(400)):
        t,p=PKG[k];d=z.distance(p)
        th=t.get('highway')=='trailhead'
        good=th or (area is not None and area.buffer(60).contains(p) and d<400) or (linear and d<150 and re.search('trail|park$|park ',t.get('name',''),re.I))
        if good: out.append((not th,d,p,t.get('name') or ('Trailhead' if th else '')))
    out.sort(key=lambda x:x[:2]);keep=[]
    for o in out:
        if all(o[2].distance(k[2])>150 for k in keep): keep.append(o)
    r=[]
    for o in keep[:40 if linear else 12]:
        c=U(o[2]);r.append([round(c.y,5),round(c.x,5),o[3]])
    return r
def cnt(g):
    r={k:C[k].intersection(g).length if g.geom_type.endswith('String') else C[k].intersection(g).area for k in C};s=sum(r.values())
    return [k for k in('Kent','Muskegon','Ottawa') if r[k]>.03*s]
T=[]
for p in pk:
    n=p['name']
    if n in DROP or re.search('Golf|Country Club',n): continue
    if n=='Park' or (p['L']<.45 and n not in SMALL): continue
    if n=='Historic Ottawa Beach Parks - Black Lake Boardwalk East': continue
    seg=list(p['seg'])
    if n.endswith('Boardwalk West'): seg+=[s for q in pk if q['name'].endswith('Boardwalk East') for s in q['seg']]
    if p['src']=='pad' and any(q['src']=='osm' and q is not p and q['name'].split(' ')[0]==n.split(' ')[0] and q['g'].distance(p['g'])<300 for q in pk): continue
    lines=[s[2] for s in seg];tot,pv,nt,bk,hs,sk,mt,nm=facts([(s[1],s[2].length/MI) for s in seg])
    oc,on=owner(p);ac=p['g'].area/4047
    pathmi=sum(s[2].length for s in seg if s[1]['highway'] in('path','track'))/MI
    if oc==L and n not in SMALL and ac<30 and tot<1.2 and not nm and pathmi<.5: continue
    name=REN.get(n) or n
    cn=cnt(p['g'].intersection(uu(lines).buffer(30)))
    c=U(uu(lines).centroid)
    q=p['ott'] or {};notes=[]
    if 'State Game Area' in n or n.startswith('MCD Hunting') or q.get('HuntingAllowed')=='Yes': notes.append('h')
    if oc==S and ('State Park' in n or 'Recreation Area' in n): notes.append('rp')
    if n in('Frederik Meijer Gardens and Sculpture Park','Windmill Island Gardens'): notes.append('fee')
    if name in SOCIAL: notes.append('soc')
    w=p['t'].get('website') or (q.get('URL') if 'miottawa.org' in (q.get('URL') or '') else '') or ''
    T.append(dict(n=name,k='p',c=cn,o=oc,on=on,mi=round(PUB[name][0] if name in PUB else tot,1),osm=round(tot,1),pub=PUB[name][1] if name in PUB else '',pv=pv,nt=nt,u=[x for x,y in(('bike',bk>.3),('mtb',mt>.3),('horse',hs>.3),('ski',sk>.15)) if y],t=[[a,round(b,1)] for a,b in nm.most_common(12) if b>=.1],x=notes,a=access(lines,p['g']),g=geom(lines,4),w=w,L=lines))
for nm,Sx,Lx,ext in regs:
    if nm in('Beechwood Corners','Jupiter Trails','RiverTown Mall Trail','Jericho Trail','South Standale Trail','Medbery Bike Trail'): continue
    ids=set(Sx)
    if nm.startswith('Lakeshore Trail'): ids={i for i in ids if U(WD[i][1].centroid).y<43.125}
    if nm.startswith('Fred Meijer Standale'): ids|=set(next(r for r in regs if r[0]=='South Standale Trail')[1])
    if nm=='Idema Explorers Trail': ids={i for i in ids if WD[i][0].get('name') not in('Spoonville Trail',)}
    lines=[g if allc.contains(g) else g.intersection(allc) for g in(WD[i][1] for i in ids)];lines=[g for g in lines if g.length>1]
    seg=[(WD[i][0],WD[i][1].length/MI) for i in ids];tot,pv,nt,bk,hs,sk,mt,nms=facts(seg)
    tot=sum(g.length for g in lines)/MI
    if nm!='North Country Trail' and 'Motor' not in nm: pv=min(1,pv+max(0,1-pv-nt))  # untagged regional bike path = paved
    oc,on=ROWN.get(nm,(L,'Local municipalities'))
    notes=['ext'] if ext or nm=='North Country Trail' else []
    if 'Motor' in nm: notes.append('mot')
    if nm=='North Country Trail': notes+=['nct','h'];bk=0
    use=['mot'] if 'mot' in notes else [x for x,y in(('bike',bk>.3),('mtb',mt>.3),('horse',hs>.3),('ski',sk>.15)) if y]
    if nm in('Merrell Trail','Cannonsburg Ski Area mountain bike trails',"Robinette's trails",'Underground Loop (MTB)'): use=['bike','mtb'];pv=0;nt=1
    net=nm in('Merrell Trail','Cannonsburg Ski Area mountain bike trails',"Robinette's trails")
    if nm=='Cannonsburg Ski Area mountain bike trails': notes.append('sea')
    if nm.startswith('Robinette'): notes.append('priv')
    if nm=='Underground Loop (MTB)': on='City of Grand Rapids area (owner unconfirmed)'
    T.append(dict(n=nm,k='p' if net else 'l',c=cnt(uu(lines)),o=oc,on=on,mi=round(tot,1),osm=round(tot,1),pub='',pv=pv,nt=nt,u=use,t=[[a,round(b,1)] for a,b in nms.most_common(18) if b>=.2] if net else [],x=notes,a=access(lines,None,True),g=geom(lines,5),w='',L=lines))
ADD={'Luton Park':['mtb'],'Mosquito Creek Trails':['mtb'],'Ken-O-Sha Park':['mtb'],'Grand Rapids Bike Park':['mtb'],'Upper Macatawa Natural Area':['mtb'],'Johnson Park':['bike','mtb'],'Richmond Park':['bike','mtb'],'Wahlfield Park':['mtb'],'Riley Trails':['mtb'],'Pigeon Creek Park':['mtb','horse'],'Spencer Forest':['horse'],'Cooper Creek Park':['horse'],'Bass River Recreation Area':['mtb','horse','ski'],'P.J. Hoffmaster State Park':['ski']}
for t in T:
    t['u']=sorted(set(t['u'])|set(ADD.get(t['n'],[])))
T.sort(key=lambda t:t['n'].lower());ids=set()
for t in T:
    s=re.sub('[^a-z0-9]+','-',t['n'].lower()).strip('-');b=s
    if s in ids: s=b+'-'+t['c'][0].lower()
    assert s not in ids,s
    ids.add(s);t['id']=s;t['s']='paved' if t['pv']>=.6 else 'natural' if t['nt']>=.6 else 'mixed' if t['pv']+t['nt']>.6 else 'unknown'
    t['pv']=round(t['pv']*100);t['nt']=round(t['nt']*100)
pickle.dump(T,open('final.pkl','wb'))
bb=box(-86.60,42.72,-85.27,43.52)
pg=lambda g,tol,mn:[poly(U(P(x).simplify(tol)).exterior.coords) for x in(getattr(g,'geoms',[g])) if x.area>mn]
base=dict(co=[[n.replace(' County',''),pg(g.intersection(bb),60,1e-5)] for n,g in CO],
 wa=[y for n,w,g in WAT if w!='river' or 1 for y in pg(g.intersection(bb),20,2e-5)],
 pl=[[n,k,round(x,4),round(y,4)] for n,k,x,y,pp in TN if allc.buffer(3000).contains(P(Point(x,y))) and k!='suburb'])
rows=[{k:v for k,v in t.items() if k not in('L',)} for t in T]
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
with open('trails.js','w') as f:
    f.write('// Generated by build/finalize.py. Trail geometry (c) OpenStreetMap contributors, ODbL 1.0.\n// Line strings are Google-encoded polylines, precision 5.\nwindow.TRAIL_DATA={osmDate:"2026-12-10",base:'+J(base)+',trails:[\n'+',\n'.join(J(r) for r in rows)+'\n]};\n')
import os
print(len(T),os.path.getsize('trails.js'),collections.Counter(t['o'] for t in T),collections.Counter(t['s'] for t in T),collections.Counter(u for t in T for u in t['u']))
for t in T: print(t['mi'],t['osm'],t['k'],t['n'],'/'.join(t['c']),t['o'],t['on'],t['s'],','.join(t['u']),'x:'+','.join(t['x']),'a%d g%d'%(len(t['a']),len(t['g'])),sep='|')
