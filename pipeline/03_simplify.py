"""Vertex-cluster over-detailed models (some have 800k triangles of railings) so the city fits a CPU renderer."""
import numpy as np
d=np.load('data/buildings.npz'); V,I,M=d['v'],d['i'],d['m']
o=np.argsort(I,kind='stable'); V=V[o]; I=I[o]; n=np.bincount(I,minlength=len(M)); s=np.r_[0,np.cumsum(n)]
OV=[];OI=[];LIM=2600
def clean(v):
    a=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/2; v=v[a>1e-3]
    if not len(v): return v
    q=np.round(np.sort(v.view([('',v.dtype)]*3).reshape(len(v),3),axis=1).view(v.dtype).reshape(len(v),9),2)
    return v[np.unique(q,axis=0,return_index=True)[1]]
for b in range(len(M)):
    v=np.ascontiguousarray(V[s[b]:s[b+1]]); w=v
    if len(v)>LIM:
        c=v[0,0].copy()
        for g in (.15,.3,.5,.8,1.2,1.8):
            w=clean(np.ascontiguousarray((np.round((v-c)/g)*g+c).astype('f4')))
            if len(w)<=LIM*(4 if M[b,3]>150 else 1.6): break
        # clustering collapses spires and masts: put the lost top back
        zt=w[...,2].max() if len(w) else -1e9; top=v[v[...,2].max(1)>zt+.5]
        if len(top): w=np.concatenate([w,clean(top)[:6000]])
    if len(w): OV.append(w); OI.append(np.full(len(w),b,'i4'))
V=np.concatenate(OV); I=np.concatenate(OI); np.savez('data/city.npz',v=V,i=I,m=M); print('tris',len(V))
