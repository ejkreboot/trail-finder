import osmium,pickle
from shapely import wkb
P='../data/mi.osm.pbf';BB=(-86.65,42.70,-85.25,43.55)
fab=osmium.geom.WKBFactory();W=[];R=[];C=[];T=[];
hit=lambda g:not(g.bounds[2]<BB[0] or g.bounds[0]>BB[2] or g.bounds[3]<BB[1] or g.bounds[1]>BB[3])
class H(osmium.SimpleHandler):
    def node(s,n):
        if n.tags.get('place') in('city','town','village','hamlet','suburb') and n.tags.get('name'):
            x,y=n.location.lon,n.location.lat
            if BB[0]<x<BB[2] and BB[1]<y<BB[3]: T.append((n.tags['name'],n.tags['place'],x,y,n.tags.get('population')))
    def way(s,w):
        if w.tags.get('highway') in('motorway','trunk','primary'):
            try: g=wkb.loads(fab.create_linestring(w),hex=True)
            except Exception: return
            if hit(g): R.append((w.tags['highway'],w.tags.get('ref'),g))
    def area(s,a):
        t=a.tags;co=t.get('admin_level')=='6' and t.get('boundary')=='administrative'
        if not(co or t.get('natural')=='water'): return
        try: g=wkb.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        if not hit(g): return
        if co: C.append((t.get('name'),g))
        elif g.area>4e-5: W.append((t.get('name'),t.get('water'),g))
H().apply_file(P,locations=True,idx='flex_mem')
pickle.dump((W,R,C,T),open('base.pkl','wb'));print(len(W),len(R),[c[0] for c in C],len(T),sorted(W,key=lambda w:-w[2].area)[0][:2])
