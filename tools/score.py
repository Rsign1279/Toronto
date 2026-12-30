"""Render-vs-frame metrics. usage: score.py renders_dir [out.json]"""
import sys,json,os,numpy as np,cv2
REF='reference/frames'; SCORED='0120 0130 0154 0218 0318 0510 0530 0540 0731 0905 0920 0940'.split(); W,H=320,180
def load(p): return cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_AREA)
MASK=np.ones((H,W),bool); MASK[:22,:51]=0; MASK[164:,:72]=0
def skyline(im):
    """first row per column where strong structure starts; None if the frame shows no sky"""
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(3,3),0).astype(float)
    e=abs(cv2.Sobel(g,cv2.CV_64F,0,1))+abs(cv2.Sobel(g,cv2.CV_64F,1,0)); e[:3]=0; y=np.full(W,H,float)
    for x in range(W):
        k=np.where(e[:,x]>60)[0]; y[x]=k[0] if len(k) else H
    y[:51]=np.nan; return y
def ssim(a,b,m):
    a,b=[cv2.GaussianBlur(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(float),(0,0),4) for q in (a,b)]
    f=lambda q:cv2.GaussianBlur(q,(0,0),5); ma,mb=f(a),f(b); va,vb,c=f(a*a)-ma**2,f(b*b)-mb**2,f(a*b)-ma*mb
    return float((((2*ma*mb+6.5)*(2*c+58.5))/((ma**2+mb**2+6.5)*(va+vb+58.5)))[m].mean())
def grad(a):
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(float); return cv2.GaussianBlur(np.hypot(cv2.Sobel(g,cv2.CV_64F,1,0),cv2.Sobel(g,cv2.CV_64F,0,1)),(0,0),3)
def score(r,f):
    a,b=load(r),load(f); s,t=skyline(a),skyline(b); o={}
    o['skyline_mae']=float(np.nanmean(abs(s-t))/H) if np.nanmedian(t)>25 else None
    L=[cv2.cvtColor((q/255).astype('f4'),cv2.COLOR_BGR2LAB) for q in (a,b)]; d=[]
    for i in range(8):
        for j in range(8):
            c=np.s_[i*H//8:(i+1)*H//8,j*W//8:(j+1)*W//8]; m=MASK[c]
            if m.mean()>.5: d.append(np.linalg.norm(L[0][c][m].mean(0)-L[1][c][m].mean(0)))
    o['lab_dE']=float(np.mean(d)); o['ssim_blur']=ssim(a,b,MASK); o['edge_corr']=float(np.corrcoef(grad(a)[MASK],grad(b)[MASK])[0,1]); return o
if __name__=='__main__':
    R={n:score(f'{sys.argv[1]}/t{n}.png',f'{REF}/t{n}.png') for n in SCORED if os.path.exists(f'{sys.argv[1]}/t{n}.png')}
    med={k:round(float(np.median([v[k] for v in R.values() if v[k] is not None])),4) for k in ('skyline_mae','lab_dE','ssim_blur','edge_corr')}
    out={'median':med,'frames':R,'n':len(R)}; print(json.dumps(out,indent=1)); len(sys.argv)>2 and json.dump(out,open(sys.argv[2],'w'),indent=1)
