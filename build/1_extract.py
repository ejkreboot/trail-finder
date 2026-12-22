import osmium,pickle,time,sys
from shapely import wkb
from shapely.ops import unary_union
t=time.time()
P='../data/mi.osm.pbf'
BB=(-86.65,42.70,-85.25,43.55)
fab=osmium.geom.WKBFactory()
WAY=('path','footway','cycleway','bridleway','track','steps','pedestrian')
ways=[];areas=[];parking=[];nodes=[];counties={};rels=[]
class R(osmium.SimpleHandler):
    def relation(s,r):
        if r.tags.get('type') in('route','superroute') and r.tags.get('route') in('hiking','foot','bicycle','mtb','ski','walking','horse','piste','running'):
            rels.append((r.id,dict(r.tags),[(m.type,m.ref,m.role) for m in r.members]))
R().apply_file(P)
relways={m[1] for r in rels for m in r[2] if m[0]=='w'}
class H(osmium.SimpleHandler):
    def node(s,n):
        if not n.location.valid(): return
        x,y=n.location.lon,n.location.lat
        if not(BB[0]<x<BB[2] and BB[1]<y<BB[3]): return
        T=n.tags
        if T.get('highway')=='trailhead' or T.get('information') or T.get('amenity')=='parking': nodes.append((n.id,dict(T),x,y))
    def way(s,w):
        h=w.tags.get('highway')
        if not(h in WAY or w.id in relways or 'piste:type' in w.tags): return
        try: g=wkb.loads(fab.create_linestring(w),hex=True)
        except Exception: return
        x0,y0,x1,y1=g.bounds
        if x1<BB[0] or x0>BB[2] or y1<BB[1] or y0>BB[3]: return
        ways.append((w.id,dict(w.tags),g))
    def area(s,a):
        T=a.tags
        adm=T.get('admin_level')=='6' and T.get('name') in('Kent County','Muskegon County','Ottawa County')
        pk=T.get('leisure') in('park','nature_reserve','recreation_ground','garden','golf_course') or T.get('boundary') in('protected_area','national_park','forest') or T.get('landuse') in('recreation_ground','cemetery','forest') or T.get('tourism') in('camp_site','zoo','attraction') or T.get('amenity') in('school','university','college') or T.get('leisure')=='summer_camp'
        pa=T.get('amenity')=='parking'
        if not(adm or pk or pa): return
        try: g=wkb.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        x0,y0,x1,y1=g.bounds
        if adm: counties[T['name']]=g;return
        if x1<BB[0] or x0>BB[2] or y1<BB[1] or y0>BB[3]: return
        if pa: c=g.representative_point();nodes.append((-a.orig_id(),dict(T),c.x,c.y))
        if pk: areas.append((('w' if a.from_way() else 'r')+str(a.orig_id()),dict(T),g))
H().apply_file(P,locations=True,idx='flex_mem')
pickle.dump(dict(ways=ways,areas=areas,nodes=nodes,counties=counties,rels=rels),open('ex.pkl','wb'))
print(len(ways),len(areas),len(nodes),{k:v.bounds for k,v in counties.items()},len(rels),time.time()-t)
