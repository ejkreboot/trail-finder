"""Second OSM pass: streets, water, woods and streams for the zoomed-in map -> detail.pkl"""
import osmium,pickle
from shapely import wkb
P='../data/mi.osm.pbf';BB=(-86.60,42.74,-85.28,43.50)
fab=osmium.geom.WKBFactory();R=[];S=[];W=[];F=[];M=[]
RC={'motorway':0,'trunk':1,'primary':1,'secondary':2,'tertiary':3,'unclassified':4,'residential':4,'living_street':4,'road':4,'motorway_link':5,'trunk_link':5,'primary_link':5,'service':6,'track':6}
hit=lambda b:not(b[2]<BB[0] or b[0]>BB[2] or b[3]<BB[1] or b[1]>BB[3])
class H(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags;h=t.get('highway');c=RC.get(h)
        if c==6 and not t.get('name'): c=None
        ws=t.get('waterway') in('river','stream','canal','drain','ditch') and t.get('name')
        if c is None and not ws: return
        try: g=wkb.loads(fab.create_linestring(w),hex=True)
        except Exception: return
        if not hit(g.bounds): return
        if ws: S.append((t['name'],g))
        else: R.append((c,t.get('name') or '',t.get('ref') or '',g))
    def area(s,a):
        t=a.tags;n=t.get('natural');k=W if n=='water' else F if n=='wood' or t.get('landuse')=='forest' else M if n=='wetland' else None
        if k is None: return
        try: g=wkb.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        if hit(g.bounds) and g.area>(3e-7 if k is W else 1e-6): k.append((t.get('name') or '',g))
H().apply_file(P,locations=True,idx='flex_mem')
pickle.dump((R,S,W,F,M),open('detail.pkl','wb'));print([len(x) for x in(R,S,W,F,M)])
