"""EXR -> PNG: exposure, aerial haze from depth, procedural sky, tone curve. usage: 30_grade.py cams.json exrdir outdir [W]"""
import sys,json,os,glob,math,numpy as np,cv2,OpenEXR
def read(p):
    with OpenEXR.File(p) as f:
        ch={}
        for part in f.parts:
            for n,c in part.channels.items(): ch[n]=c.pixels
    C=next(v for n,v in ch.items() if 'Combined' in n and v.ndim==3); Z=next(v for n,v in ch.items() if 'Depth' in n)
    return C.astype('f4'),np.squeeze(Z).astype('f4')
def noise(sh,sc,rng,oct=5):
    o=np.zeros(sh,'f4'); a=1
    for i in range(oct):
        n=max(2,int(sc*2**i)); g=rng.random((n+3,int(n*.7)+3)).astype('f4'); o+=a*cv2.resize(g,sh[::-1],interpolation=cv2.INTER_CUBIC); a*=.52
    return (o-o.min())/(o.max()-o.min())
def grade(C,Z,c):
    H,W=Z.shape; g=c.get('grade',{}); lin=lambda s:(np.array(s)/255.)**2.2; A=np.clip(C[...,3:],0,1); rgb=C[...,:3]*2**g.get('ev',0)
    # world elevation of each pixel, so the sky gradient follows the horizon even when tilted
    f=W/2/math.tan(math.radians(c['fov'])/2); x,y=np.meshgrid((np.arange(W)+.5-W/2)/f,(H/2-np.arange(H)-.5)/f); p,r=math.radians(c['pitch']),math.radians(c['roll'])
    yy=y*math.cos(r)-x*math.sin(r); xx=x*math.cos(r)+y*math.sin(r); el=np.degrees(np.arcsin((math.sin(p)+yy*math.cos(p))/np.sqrt(1+x*x+y*y)))
    top,mid,hor=[lin(g.get(k,d)) for k,d in(('sky_top',(120,180,240)),('sky_mid',(170,210,245)),('sky_hor',(215,228,240)))]; tl=g.get('sky_left'); m=g.get('mid_el',6); t=g.get('top_el',22)
    a=np.clip(el/m,0,1)[...,None]; b=np.clip((el-m)/(t-m),0,1)[...,None]; sky=(hor*(1-a)+mid*a)*(1-b)+top*b
    if tl: s=np.clip(1-(xx*f/W+.5)*1.25,0,1)[...,None]**1.3; sky=sky*(1-s*.8)+lin(tl)*s*.8
    if g.get('cloud',0)>0:
        n=noise((H,W),3,np.random.default_rng(g.get('seed',1))); n=cv2.GaussianBlur(n,(0,0),W/200); k=np.clip((n-g.get('cover',.55))/.3,0,1)[...,None]*g['cloud']*np.clip(el/3,0,1)[...,None]; sky=sky*(1-k)+lin(g.get('cloud_col',(235,235,238)))*k
    haze=lin(g.get('haze',(190,208,225))); L=g.get('vis',14000); T=np.exp(-np.minimum(Z,2e5)/L)[...,None]; T=T**np.array(g.get('hz_rgb',(.85,1,1.25)))
    al=np.where(A>1e-3,rgb/np.maximum(A,1e-3),rgb); fg=al*T+haze*(1-T); o=fg
    glow=cv2.GaussianBlur(np.maximum(o-.8,0).astype('f4'),(0,0),W/120); o=o+.25*glow
    lo=o@np.array([.2126,.7152,.0722]); o=np.maximum(lo[...,None]+(o-lo[...,None])*g.get('sat',1.),0)*np.array(g.get('wb',(1,1,1)))
    ct=g.get('contrast',1.); v=np.where(o<.6,o,.6+.4*np.tanh((o-.6)/.4)) ; s=np.clip(v,0,1)**(1/2.2); s=np.clip(.45*(np.maximum(s,1e-4)/.45)**ct,0,1) if ct!=1 else s
    s=s+g.get('lift',0)*(1-s); sk=np.clip(sky,0,1)**(1/2.2); q=1-np.exp(-np.maximum(Z-9000,0)/22000)[...,None]; s=s*(1-q)+np.clip(hor,0,1)**(1/2.2)*q; s=s*A+sk*(1-A); return (np.clip(s,0,1)*255+np.random.default_rng(0).normal(0,.8,s.shape)).clip(0,255).astype('u1')
if __name__=='__main__':
    C=json.load(open(sys.argv[1])); os.makedirs(sys.argv[3],exist_ok=True)
    for p in sorted(glob.glob(sys.argv[2]+'/t*.exr')):
        k=os.path.basename(p)[1:-4]
        if k in C: im=grade(*read(p),C[k]); cv2.imwrite(f'{sys.argv[3]}/t{k}.png',im[...,::-1])
