"""The city model merges whole blocks into one feature. Split them into individual towers so each gets its own height, style and colour."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
d=np.load('data/city.npz'); V,I,M=d['v'],d['i'],d['m']; n=len(V); p=V.reshape(-1,3)
q=np.round(p*20).astype('i8'); q-=q.min(0); key=(q[:,0]*(q[:,1].max()+1)+q[:,1])*(q[:,2].max()+1)+q[:,2]; key=key*1+0; _,iv=np.unique(key,return_inverse=True); iv=iv.reshape(n,3); nv=iv.max()+1
g=coo_matrix((np.ones(2*n,'i1'),(np.r_[iv[:,0],iv[:,1]],np.r_[iv[:,1],iv[:,2]])),shape=(nv,nv)); _,lab=connected_components(g,directed=False); c=lab[iv[:,0]]
# key component by (feature, component)
k=I.astype('i8')*(lab.max()+1)+c; u,ci=np.unique(k,return_inverse=True); feat=(u//(lab.max()+1)).astype(int); m=len(u)
lo=np.full((m,3),1e9); hi=np.full((m,3),-1e9)
for j in range(3): np.minimum.at(lo,ci,V[:,j]); np.maximum.at(hi,ci,V[:,j])
z0=M[feat,2]; h=hi[:,2]-z0; A=(hi[:,0]-lo[:,0])*(hi[:,1]-lo[:,1]); tower=(h>22)&(A>120)&(lo[:,2]-z0<.55*h); newid=np.full(m,-1); NM=[]; ctr=(lo+hi)/2
nt=np.bincount(feat[tower],minlength=len(M)); o=np.argsort(feat,kind='stable'); b=np.searchsorted(feat[o],np.arange(len(M)+1))
for f in range(len(M)):
    cs=o[b[f]:b[f+1]]
    if len(cs)==0: continue
    t=cs[tower[cs]]
    if len(t)<2: newid[cs]=len(NM); NM.append(M[f]); continue
    # overlapping boxes (podium steps, slabs of one tower) are one unit
    par=list(range(len(t)))
    def find(a):
        while par[a]!=a: a=par[a]
        return a
    if len(t)<400:
        for a in range(len(t)):
            for e in range(a+1,len(t)):
                ia=np.minimum(hi[t[a],:2],hi[t[e],:2])-np.maximum(lo[t[a],:2],lo[t[e],:2])
                if (ia>0).all() and ia[0]*ia[1]>.5*min(A[t[a]],A[t[e]]) and max(A[t[a]],A[t[e]])<4*min(A[t[a]],A[t[e]]): par[find(a)]=find(e)
    r=np.array([find(a) for a in range(len(t))]); base=len(NM); ids={}
    for x in np.unique(r):
        s=t[r==x]; l,H=lo[s].min(0),hi[s].max(0); ids[x]=len(NM); NM.append(((l[0]+H[0])/2,(l[1]+H[1])/2,M[f,2],H[2]-M[f,2],H[0]-l[0],H[1]-l[1],0))
    tid=np.array([ids[x] for x in r]); newid[t]=tid; rest=cs[~tower[cs]]
    if len(rest): _,w=cKDTree(ctr[t,:2]).query(ctr[rest,:2]); newid[rest]=tid[w]
NM=np.array(NM,'f4'); np.savez('data/city_units.npz',v=V,i=newid[ci].astype('i4'),m=NM); print('features',len(M),'-> units',len(NM),'units >80 m',(NM[:,3]>80).sum())
