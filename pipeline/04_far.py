"""Far-field: extruded survey footprints outside the detailed box."""
import numpy as np,pyogrio,shapely,mapbox_earcut as ec
from pyproj import Transformer
from geo import *
T=Transformer.from_crs(4326,3857,always_xy=True); a=T.transform(-79.60,43.58); b=T.transform(-79.25,43.77)
m,_,g,fl=pyogrio.raw.read('data/raw/src/fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*a,*b),columns=['MAX_HEIGHT','AVG_HEIGHT','HEIGHT_SRC','LONGITUDE','LATITUDE'])
F=dict(zip(m['fields'],fl)); lo,la=F['LONGITUDE'],F['LATITUDE']
h=np.where(F['HEIGHT_SRC']=='Lidar-Derived',.35*F['MAX_HEIGHT']+.65*F['AVG_HEIGHT'],F['AVG_HEIGHT'])
k=np.where(~((lo>BBOX[0])&(lo<BBOX[2])&(la>BBOX[1])&(la<BBOX[3]))&(h>2.5)&(h<260))[0]
G=shapely.force_2d(shapely.from_wkb(g[k])); hh=h[k]; G=np.where(hh<14,shapely.oriented_envelope(G),shapely.simplify(G,2.5)); D=np.hypot(*ll(lo[k],la[k])); keep=~((hh<14)&(shapely.area(G)*.523<np.where(D>8000,140,70))); G=G[keep]; k=k[keep]; ter=Terrain('data/terrain.npz'); V=[];I=[];M=[]
for q,i in zip(G,k):
    for p in (q.geoms if q.geom_type=='MultiPolygon' else [q]):
        if p.is_empty or p.area<60: continue
        r=np.array(p.exterior.coords)[:-1]
        if len(r)<3: continue
        x,y=merc(r[:,0],r[:,1]); r=np.c_[x,y]; c=np.array(p.centroid.coords[0]); c=np.array(merc(*c)).ravel(); M.append((c[0],c[1],0,h[i],*np.ptp(r,0),0)); 
        n=len(r); t=ec.triangulate_float64(r,np.array([n],'u4')).reshape(-1,3); B=np.c_[r,np.full(n,-1.2)]; U=np.c_[r,np.full(n,h[i])]; j=np.roll(np.arange(n),-1)
        w=np.concatenate([U[t],np.stack([B,B[j],U[j]],1),np.stack([B,U[j],U],1)]); V.append(w); I.append(np.full(len(w),len(M)-1,'i4'))
M=np.array(M,'f4'); M[:,2]=ter(M[:,0],M[:,1]); V=np.concatenate(V).astype('f4'); I=np.concatenate(I); lo=np.full((len(M),2),1e9); hi=-lo
for q in range(2): np.minimum.at(lo[:,q],I,V[...,q].min(1)); np.maximum.at(hi[:,q],I,V[...,q].max(1))
M[:,2]=(M[:,2]+ter(*((lo+hi)/2).T))/2; V[...,2]+=M[I,2][:,None]
np.savez('data/far.npz',v=V,i=I,m=M); print('far',len(M),'tris',len(V))
