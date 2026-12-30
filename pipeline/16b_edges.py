"""Register frames with few identifiable landmarks: draw the height field as a pseudo-image and maximise edge agreement with the frame.
usage: 16b_edges.py seconds frame[,frame..]  -> data/solve2.json"""
import numpy as np,json,sys,time,cv2,os
from multiprocessing import Pool
sys.path[:0]=['pipeline','tools']; import score
from geo import *
def pts():
    h=np.load('data/hmap.npz'); H,x0,y0=h['h'].copy(),float(h['x0']),float(h['y0']); ny,nx=H.shape; X,Y=np.meshgrid(x0+2*np.arange(nx),y0+2*np.arange(ny)); T=Terrain('data/terrain.npz')(X.ravel(),Y.ravel()).reshape(H.shape); b=H>T+2
    H[(np.hypot(X+688,Y-2870)<50)&(H>70)]=55
    J=json.load(open('data/solve0.json'))['free']
    for k,r in(('one',17),('sky',18),('el11',13)): m=(abs(X-J[k][0])<r)&(abs(Y-J[k][1])<r); H[m]=J[k][2]; b|=m
    Z=np.where(b,H,T); lo=Z.copy()
    for a,s in((0,1),(0,-1),(1,1),(1,-1)): lo=np.minimum(lo,np.roll(Z,s,a))
    P=[np.c_[X[b],Y[b],Z[b],np.ones(b.sum())]]; g=~b; g[::2]=0; g[:,::2]=0; P.append(np.c_[X[g],Y[g],Z[g],np.full(g.sum(),.75)])
    w=b&(Z-lo>3); xw,yw,zw,lw=X[w],Y[w],Z[w],lo[w]
    # wall shade depends on facing: gradient direction of the height field
    gy,gx=np.gradient(cv2.blur(Z,(3,3))); an=np.arctan2(gy[w],gx[w]); sh=.25+.12*np.cos(an-1.1)
    for i in range(1,130):
        k=zw-2.2*i>lw; 
        if not k.any(): break
        P.append(np.c_[xw[k],yw[k],zw[k]-2.2*i,sh[k]])
    return np.concatenate(P).astype('f4')
def axes(yaw,pit,rol):
    h,p,r=np.radians([yaw,pit,rol]); f=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); R=np.array([np.cos(h),-np.sin(h),0]); U=np.cross(R,f); return R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r),f
def draw(Q,c,W=320,HH=180):
    R,U,f=[a.astype('f4') for a in axes(*c[3:6])]; q=Q[:,:3]-np.array(c[:3],'f4'); z=q@f; F=W/2/np.tan(np.radians(c[6])/2); k=z>40; q,z,s=q[k],z[k],Q[k,3]; x=(W/2+F*(q@R)/z); y=(HH/2-F*(q@U)/z); k=(x>=0)&(x<W)&(y>=0)&(y<HH); i=y[k].astype('i4')*W+x[k].astype('i4'); z,s=z[k],s[k]
    o=np.argsort(-z,kind='stable'); I=np.full(W*HH,1.6,'f4'); D=np.full(W*HH,3e4,'f4'); I[i[o]]=s[o]; D[i[o]]=z[o]; I=I.reshape(HH,W); D=D.reshape(HH,W); D=cv2.erode(D,np.ones((3,3))); hz=np.exp(-D/6000); return cv2.medianBlur(I,3)*hz+1.3*(1-hz),np.log(D)
def E(g,s): return cv2.GaussianBlur(np.minimum(np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1)),1.2),(0,0),s)
def marks():
    import importlib.util,io,contextlib
    sp=importlib.util.spec_from_file_location('c','pipeline/15_cameras.py'); c=importlib.util.module_from_spec(sp)
    with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(c)
    Q={**c.P,**{k:np.array(v) for k,v in json.load(open('data/solve0.json'))['free'].items()}}; Q['onec']=Q['one']-np.array([0,0,24.]); return {n:(np.array([Q[k] for k,_,_ in f]),np.array([[a,b] for _,a,b in f],float),np.array([[.35 if k=='cn' else 1] for k,_,_ in f])) for n,f in c.F.items()}
def pen(c,L,hm):
    X,T,w=L; R,U,f=axes(*c[3:6]); q=X-np.array(c[:3]); z=np.maximum(q@f,1); F=160/np.tan(np.radians(c[6])/2); e=np.hypot(*((np.c_[160+F*(q@R)/z,90-F*(q@U)/z]-T)*w).T)
    H,x0,y0=hm; j,i=int((c[1]-y0)/2),int((c[0]-x0)/2); in_=0<=j-4 and j+5<H.shape[0] and 0<=i-4 and i+5<H.shape[1] and H[j-4:j+5,i-4:i+5].max()>c[2]-4; return .012*np.minimum(e,20).mean()+.02*max(0,np.median(e)-3)+(.5 if in_ else 0)
def job(a):
    n,c0,sp,T,seed=a; rng=np.random.default_rng(seed); r=score.load(f'reference/frames/t{n}.png'); r=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype('f4')/90; M=score.MASK.copy()
    if n=='0540': M[:,305:]=0
    c0=np.array(c0,float); d=np.array([np.sin(np.radians(c0[3])),np.cos(np.radians(c0[3]))]); q=PT[:,:2]-c0[:2]; L=q@d; k=(L>-250)&(L<4500)&(abs(q@np.array([d[1],-d[0]]))<L*np.tan(np.radians(c0[6]/2+12))+400); Q=PT[k]; far=L[k]>1800; Q=Q[~far|(rng.random(len(Q))<.4)]; Qf,Qc=Q,Q[rng.random(len(Q))<.22]
    Rf=[(s,E(r,s)[M]) for s in(1.2,3.)]
    LM=MK[n]; m2=cv2.resize(M.astype('u1'),(160,90),interpolation=cv2.INTER_NEAREST)>0; r2=cv2.resize(r,(160,90),interpolation=cv2.INTER_AREA); R2=[(s,E(r2,s)[m2]) for s in(1.,2.)]
    def f(c,fine=True):
        v=-pen(c,LM,HM)
        if not fine:
            I,D=draw(Qc,c,160,90)
            for s,t in R2: v+=.5*np.corrcoef((E(I,s)+.5*E(D,s))[m2],t)[0,1]
            return v
        I,D=draw(Qf,c)
        for (s,t),w in zip(Rf,(.5,.5)): v+=w*np.corrcoef((E(I,s)+.5*E(D,s))[M],t)[0,1]
        return v
    S=np.array(sp,float); a0=f(c0); fine=False; best,b=c0.copy(),f(c0,False); t0=time.time(); sc=1.; n_=0
    while time.time()-t0<T:
        if not fine and time.time()-t0>.6*T: fine=True; b=f(best); sc=.25
        m=rng.random(7)<.5; c=best+S*sc*rng.normal(size=7)*m
        if rng.random()<.35: # slide sideways and re-aim, so distant towers stay put
            g=rng.normal()*S[0]*sc; c=best.copy(); h=np.radians(best[3]); c[0]+=g*np.cos(h); c[1]-=g*np.sin(h); c[3]-=np.degrees(g/2000)
        c[2]=max(c[2],100); c[6]=np.clip(c[6],15,85); v=f(c,fine); n_+=1
        if v>b: b,best=v,c; sc=min(sc*1.3,1.5)
        else: sc=max(sc*.985,.04)
        if sc<=.041: sc=.6
    return n,a0,b,best.tolist(),n_
if __name__=='__main__':
    PT=pts(); MK=marks(); _h=np.load('data/hmap.npz'); HM=(_h['h'],float(_h['x0']),float(_h['y0'])); print('points',len(PT),flush=True); C=json.load(open('pipeline/cams.json')); C={k:[*c['pos'],c['yaw'],c['pitch'],c['roll'],c['fov']] for k,c in C.items()}
    N=sys.argv[2].split(','); T=float(sys.argv[1]); big=[70,70,30,2,1.5,.4,4]; J=[(n,C[n],big,T,s) for n in N for s in range(max(1,4//len(N)))]
    with Pool(4) as p: R=p.map(job,J,chunksize=1)
    out=json.load(open('data/solve2.json')) if os.path.exists('data/solve2.json') else {}
    for n in N: r=max((q for q in R if q[0]==n),key=lambda q:q[2]); out[n]=r[3]; print(n,'corr %.3f -> %.3f evals %d'%(r[1],r[2],r[4]),np.round(r[3],1).tolist(),[round(q[2],3) for q in R if q[0]==n])
    json.dump(out,open('data/solve2.json','w'),indent=1)
