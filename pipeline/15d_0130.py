"""0130 looks WSW over the Garden District: Aura, 488 University, City Hall, the Kerr Hall quad (surveyed corners), and College Street as a weak line."""
import numpy as np,json,importlib.util,io,contextlib,sys
from scipy.optimize import least_squares
sp=importlib.util.spec_from_file_location('c','pipeline/15_cameras.py'); c=importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(c)
P=c.P; q=lambda x,y:np.array([x,y,float(c.ter(x,y)[0])+10.])
F=[('aura',P['aura'],218,31,1.5),('u488',P['u488'],142,30,1.5),('hall',P['hall'],38,76,8),('SW',q(64,1418),128,141,4),('NW',q(29,1534),170,141,4),('SE',q(173,1451),126,158,4),('NE',q(139,1567),168,160,4)]
X=np.array([f[1] for f in F]); T=np.array([f[2:4] for f in F],float); w=np.array([[f[4]] for f in F])
R=np.array([c.g(la,lo) for la,lo in((43.6613,-79.3832),(43.65975,-79.3902),(43.65795,-79.3999),(43.6563,-79.4075))])
def solve(cw):
    def res(v):
        uv,z=c.proj(v,X); e=(uv-T)/w; e[z<50]=80; q,z2=c.proj(v,R); l=(q[:,0]-(297-(110-q[:,1])*.04))/cw; l[z2<50]=80; return np.r_[np.clip(e,-300,300).ravel(),l,v[5]/1.5]
    rng=np.random.default_rng(0); B=[]
    for i in range(50):
        v0=np.r_[rng.uniform([200,1000,200],[1800,2400,600]),rng.uniform(235,265),rng.uniform(-22,-6),0,rng.uniform(25,75)]
        s=least_squares(res,v0,loss='soft_l1',x_scale=[300,300,60,5,3,.5,8],max_nfev=200); B.append((s.cost,s.x))
    return min(B,key=lambda q:q[0])
for cw in(100,4):
    co,x=solve(cw); print('college sigma',cw,round(co,1),np.round(x,1).tolist(),{f[0]:np.round(u-t,1).tolist() for f,u,t in zip(F,c.proj(x,X)[0],T)},'college',np.round(c.proj(x,R)[0],0).tolist())
J=json.load(open('pipeline/pose_overrides.json')); J['0130']=x.tolist(); json.dump(J,open('pipeline/pose_overrides.json','w'))
