"""Terrain grid from the surveyed SURF_ELEV of lidar-derived building footprints (City of Toronto 3D Massing 2025)."""
import numpy as np, pyogrio, sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from pyproj import Transformer
from geo import *
SRC='data/raw/src/'
W=(-79.52,43.60,-79.27,43.76)
T=Transformer.from_crs(4326,3857,always_xy=True); a=T.transform(W[0],W[1]); b=T.transform(W[2],W[3])
m,_,g,fl=pyogrio.raw.read(SRC+'fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*a,*b),read_geometry=False,columns=['SURF_ELEV','HEIGHT_SRC','LONGITUDE','LATITUDE'])
F=dict(zip(m['fields'],fl)); k=(F['HEIGHT_SRC']=='Lidar-Derived')&(F['SURF_ELEV']>74)&(F['SURF_ELEV']<220)
x,y=ll(F['LONGITUDE'][k],F['LATITUDE'][k]); z=F['SURF_ELEV'][k]-LAKE_MSL
# drop survey records whose ground level contradicts everything around them (e.g. 125 m beside 76 m in the Port Lands)
for r in (400,250,250):
    t=cKDTree(np.c_[x,y]); _,i=t.query(np.c_[x,y],k=r//2,workers=4); med=np.median(z[i],1); mad=np.median(abs(z[i]-med[:,None]),1); ok=abs(z-med)<np.maximum(15,4.5*mad); print('rejected',(~ok).sum()); x,y,z=x[ok],y[ok],z[ok]
t=cKDTree(np.c_[x,y]); step=25.; xs=np.arange(-11500,9500,step); ys=np.arange(-5000,12800,step)
X,Y=np.meshgrid(xs,ys); d,i=t.query(np.c_[X.ravel(),Y.ravel()],k=12,workers=4)
w=1/(d+15)**1.5; zz=z[i]; med=np.median(zz,1,keepdims=True); w=w*(abs(zz-med)<6)+1e-9
G=gaussian_filter(((w*zz).sum(1)/w.sum(1)).reshape(X.shape),1.2)
np.savez_compressed('data/terrain.npz',x0=xs[0],y0=ys[0],step=step,z=G.astype('f4'))
from geo import Terrain
q=Terrain('data/terrain.npz')
for n,lo,la in [('CN Tower',-79.3871,43.6426),('Yonge/Bloor',-79.3868,43.6703),('Casa Loma',-79.4094,43.6780),('Union',-79.3806,43.6453)]: print(n,round(float(q(*ll(lo,la))[0])+75,1),'m MSL')
