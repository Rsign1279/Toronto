import numpy as np,json,importlib.util
from scipy.optimize import least_squares
sp=importlib.util.spec_from_file_location('c','pipeline/15_cameras.py'); c=importlib.util.module_from_spec(sp); sp.loader.exec_module(c); P=c.P; rng=np.random.default_rng(2)
s1=json.load(open('data/solve1.json')); q=np.array(s1['0905']); ov={}
def go(n,F,lo,hi,N,reg=None):
    X=np.array([P[k] for k,_,_ in F]); T=np.array([[a,b] for _,a,b in F]); lo,hi=np.array(lo,float),np.array(hi,float); B=[]
    def res(v): uv,z=c.proj(v,X); e=(uv-T)/2; e[z<50]=100; return np.clip(e,-300,300).ravel()
    for i in range(N):
        v0=rng.uniform(lo,hi); d=X.mean(0)-v0[:3]; y=np.degrees(np.arctan2(d[0],d[1])); y=y%360 if lo[3]>90 else y; v0[3]=np.clip(y,lo[3]+.1,hi[3]-.1)
        s=least_squares(res,v0,bounds=(lo,hi),loss='soft_l1',x_scale=[300,300,40,5,3,.5,8],max_nfev=120); B.append((s.cost,s.x))
    B.sort(key=lambda t:t[0]); seen=[]
    for co,x in B:
        if all(np.hypot(*(x[:2]-y[:2]))>150 for y in seen):
            seen.append(x); uv,_=c.proj(x,X); print(n,round(co,1),np.round(x,1).tolist(),{k:tuple(np.round(u-t,1).tolist()) for (k,_,_),u,t in zip(F,uv,T)})
        if len(seen)>2: break
    return B[0][1].tolist()
ov['0920']=go('0920',[('west2',166,60),('west1',142,67),('wbase',166,143),('hp1',95,-8),('hp2',71,-14),('cibc',269,-22)],[q[0]-250,q[1]-250,25,-65,-3,-1,6],[q[0]+250,q[1]+250,90,-45,4,1,16],30)
for tag,F in (('A',[('aura',218,30),('u488',142,30),('hall',33,75),('kerr',150,145),('dund',60,117)]),('B',[('aura',218,30),('u488',142,30),('hall',33,75)])):
    r=go('0130'+tag,F,[100,900,180,225,-25,-1,25],[2600,2800,480,290,-3,1,72],50)
    if tag=='A': ov['0130']=r
json.dump(ov,open('pipeline/pose_overrides.json','w'))
