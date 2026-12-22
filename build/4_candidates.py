from lib import *
import re,json,math
from shapely.geometry import shape
from shapely import make_valid
C={k.split()[0]:P(v) for k,v in D['counties'].items()};allc=unary_union(list(C.values())); prepare(allc)
relm={i:(t,[r for ty,r,_ in m if ty=='w']) for i,t,m in D['rels']}
WD={i:(t,P(g)) for i,t,g in D['ways']}
HT=('path','cycleway','footway','bridleway','track','steps','pedestrian')
def ok(t): return not(t.get('access') in('private','no') and t.get('foot') not in('yes','designated','permissive') and t.get('bicycle') not in('yes','designated') or t.get('foot') in('private',) )
# name, way-name regex, relation ids
REG=[('Fred Meijer White Pine Trail',r'^(Fred Meijer )?White Pine Trail',[273878]),
('Musketawa Trail',r'^Musketawa Trail$',[]),
('North Country Trail',r'^North Country (National Scenic )?Trail',[11140515]),
('Lakeshore Trail (Holland–Grand Haven)',r'^Lakeshore Trail$',[2815926]),
('Muskegon Lakeshore Trail',r'^$',[9767610]),
('Lakeside Trail (Spring Lake)',r'^Lakeside Trail$',[9741114]),
('North Bank Trail',r'^North Bank Trail$',[9741115]),
('Spoonville Trail',r'^Spoonville Trail$',[]),
('Idema Explorers Trail',r'Idema Explorers Trail|^Grand River Explorers Trail',[20814033,20818436,14883537]),
('Fred Meijer Kenowa Trail',r'^Kenowa Trail$',[17615282,20821994,20821996]),
('Kent Trails',r'^Kent Trails',[9767404,14039766,14039767]),
('Paul Henry–Thornapple Trail',r'^(Paul Henry - )?Thornapple Trail',[283206]),
('Fred Meijer M-6 Trail',r'^M-6 Trail',[11220791]),
('Fred Meijer Flat River Valley Rail Trail',r'^Fred Meijer Flat River',[9741062]),
('Fred Meijer Pioneer Trail',r'^Fred Meijer Pioneer',[]),
('Fred Meijer Standale Trail',r'^Fred Meijer Standale',[9767402]),
('South Standale Trail',r'^South Standale',[]),
('Fred Meijer Berry Junction Trail',r'^Fred Meijer Berry',[9767609]),
('Hart-Montague Trail',r'^Hart-Montague',[9767611]),
('White Lake Pathway',r'^White Lake Pathway',[9767608]),
('Laketon Trail',r'^Laketon Trail',[14205539]),
('Bear Lake Trail',r'^Bear Lake Trail',[14205540]),
('McMillan Trail',r'^McMillan Trail',[]),
('Lake Harbor Trail',r'^Lake Harbor Trail',[]),
('Cannon Trail',r'^Cannon Trail',[6156193]),
('Ada Township Trails',r'^Ada Township Trails',[]),
('Pettis Avenue Trail',r'^Pettis Avenue Non',[]),
('Grand Rapids Township Trails',r'^Grand Rapids Township Trails',[]),
('Reeds Lake Trail',r'^Reeds Lake Trail',[]),
('Plaster Creek Trail',r'^Plaster Creek Trail',[]),
('East–West Trail (Kentwood/Wyoming)',r'^East-West Trail',[14736414]),
('Oxford Street Trail',r'^Oxford (Street )?Trail',[20823032]),
('Interurban Trail',r'^Interurban Trail',[14179086]),
('Buck Creek Trail',r'^Buck Creek Trail',[]),
('Grand Rapids Riverwalk',r'^Grand Rapids Riverwalk',[]),
('Upper Macatawa Greenway Trail',r'^Upper Macatawa Greenway',[17615283]),
('Lowell Area Trailway',r'^Lowell Area Trail',[16603417]),
('RiverTown Mall Trail',r'^RiverTown Mall',[]),
('Jericho Trail',r'^Jericho Trail',[]),
('Holton Loop Motorcycle Trail',r'^Holton Loop',[]),
('Cedar Creek Motorsport Trail',r'^Cedar Creek Motorsport',[]),
('Merrell Trail',r'^$',[3504664]),
('Cannonsburg Ski Area mountain bike trails',r'^(Plite Control|East Pond Plummet|West Pond Plummet|Connector/By-Pass|On Your Left|Ridge Runner|Dirt Dawgs Loop|The Duke|Gut Check|Up The Gut|Coaster|IMBA Berms|Haunted Hill|Plite\'s Peak|Bill\'s Hill|Creek Trail|Triple East)$',[]),
("Robinette's trails",r"^Robinette",[]),
('Medbery Bike Trail',r'^Medbery Bike',[]),
('Beechwood Corners',r'^Beechwood Corners',[]),
('Underground Loop (MTB)',r'^Underground Loop',[]),
('Jupiter Trails',r'^Jupiter ',[]),
]
def inside(g): return g if allc.contains(g) else g.intersection(allc)
def onroad(t): return t.get('highway') not in HT
regs=[];used=set()
for nm,rx,ids in REG:
    S=set()
    if rx!='^$': S|={i for i,(t,g) in WD.items() if t.get('name') and t.get('highway') in HT and re.search(rx,t['name'])}
    if nm.startswith('Cannonsburg'): S={i for i in S if WD[i][1].distance(P(__import__('shapely').Point(-85.501,43.051)))<3000}
    for r in ids: S|={w for w in relm[r][1] if w in WD and not onroad(WD[w][0])}
    S={i for i in S if ok(WD[i][0]) and allc.intersects(WD[i][1])}
    road=sum(WD[w][1].length for r in ids for w in relm[r][1] if w in WD and onroad(WD[w][0]) and allc.intersects(WD[w][1]))/MI
    if not S: print('EMPTY',nm);continue
    L=sum(inside(WD[i][1]).length for i in S)/MI
    ext=any(not allc.contains(WD[i][1]) for i in S)
    c=U(unary_union([WD[i][1] for i in S]).centroid)
    print('%5.1f road%4.1f ext%d %s %.3f,%.3f'%(L,road,ext,nm,c.y,c.x))
    regs.append((nm,S,L,ext))
    if nm!='North Country Trail': used|=S
print('---')
# park candidates
def load(f): 
    o=[]
    for x in json.load(open('../data/'+f)):
        if x.get('geometry'):
            g=make_valid(P(shape(x['geometry'])))
            o.append((x['properties'],g))
    return o
pad=load('padus.json');carl=load('carl.json');ott=load('ottparks.json')
pickle.dump((pad,carl,ott,regs,used),open('b1.pkl','wb'))
SK=('golf_course',)
def kind(t): return t.get('leisure') or t.get('boundary') or t.get('landuse') or t.get('amenity') or t.get('tourism')
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
A=collections.defaultdict(list)
for i,t,g in D['areas']:
    if not t.get('name') or kind(t) in('golf_course','school','university','college','cemetery','summer_camp') or t.get('amenity') in('school','college','university'): continue
    if t.get('tourism') in('zoo','camp_site') and not t.get('leisure'): continue
    if t.get('access') in('private','no','customers','permit'): continue
    g=P(g)
    if allc.intersects(g): A[norm(t['name'])].append((i,t,g))
parks=[]
for k,v in A.items():
    v=sorted(v,key=lambda x:-x[2].area)
    while v:
        b=v.pop(0);G=[b];rest=[]
        for x in v: (G if x[2].distance(b[2])<2500 else rest).append(x)
        T={}
        for x in reversed(G): T.update(x[1])
        parks.append(dict(name=b[1]['name'],ids=[x[0] for x in G],t=T,g=unary_union([x[2] for x in G]),src='osm'));v=rest
# Supplementary units with no OSM polygon
cov=unary_union([p['g'].buffer(10) for p in parks]);prepare(cov)
extra=collections.defaultdict(list)
for q,g in ott: extra[(q['ParkName'] or '').strip()].append(g)
for q,g in pad:
    n=(q['Loc_Nm'] or q['Unit_Nm'] or '').strip()
    if q['Pub_Access'] in('OA','RA','UK') and q['Des_Tp'] not in('NF',): extra[n].append(g)
for n,gs in extra.items():
    if not n: continue
    g=unary_union(gs).difference(cov)
    if g.area>8000: parks.append(dict(name=n,ids=[],t={},g=g,src='pad'))
parks.sort(key=lambda p:p['g'].area)
def trail(t):
    h=t.get('highway')
    if not ok(t) or t.get('informal')=='yes' or t.get('trail_visibility') in('no','horrible'): return False
    if h in('path','bridleway','cycleway'): return True
    if h in('footway','steps'): return t.get('footway') not in('sidewalk','crossing','access_aisle','traffic_island')
    if h=='track':
        n=t.get('name','')
        if re.search(r'\b(Road|Avenue|Street|Drive|Lane|Court|FR|NFS|Route|Blvd)\b',n): return False
        return bool(n) or t.get('foot') in('yes','designated') or t.get('bicycle') in('yes','designated') or t.get('horse') in('yes','designated')
    return False
ways=[(i,t,g) for i,(t,g) in WD.items() if i not in used and trail(t) and allc.intersects(g)]
tr=STRtree([w[2] for w in ways]);taken=collections.defaultdict(list)
out=[]
for p in parks:
    g=p['g'].buffer(8);prepare(g);seg=[]
    for k in tr.query(g,predicate='intersects'):
        i,t,l=ways[k]
        r=l if g.contains(l) else l.intersection(g)
        for q in taken[i]: r=r.difference(q)
        if r.length<3: continue
        taken[i].append(g);seg.append((i,t,r))
    L=sum(s[2].length for s in seg)/MI
    if L<.25: continue
    def best(ds):
        b=max(((p['g'].intersection(h).area,q) for q,h in ds if h.intersects(p['g'])),key=lambda x:x[0],default=(0,None))
        return b[1] if b[0]>.2*p['g'].area else None
    p.update(seg=seg,L=L,pad=best(pad),carl=best(carl),ott=best(ott),county=max(C,key=lambda k:C[k].intersection(p['g']).area));out.append(p)
pickle.dump((out,),open('parks.pkl','wb'))
print(len(out))
for p in sorted(out,key=lambda p:-p['L']):
    a,b,o=p['pad'],p['carl'],p['ott']
    print('%.1f|%s|%s|%s|%s|PAD:%s|CARL:%s|OTT:%s'%(p['L'],p['county'][:3],p['name'],p['src'],(p['t'].get('operator') or '')+'/'+(p['t'].get('access') or ''),a and (a['Own_Type'],a['Loc_Own'],a['Pub_Access'],a['Unit_Nm']),b and (b['own_type'],b['loc_own'],b['pubaccess'],b['sitename']),o and (o['ParkDesignation'],o['ParkName'],o['LocalUnit'])))
left=collections.defaultdict(float);loc={}
for i,t,l in ways:
    r=l
    for q in taken[i]: r=r.difference(q)
    if r.length>50 and t.get('name'): left[t['name']]+=r.length/MI;loc[t['name']]=U(r.centroid).coords[0]
print('LEFT',[(k,round(v,1),'%.3f,%.3f'%loc[k][::-1]) for k,v in sorted(left.items(),key=lambda x:-x[1]) if v>.4])
