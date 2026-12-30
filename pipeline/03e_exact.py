"""Exact pass: any surveyed footprint whose interior point still has no mesh above it gets an extruded prism. 'Site Plan' records over 15 m stay out (unbuilt proposals)."""
import numpy as np,pyogrio,shapely,mapbox_earcut as ec
from geo import *
from pyproj import Transformer
d=np.load('data/city.npz'); V,I,M=d['v'],d['i'],d['m']; ter=Terrain('data/terrain.npz'); T=Transformer.from_crs(4326,3857,always_xy=True); a=T.transform(BBOX[0],BBOX[1]); b=T.transform(BBOX[2],BBOX[3])
m,_,g,fl=pyogrio.raw.read('data/raw/src/fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*a,*b),columns=['AVG_HEIGHT','HEIGHT_SRC']); F=dict(zip(m['fields'],fl)); G=shapely.force_2d(shapely.from_wkb(g))
p=shapely.centroid(G); p=np.where(shapely.contains(G,p),p,shapely.point_on_surface(G)); c=shapely.get_coordinates(p); x,y=merc(c[:,0],c[:,1])
A=V[...,:2]; mn,mx=A.min(1),A.max(1); C=25.; cell={}
big=(mx-mn).max(1)
from collections import defaultdict
lo=np.floor(mn/C).astype(int); hi=np.floor(mx/C).astype(int); want=set(zip(np.floor(x/C).astype(int).tolist(),np.floor(y/C).astype(int).tolist())); D=defaultdict(list)
one=(lo==hi).all(1); 
for t,(i,j) in zip(np.where(one)[0].tolist(),lo[one].tolist()):
    D[(i,j)].append(t)
for t in np.where(~one)[0]:
    for i in range(lo[t,0],hi[t,0]+1):
        for j in range(lo[t,1],hi[t,1]+1): D[(i,j)].append(t)
nV=[];nI=[];nM=[];skip=0
for k in range(len(x)):
    t=D.get((int(np.floor(x[k]/C)),int(np.floor(y[k]/C))),[]); P=np.array([x[k],y[k]]); ok=False
    if t:
        q=A[t]; s=np.stack([(q[:,(i+1)%3,0]-q[:,i,0])*(P[1]-q[:,i,1])-(q[:,(i+1)%3,1]-q[:,i,1])*(P[0]-q[:,i,0]) for i in range(3)],1); ar=abs((q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0])); ok=(((s>=0).all(1)|(s<=0).all(1))&(ar>1e-3)).any()
    if ok: continue
    h=max(float(F['AVG_HEIGHT'][k]),2.5)
    if F['HEIGHT_SRC'][k]=='Site Plan' and h>15: skip+=1; continue
    zt=float(ter(x[k],y[k])[0])
    for q in shapely.get_parts(G[k]):
        R=[np.c_[merc(*np.array(r.coords)[:-1].T)] for r in(q.exterior,*q.interiors)]; e=np.cumsum([len(r) for r in R]); r=np.concatenate(R); j=np.concatenate([np.roll(np.arange(E-len(u),E),-1) for u,E in zip(R,e)])
        t3=ec.triangulate_float64(r,e.astype('u4')).reshape(-1,3); n=len(r); B=np.c_[r,np.full(n,zt-1.5)]; U=np.c_[r,np.full(n,zt+h)]; w=np.concatenate([U[t3],np.stack([B,B[j],U[j]],1),np.stack([B,U[j],U],1)]); nV.append(w); nI.append(np.full(len(w),len(M)+len(nM)))
    nM.append((x[k],y[k],zt,h,*np.ptp(r,0),0))
nM=np.array(nM,'f4'); print('exact pass added',len(nM),'>50 m',(nM[:,3]>50).sum(),'site-plan left out',skip,'of',len(x))
np.savez('data/city.npz',v=np.concatenate([V,*nV]).astype('f4'),i=np.concatenate([I,*nI]).astype('i4'),m=np.concatenate([M,nM]))
