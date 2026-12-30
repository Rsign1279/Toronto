"""Hand corrections to the survey model, each with its evidence.
- A 212 m tower at 43.67115 N 79.38914 W is in the survey model but absent from every frame that would show it: cut to its podium.
- 11 Yorkville Ave stands at 43.67153 N 79.38833 W (triangulated from three frames, residual < 1 px) but the survey still has the old low-rise: added as a stepped shaft."""
import numpy as np,json,cv2
from geo import *
d=np.load('data/city.npz'); V,I,M=d['v'],d['i'],d['m']; c=V.mean(1); x,y=[float(q) for q in ll(-79.38914,43.67115)]
k=(np.hypot(c[:,0]-x,c[:,1]-y)<52)&(V[...,2].max(1)>62)&np.isin(I,np.unique(I[(np.hypot(c[:,0]-x,c[:,1]-y)<52)&(c[:,2]>230)])); print('cut',k.sum()); V,I=V[~k],I[~k]
# 8 Wellesley St W (43.66504 N 79.38531 W): the footprint prism is flat, the built crown slopes down to the west
wx,wy=[float(q) for q in ll(-79.38531,43.66504)]; P=V.reshape(-1,3); w=(np.hypot(P[:,0]-wx,P[:,1]-wy)<32)&(P[:,2]>150); 
if w.any():
    zt=P[w,2].max(); w&=P[:,2]>zt-1; q=P[w,0]; P[w,2]-=16*(q.max()-q)/np.ptp(q); V=P.reshape(-1,3,3); print('8 Wellesley crown sloped',w.sum())
ex,ey,ez=json.load(open('data/solve0.json'))['free']['el11']; g=float(Terrain('data/terrain.npz')(ex,ey)[0]); a=np.radians(-16.6); R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); T=[]
for hw,hd,z0,z1 in((13,12,g-1.5,ez-14),(9,8.5,ez-14,ez)):
    b=np.array([[-hw,-hd],[hw,-hd],[hw,hd],[-hw,hd]])@R+[ex,ey]; B=np.c_[b,[z0]*4]; U=np.c_[b,[z1]*4]
    T+=[U[[0,1,2]],U[[0,2,3]]]+[t for i in range(4) for t in(np.array([B[i],B[(i+1)%4],U[(i+1)%4]]),np.array([B[i],U[(i+1)%4],U[i]]))]
T=np.array(T,'f4'); V=np.concatenate([V,T]); I=np.r_[I,np.full(len(T),len(M))].astype('i4'); M=np.concatenate([M,np.array([[ex,ey,g,ez-g,26,24,0]],'f4')]); np.savez('data/city.npz',v=V,i=I,m=M)
h=np.load('data/hmap.npz'); H=h['h'].copy(); st=float(h['st']); X=float(h['x0'])+st*np.arange(H.shape[1]); Y=float(h['y0'])+st*np.arange(H.shape[0]); X,Y=np.meshgrid(X,Y); m=(np.hypot(X-x,Y-y)<52)&(H>62); H[m]=60; m=(abs(X-ex)<12.5)&(abs(Y-ey)<12.5); H[m]=ez; np.savez_compressed('data/hmap.npz',h=H,x0=h['x0'],y0=h['y0'],st=st); print('11 Yorkville h',round(ez-g,1))
