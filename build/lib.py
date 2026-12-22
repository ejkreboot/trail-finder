import pickle,collections
from shapely.ops import transform,unary_union,linemerge
from shapely import STRtree,prepare
from pyproj import Transformer
D=pickle.load(open('ex.pkl','rb'))
_f=Transformer.from_crs(4326,26916,always_xy=True).transform
_b=Transformer.from_crs(26916,4326,always_xy=True).transform
P=lambda g:transform(_f,g)
U=lambda g:transform(_b,g)
MI=1609.344
