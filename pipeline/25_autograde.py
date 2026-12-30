"""Fit each shot's grade (exposure, white balance, haze, sky gradient) to coarse colour statistics of its frame: a few numbers, never pixels.
usage: 25_autograde.py exrdir"""
import sys,json,numpy as np,cv2,importlib.util
from scipy.optimize import minimize
from multiprocessing import Pool
sp=importlib.util.spec_from_file_location('g','pipeline/30_grade.py'); g=importlib.util.module_from_spec(sp); sp.loader.exec_module(g); sys.path.insert(0,'tools'); import score
C=json.load(open('pipeline/cams.json')); D=sys.argv[1]
lab=lambda q:cv2.cvtColor((q[...,::-1]/255).astype('f4'),cv2.COLOR_BGR2LAB)
def cells(L,m): return np.array([L[c][m[c]].mean(0) if m[c].mean()>.4 else [np.nan]*3 for c in(np.s_[i*15:(i+1)*15,j*20:(j+1)*20] for i in range(12) for j in range(16))])
def job(k):
    R,Z=g.read(f'{D}/t{k}.exr'); R=cv2.resize(R,(320,180),interpolation=cv2.INTER_AREA); Z=cv2.resize(Z,(320,180),interpolation=cv2.INTER_NEAREST); ref=score.load(f'reference/frames/t{k}.png')[...,::-1].astype(float); c=dict(C[k]); g0=dict(c.get('grade',{}))
    A=R[...,3]; m=score.MASK; Lr=lab(ref); T=cells(Lr,m); base=['sky_top','sky_mid','sky_hor','sky_left','haze']; s=(A<.02)&m; med=np.median(ref[s],0) if s.sum()>50 else np.array([200,215,230.])
    def el(rows): q=ref[rows][s[rows]]; return np.median(q,0) if len(q)>30 else med
    f=160/np.tan(np.radians(c['fov'])/2); g0.setdefault('top_el',float(max(4,c['pitch']+np.degrees(np.arctan(85/f))))); g0['mid_el']=g0['top_el']*.35
    v0=np.r_[0,.0,0,0,1,1,np.log(12000),el(np.s_[:25]),el(np.s_[25:55]),el(np.s_[50:100]),el(np.s_[:60]),.6*el(np.s_[50:100])+.4*np.array([185,203,220.])]
    S=np.r_[.8,.07,.07,.03,.25,.25,.7,np.full(12,9.),np.full(3,7.)]
    def mk(x): v=v0+x*S; q=dict(g0); q.update(ev=float(v[0]),wb=[float(np.exp(v[1])),1.,float(np.exp(v[2]))],lift=float(np.clip(v[3],0,.12)),contrast=float(np.clip(v[4],.75,1.3)),sat=float(np.clip(v[5],.6,1.6)),vis=float(np.exp(np.clip(v[6],7.8,11)))); [q.__setitem__(n,[float(t) for t in np.clip(v[7+3*i:10+3*i],0,255)]) for i,n in enumerate(base)]; return q
    def cost(x):
        c['grade']=mk(x); L=lab(g.grade(R,Z,c).astype(float)); a=cells(L,m); e=np.linalg.norm(a-T,axis=1); fg=(A>.5)&m; sd=abs(L[fg].std(0)-Lr[fg].std(0)); return np.nanmean(e)+.35*sd.sum()+.12*(x**2).mean()
    x=min((np.r_[e,np.zeros(5),vv,np.zeros(15)] for e in(-3,-2,-1,0,1,2) for vv in(-1.5,-.5,.8)),key=lambda q:cost(q)-.12*(q**2).mean()); best=cost(x); st=np.full(22,.6)
    for it in range(26):
        for i in range(22):
            for sg in(1,-1):
                y=x.copy(); y[i]+=sg*st[i]; q=cost(y)
                if q<best-1e-4: best,x=q,y; st[i]*=1.25; break
            else: st[i]*=.55
        if st.max()<.03: break
    return k,mk(x),best
if __name__=='__main__':
    import glob,os; N=[os.path.basename(p)[1:-4] for p in glob.glob(D+'/t*.exr')]; L=json.load(open('pipeline/looks.json'))
    with Pool(4) as p:
        for k,q,b in p.imap_unordered(job,[n for n in N if n in C]): L[k]['grade']=q; print(k,round(b,2),'ev %.2f vis %.0f'%(q['ev'],q['vis']),flush=True)
    json.dump(L,open('pipeline/looks.json','w'),indent=1)
