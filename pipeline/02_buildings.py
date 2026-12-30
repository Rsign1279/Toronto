"""Triangulate the City's multipatch massing, seat it on terrain, one npz of flat triangles + building ids."""
import json,glob,sys,numpy as np,mapbox_earcut as ec
from multiprocessing import Pool
sys.path.insert(0,'pipeline')
from geo import *
K=np.array([80500.,111100.,1.])  # near-metric scaling while triangulating lon/lat
def rings(g):
    if g is None: return
    if g['type']=='MultiPolygon': yield from (g.get('coordinates') or [])
    elif g['type']=='Polygon': yield g['coordinates']
    elif g['type']=='GeometryCollection':
        for q in (g.get('geometries') or []): yield from rings(q)
def tri(poly):
    r=[np.asarray(q,float)[:-1,:3]*K for q in poly if len(q)>3]
    if not r: return None
    if len(r)==1 and len(r[0])==3: return r[0][None]
    P=np.concatenate(r); o=r[0]; n=np.cross(o,np.roll(o,-1,0)).sum(0) if False else np.cross(o-o[0],np.roll(o,-1,0)-o[0]).sum(0)
    if np.linalg.norm(n)<1e-6: return None
    ax=[i for i in range(3) if i!=np.argmax(abs(n))]
    try: ix=ec.triangulate_float64(P[:,ax].copy(),np.cumsum([len(q) for q in r]).astype('u4'))
    except Exception: return None
    return P[ix].reshape(-1,3,3) if len(ix) else None
def work(f):
    V=[];I=[];M=[];T=Terrain('data/terrain.npz')
    for l in open(f):
        d=json.loads(l.strip('\x1e\n ')); t=[q for q in map(tri,rings(d['geometry'])) if q is not None]
        if not t: continue
        v=np.concatenate(t); v=v/K; v[...,0],v[...,1]=ll(v[...,0],v[...,1])
        lo=v.reshape(-1,3).min(0); hi=v.reshape(-1,3).max(0); c=(lo+hi)/2
        z=float(T(c[0],c[1])[0]); lz=lo[2]
        if lz>1.5: v[...,2]-=lz; hi[2]-=lz; lo[2]=0  # floating models sit down
        v[...,2]=np.maximum(v[...,2],-1.5)+z; lo[2]=max(lo[2],-1.5)  # below-grade parts (stadium bowl) are cut at the ground
        # drop horizontal faces at the base: never visible
        base=(v[...,2]<z+lo[2]+.05).all(1); v=v[~base]
        if not len(v): continue
        I.append(np.full(len(v),len(M),'i4')); V.append(v.astype('f4')); M.append((c[0],c[1],z,hi[2],hi[0]-lo[0],hi[1]-lo[1],lo[2]))
    if not M: return None
    return np.concatenate(V),np.concatenate(I),np.array(M,'f4')
if __name__=='__main__':
    fs=sorted(glob.glob('data/raw/src/gj/*.json'),key=lambda f:-__import__('os').path.getsize(f))
    with Pool(4) as p: R=[r for r in p.imap(work,fs,chunksize=1) if r]
    off=np.cumsum([0]+[len(r[2]) for r in R])
    V=np.concatenate([r[0] for r in R]); I=np.concatenate([r[1]+o for r,o in zip(R,off)]); M=np.concatenate([r[2] for r in R])
    np.savez('data/buildings.npz',v=V,i=I,m=M); print(len(M),'buildings',len(V),'tris'); o=np.argsort(-M[:,3])[:40]
    for r in M[o]: print([round(float(q),1) for q in r], [round(float(q),5) for q in inv(r[0],r[1])])
