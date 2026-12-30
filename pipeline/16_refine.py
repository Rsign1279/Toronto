"""Refine poses by matching the whole skyline, starting from the landmark solve."""
import numpy as np,json,sys,cv2,importlib.util
from scipy.optimize import minimize
from multiprocessing import Pool
sys.path[:0]=['pipeline','tools']
sp=importlib.util.spec_from_file_location('c15','pipeline/15_cameras.py'); c15=importlib.util.module_from_spec(sp); sp.loader.exec_module(c15); import score
from geo import *
J=json.load(open('data/solve0.json')); one,sky,el11=[np.array(J['free'][k]) for k in('one','sky','el11')]
def cloud():
    V,I,M=c15.V,c15.I,c15.M; f=np.load('data/far.npz'); out=[]
    for v,i,m in((V,I,M),(f['v'],f['i'],f['m'])):
        v=v[m[i,3]>28]; a=v.reshape(-1,3); out.append(a); b=np.roll(v,-1,1).reshape(-1,3); L=np.linalg.norm(a-b,axis=1); k=(L>6)&(abs(a[:,2]-b[:,2])<2)
        for t in np.linspace(.1,.9,9): out.append((a[k]*(1-t)+b[k]*t).astype('f4'))
    P=np.concatenate(out); P=P[~((np.hypot(P[:,0]+688,P[:,1]-2870)<50)&(P[:,2]>70))]  # tower the frames show is not built there
    q=np.unique(np.round(P/np.array([2,2,1.])).astype('i4'),axis=0).astype('f4')*np.array([2,2,1.],'f4')
    k=np.floor(q[:,:2]/3).astype('i8'); key=k[:,0]*100000+k[:,1]; o=np.lexsort((-q[:,2],key)); q=q[o][np.unique(key[o],return_index=True)[1]]
    def box(c,hw,z0): g=np.linspace(-hw,hw,16); X,Y=np.meshgrid(g,g); return np.concatenate([np.c_[c[0]+X.ravel(),c[1]+Y.ravel(),np.full(256,z)] for z in(c[2],c[2]-20,c[2]-60)])
    return np.concatenate([q,box(one,17,0),box(sky,17,0),box(el11,12,0)]).astype('f4')
C=None
ZMIN={'0905':25}
YMAX={'0540':2700}
def sky_of(c):
    R,U,f=c15.axes(*c[3:6]); q=C-np.array(c[:3],'f4'); z=q@f.astype('f4'); k=z>60; q,z=q[k],z[k]; F=160/np.tan(np.radians(c[6])/2); x=160+F*(q@R.astype('f4'))/z; y=90-F*(q@U.astype('f4'))/z; k=(x>=0)&(x<320)&(y>-200)&(y<180); xi=x[k].astype(int); yk=y[k]; o=np.argsort(-yk); s=np.full(320,179.); s[xi[o]]=yk[o]
    xs=np.arange(320)+.5-160; r=np.radians(c[5]); p=np.radians(c[4]); hy=90-(-F*np.tan(p)-0)*1.0  # horizon
    hor=90+(F*np.tan(p)+xs*np.sin(r))/np.cos(r); return np.minimum(s,hor)
def run(n):
    c0=np.array(J['cams'][n]); ref=score.skyline(score.load(f'reference/frames/t{n}.png')); X=c15.F[n]; Q={**c15.P,'one':one,'sky':sky,'el11':el11,'onec':one-np.array([0,0,24.])}; w=np.array([[.35 if k=='cn' else 1] for k,_,_ in X]); T=np.array([[a,b] for _,a,b in X]); XX=np.array([Q[k] for k,_,_ in X])
    S=np.array([60,60,15,1.,.4,.2,1.5]); ok=~np.isnan(ref)&(ref<150)
    if n in('0540','0801'): ok[305:]=False
    def cost(v):
        c=c0+v*S; s=sky_of(c); e=abs(s-ref)[ok]; uv,_=c15.proj(c,XX); return np.minimum(e,12).mean()+.25*np.minimum(np.hypot(*((uv-T)*w).T),15).mean()+.02*(v**2).sum()+max(0,ZMIN.get(n,60)-c[2])*.5+max(0,c[1]-YMAX.get(n,1e9))*.2
    a=cost(np.zeros(7)); r=minimize(cost,np.zeros(7),method='Nelder-Mead',options=dict(maxfev=450,initial_simplex=np.vstack([np.zeros(7),np.eye(7)*.8]),adaptive=True)); c=c0+r.x*S; uv,_=c15.proj(c,XX); e=np.hypot(*(uv-T).T)
    return n,c.tolist(),a,r.fun,float(np.median(abs(sky_of(c)-ref)[ok])),float(np.median(e)),float(np.mean(abs(sky_of(c)-ref)[ok]))/180
if __name__=='__main__':
    C=cloud(); print('cloud',len(C)); N=sys.argv[1].split(',') if len(sys.argv)>1 else [n for n in J['cams'] if n not in('0130','0510','0920')]; out={}
    with Pool(4) as p:
        for n,c,a,b,m,e,mae in p.imap_unordered(run,N): out[n]=c; print(n,'cost %.2f->%.2f sky med %.1fpx landmark med %.1fpx mae %.3f'%(a,b,m,e,mae),np.round(c,1).tolist(),flush=True)
    
    try: old=json.load(open('data/solve1.json'))
    except FileNotFoundError: old={}
    old.update(out); json.dump(old,open('data/solve1.json','w'),indent=1)
