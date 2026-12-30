"""Global search for single frames whose joint solve is ambiguous."""
import numpy as np,json,importlib.util,sys
from scipy.optimize import least_squares
sp=importlib.util.spec_from_file_location('c','pipeline/15_cameras.py'); c=importlib.util.module_from_spec(sp); sp.loader.exec_module(c)
P=dict(c.P); J=json.load(open('data/solve0.json')); P['sky']=np.array([441.7,-284.9,352]); B_=c.B_
P['hp1']=c.at(B_,380,460,20); P['hp2']=c.at(B_,325,460,20); P['shore']=c.at(B_,560,650,ground=True)
F={'0905':[('cn',160.5,1),('pod',160,43),('cc1',87.5,70),('cc2',97.5,75),('ice',197,62),('ice2',180,64.5),('hp1',221,58),('hp2',213,61),('west2',244,86),('cibc',290,59),('sky',314,24)],
'0920':[('west2',166,60),('west1',142,67),('wbase',166,143),('hp1',95,-8),('hp2',71,-14),('cibc',269,-22)],
'0130':[('aura',218,30),('u488',142,30),('kerr',150,145),('dund',60,117)]}
if len(sys.argv)>1: F.update(json.loads(sys.argv[1]))
rng=np.random.default_rng(1); out={}
for n,S0 in (('0905',[(-1500,2500),(-3200,-1400),(20,120),(-60,20),(-3,5),(-.5,.5),(20,70)]),('0920',[(-1500,2500),(-3200,-1400),(20,120),(-60,20),(-2,3),(-.5,.5),(6,25)]),('0130',[(300,2500),(1000,2600),(200,500),(235,290),(-22,-8),(-.3,.3),(25,75)])):
    X=np.array([P[k] for k,_,_ in F[n]]); T=np.array([[a,b] for _,a,b in F[n]]); lo,hi=np.array(S0,float).T; lo[5],hi[5]=-1.5,1.5; best=[]
    def res(v):
        uv,z=c.proj(v,X); e=(uv-T)/2; e[z<50]=100; e[[k=='cn' for k,_,_ in F[n]],1]*=.4; return np.r_[np.clip(e,-300,300).ravel(),v[5]/.5]
    for i in range(60):
        v0=rng.uniform(lo,hi); q=X.mean(0)-v0[:3]; v0[3]=np.clip((np.degrees(np.arctan2(q[0],q[1])) if n!='0130' else np.degrees(np.arctan2(q[0],q[1]))%360),lo[3]+.1,hi[3]-.1)
        try: s=least_squares(res,v0,bounds=(lo,hi),loss='soft_l1',x_scale=[300,300,40,5,3,.5,8],max_nfev=150); best.append((s.cost,s.x))
        except Exception as e: pass
    best.sort(key=lambda q:q[0]); out[n]=best[0][1].tolist()
    for b in best[:4:3]: uv,_=c.proj(b[1],X); print(n,round(b[0],1),np.round(b[1],1).tolist(),{k:tuple(np.round(u-t,1).tolist()) for (k,_,_),u,t in zip(F[n],uv,T)})
json.dump(out,open('data/solve_ms.json','w'))
