"""Self-check of 00-foundation criteria 4 and 5 (the tester measures them independently)."""
import numpy as np,pyogrio,shapely
from geo import *
from pyproj import Transformer
d=np.load('data/city_units.npz'); V,I,M=d['v'],d['i'],d['m']; ter=Terrain('data/terrain.npz')
for nm,(v,i,m) in dict(near=(V,I,M),far=(lambda f:(f['v'],f['i'],f['m']))(np.load('data/far.npz'))).items():
    lo=np.full(len(m),1e9); np.minimum.at(lo,i,v[...,2].min(1)); e=lo-ter(m[:,0],m[:,1]); print(nm,'nan',np.isnan(v).sum(),'floating',(e>3).sum(),'sunk',(e<-3).sum(),'of',len(m)); 
    for k in np.argsort(-abs(e))[:3]: print('  worst',np.round(e[k],1),np.round(m[k,:4],0),np.round(inv(m[k,0],m[k,1]),5))
T=Transformer.from_crs(4326,3857,always_xy=True); a=T.transform(BBOX[0],BBOX[1]); b=T.transform(BBOX[2],BBOX[3])
m,_,g,fl=pyogrio.raw.read('data/raw/src/fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*a,*b),columns=['AVG_HEIGHT','HEIGHT_SRC']); F=dict(zip(m['fields'],fl)); G=shapely.force_2d(shapely.from_wkb(g)); p=shapely.centroid(G); p=np.where(shapely.contains(G,p),p,shapely.point_on_surface(G)); c=shapely.get_coordinates(p); lo,la=Transformer.from_crs(3857,4326,always_xy=True).transform(c[:,0],c[:,1]); x,y=merc(c[:,0],c[:,1]); k=(lo>BBOX[0])&(lo<BBOX[2])&(la>BBOX[1])&(la<BBOX[3]); x,y=x[k],y[k]; h=F['AVG_HEIGHT'][k]; s=F['HEIGHT_SRC'][k]
# point in projected triangle test through a cell index
A=V[...,:2]; mn,mx=A.min(1),A.max(1); C=10.; from collections import defaultdict
rng=np.random.default_rng(5); q=rng.choice(len(x),4000,replace=False); hit=np.zeros(4000,bool); o=np.argsort(mn[:,0]); mnx=mn[o,0]; w=(mx-mn)[:,0].max()
for j,t in enumerate(q):
    P=np.array([x[t],y[t]]); a_,b_=np.searchsorted(mnx,[P[0]-120,P[0]]); c_=o[a_:b_]; c_=c_[(mx[c_,0]>=P[0])&(mn[c_,1]<=P[1])&(mx[c_,1]>=P[1])]
    if len(c_): t3=A[c_]; d_=np.stack([(lambda e,r:e[:,0]*r[:,1]-e[:,1]*r[:,0])(t3[:,(i+1)%3]-t3[:,i],P-t3[:,i]) for i in range(3)],1); hit[j]=((d_>=-1e-3).all(1)|(d_<=1e-3).all(1)).any()
print('covered %.4f'%hit.mean(),'misses',(~hit).sum()); ms=q[~hit]; import collections; print(collections.Counter(s[ms]),'heights',np.round(h[ms],1)[:40])
