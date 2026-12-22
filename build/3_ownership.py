import json,urllib.request,urllib.parse
def pull(u,out,**kw):
    F=[];o=0
    while 1:
        p=dict(where='1=1',outFields='*',outSR=4326,f='geojson',resultOffset=o,resultRecordCount=500);p.update(kw)
        d=json.load(urllib.request.urlopen(u+'/query',urllib.parse.urlencode(p).encode(),timeout=120))
        f=d.get('features',[]);F+=f;o+=len(f)
        if len(f)<500: break
    json.dump(F,open(out,'w'));print(out,len(F),F[0]['properties'] if F else d)
bb=dict(geometry='-86.55,42.75,-85.30,43.48',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects')
pull('https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Fee_Managers_PADUS/FeatureServer/0','../data/padus.json',**bb)
pull('https://services1.arcgis.com/4ezfu5dIwH83BUNL/arcgis/rest/services/Michigan_Conservation_and_Recreation_Lands_2017/FeatureServer/0','../data/carl.json',**bb)
pull('https://gis.miottawa.org/arcgis/rest/services/HostedServices/Parks/FeatureServer/3','../data/ottparks.json')
pull('https://gis.miottawa.org/arcgis/rest/services/HostedServices/NonMotorizedPathways/FeatureServer/2','../data/ottpaths.json')
pull('https://gisagoegle.state.mi.us/arcgis/rest/services/DNR/DNRTrailsOPENDATA/MapServer/20','../data/dnrgeo.json',where="County IN ('Kent','Muskegon','Ottawa')")
