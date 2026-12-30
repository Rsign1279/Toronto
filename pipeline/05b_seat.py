"""Far buildings sit on a 25 m ground mesh; where it cuts across a slope, move a building that ends up >2.5 m off to the usual 1.2 m embed."""
import numpy as np
from geo import *
d=np.load('data/far.npz'); v,i,m=d['v'],d['i'],d['m'].copy(); fe=np.load('data/far_ext.npy'); s=25.; t=Terrain('data/terrain.npz'); x,y=m[:,0],m[:,1]
gx=fe[0]+np.floor((x-fe[0])/s)*s; gy=fe[1]+np.floor((y-fe[1])/s)*s; u,w=(x-gx)/s,(y-gy)/s; z=lambda a,b:t(gx+a*s,gy+b*s)
A,B,C,D=z(0,0),z(1,0),z(1,1),z(0,1); g=np.where(u>=w,A+(B-A)*u+(C-B)*w,A+(C-D)*u+(D-A)*w)-.4
lo=np.full(len(m),1e9); np.minimum.at(lo,i,v[...,2].min(1)); e=lo-g; k=abs(e)>2.5; dz=np.where(k,-1.2-e,0).astype('f4'); v=v.copy(); v[...,2]+=dz[i][:,None]; m[:,2]+=dz
np.savez('data/far.npz',v=v,i=i,m=m); print('far buildings reseated',k.sum())
