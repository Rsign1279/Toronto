"""Add survey footprints that the multipatch model lacks. 'Site Plan' records are skipped: many are unbuilt proposals."""
import numpy as np,cv2,pyogrio,shapely,mapbox_earcut as ec
from pyproj import Transformer
from geo import *
d=np.load('data/city.npz'); V,I,M=d['v'],d['i'],d['m']; ter=Terrain('data/terrain.npz'); st=2.; x0,y0=[float(q) for q in ll(BBOX[0]-.003,BBOX[1]-.003)]; x1,y1=[float(q) for q in ll(BBOX[2]+.003,BBOX[3]+.003)]
H=np.full((int((y1-y0)/st),int((x1-x0)/st)),-99.,'f4'); n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); L=np.linalg.norm(n,axis=1)+1e-9; k=(abs(n[:,2])/L>.25)&(L>.4); T=V[k]; z=T[...,2].mean(1); o=np.argsort(z); T=T[o]; z=z[o]
Q=np.round(np.stack([(T[...,0]-x0)/st,(T[...,1]-y0)/st],-1)*16).astype('i4')
for q,h in zip(Q,z): cv2.fillConvexPoly(H,q,float(h),8,4)
t=Transformer.from_crs(4326,3857,always_xy=True); a=t.transform(BBOX[0],BBOX[1]); b=t.transform(BBOX[2],BBOX[3])
m,_,g,fl=pyogrio.raw.read('data/raw/src/fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*a,*b),columns=['MAX_HEIGHT','AVG_HEIGHT','HEIGHT_SRC']); F=dict(zip(m['fields'],fl)); h=np.where(F['HEIGHT_SRC']=='Lidar-Derived',.35*F['MAX_HEIGHT']+.65*F['AVG_HEIGHT'],F['AVG_HEIGHT'])
G=shapely.simplify(shapely.force_2d(shapely.from_wkb(g)),.6); nV=[];nI=[];nM=[]; sk=0
for p0,hh,s in zip(G,h,F['HEIGHT_SRC']):
    if hh<1: continue
    for p in shapely.get_parts(p0):
        if p.area*.523<1: continue
        RR=[np.c_[merc(*np.array(k_.coords)[:-1].T)] for k_ in(p.exterior,*[h_ for h_ in p.interiors if shapely.Polygon(h_).area*.523>30])]; r=RR[0]
        if len(r)<3: continue
        c=r.mean(0); mask=np.zeros(H.shape,'u1') if False else None; lo=np.floor((r.min(0)-[x0,y0])/st).astype(int).clip(0); hi=np.ceil((r.max(0)-[x0,y0])/st).astype(int)+1; w=H[lo[1]:hi[1],lo[0]:hi[0]]
        if w.size==0: continue
        mk=np.zeros(w.shape,'u1'); cv2.fillPoly(mk,[np.round((k_-[x0,y0])/st-lo).astype('i4') for k_ in RR],1)
        if not mk.any(): continue
        q_=p.representative_point() if not p.contains(p.centroid) else p.centroid; cx,cy=[float(v) for v in merc(q_.x,q_.y)]; zt=float(ter(cx,cy)[0]); hole=H[min(max(int((cy-y0)/st),0),H.shape[0]-1),min(max(int((cx-x0)/st),0),H.shape[1]-1)]<zt+max(1.,.3*hh); med=np.median(w[mk>0])-zt
        if not hole and (med>.5*hh or (med>3 and hh<15)): continue
        if s=='Site Plan' and hh>15: sk+=1; continue
        if hole and med>.5*hh: hh=min(hh,med)
        q=sum(map(len,RR)); ends=np.cumsum([len(k_) for k_ in RR]); j=np.concatenate([np.roll(np.arange(e_-len(k_),e_),-1) for k_,e_ in zip(RR,ends)]); r=np.concatenate(RR); t3=ec.triangulate_float64(r,ends.astype('u4')).reshape(-1,3); B=np.c_[r,np.full(q,zt-1.5)]; U=np.c_[r,np.full(q,zt+hh)]; nV.append(np.concatenate([U[t3],np.stack([B,B[j],U[j]],1),np.stack([B,U[j],U],1)])); nI.append(np.full(len(nV[-1]),len(M)+len(nM))); nM.append((cx,cy,zt,hh,*np.ptp(r,0),0))
        w[mk>0]=np.maximum(w[mk>0],zt+hh)
nM=np.array(nM,'f4'); print('added',len(nM),'of which >50 m',(nM[:,3]>50).sum(),'site-plan skipped',sk); 
for r in nM[np.argsort(-nM[:,3])[:14]]: print(round(float(r[3])),[round(float(q),5) for q in inv(r[0],r[1])])
np.savez('data/city.npz',v=np.concatenate([V,*nV]).astype('f4'),i=np.concatenate([I,*nI]).astype('i4'),m=np.concatenate([M,nM])); np.savez_compressed('data/hmap.npz',h=H,x0=x0,y0=y0,st=st)
