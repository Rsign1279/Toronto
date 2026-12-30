"""Assemble the Blender scene from the prepared geodata -> data/scene.blend"""
import bpy,numpy as np,os,sys,math
sys.path.insert(0,'pipeline'); from geo import *
rng=np.random.default_rng(3); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
root=os.getcwd(); ter=Terrain('data/terrain.npz')
def mesh(name,v,f=None,attrs={},mat=None):
    """flat triangles (n,3,3) or indexed"""
    if f is None:
        c=np.round(v.reshape(-1,3).astype('f8')*100).astype('i8'); c-=c.min(0); key=(c[:,0]*(c[:,1].max()+1)+c[:,1])*(c[:,2].max()+1)+c[:,2]; _,fi,iv=np.unique(key,return_index=True,return_inverse=True)
        co=v.reshape(-1,3)[fi].reshape(-1); idx=iv.astype('i4').ravel(); n=len(v); print(name,'tris',n,'verts',len(fi)); del c,key
    else: co=np.asarray(v,'f4').reshape(-1); idx=np.asarray(f,'i4').reshape(-1); n=len(idx)//3
    m=bpy.data.meshes.new(name); m.vertices.add(len(co)//3); m.vertices.foreach_set('co',co.astype('f4')); m.loops.add(len(idx)); m.loops.foreach_set('vertex_index',idx)
    m.polygons.add(n); m.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype='i4'))
    for k,a in attrs.items():
        t='FLOAT_COLOR' if a.ndim==2 else 'FLOAT'; at=m.attributes.new(k,t,'FACE'); at.data.foreach_set('color' if a.ndim==2 else 'value',a.astype('f4').ravel())
    m.update(calc_edges=True); o=bpy.data.objects.new(name,m); S.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.o=s.n('ShaderNodeOutputMaterial')
    def n(s,k,**p):
        q=s.t.nodes.new(k); [setattr(q,a,b) for a,b in p.items()]; return q
    def l(s,a,b): s.t.links.new(a,b)
    def attr(s,k): return s.n('ShaderNodeAttribute',attribute_name=k)
# ---------- facade material
import _cycles
OSO=root+'/data/facade.oso'; assert _cycles.osl_compile(root+'/pipeline/facade.osl',OSO),'OSL compile failed'
S.render.engine='CYCLES'; S.cycles.shading_system=True; S.cycles.device='CPU'
F=NT('facade'); sc=F.n('ShaderNodeScript',mode='EXTERNAL')
# the pip build lacks oslquery, so declare the shader sockets by hand
for k,t,v in (('bh','Float',20),('rnd','Float',.5),('sty','Float',0),('zb','Float',0),('tint','Color',(.5,.5,.5,1)),('lit','Float',0)): q=sc.inputs.new('NodeSocket'+t,k,identifier=k); q.default_value=v
for k,t in (('Col','Color'),('Rough','Float'),('Ior','Float'),('Nout','Vector'),('Emit','Float')): sc.outputs.new('NodeSocket'+t,k,identifier=k)
sc.filepath=OSO; sc.name='facade_script'
b=F.n('ShaderNodeBsdfPrincipled')
for a in ('bh','rnd','sty','zb'): F.l(F.attr(a).outputs['Fac'],sc.inputs[a])
F.l(F.attr('tint').outputs['Color'],sc.inputs['tint']); F.l(sc.outputs['Col'],b.inputs['Base Color']); F.l(sc.outputs['Rough'],b.inputs['Roughness']); F.l(sc.outputs['Ior'],b.inputs['IOR']); F.l(sc.outputs['Nout'],b.inputs['Normal'])
b.inputs['Emission Color'].default_value=(1,.72,.4,1); F.l(sc.outputs['Emit'],b.inputs['Emission Strength']); F.l(b.outputs[0],F.o.inputs[0])
# ---------- style assignment
PAL={0:[(.30,.45,.48),(.24,.38,.42),(.34,.49,.46),(.22,.34,.43),(.45,.51,.52),(.26,.42,.40)],1:[(.5,.52,.52),(.36,.42,.43),(.55,.53,.48),(.28,.35,.38),(.62,.62,.6)],2:[(.42,.36,.28),(.46,.42,.36),(.31,.23,.17),(.38,.36,.34),(.52,.48,.42),(.26,.18,.13)],3:[(.21,.085,.06),(.24,.115,.085),(.28,.19,.13),(.17,.09,.075),(.3,.26,.21),(.34,.33,.31)],4:[(.52,.49,.43),(.43,.40,.35),(.57,.56,.53)],5:[(.035,.033,.032),(.06,.05,.045)]}
# published identities of individual towers: lat, lon, radius, style, colour
NAMED=[(43.64257,-79.38706,60,6,(.42,.40,.36)),(43.6477,-79.3814,75,5,(.03,.028,.027)),(43.64877,-79.38165,40,4,(.72,.71,.69)),(43.6494,-79.3792,35,8,(.24,.075,.05)),(43.6463,-79.3800,50,0,(.62,.43,.15)),(43.6480,-79.3793,35,0,(.42,.44,.45)),
 (43.66967,-79.38610,45,9,(.70,.70,.68)),(43.67186,-79.38991,40,0,(.52,.60,.62)),(43.67159,-79.38766,26,4,(.60,.55,.47)),(43.67153,-79.38833,22,4,(.34,.24,.17)),(43.66914,-79.38839,80,4,(.42,.33,.26)),(43.6725,-79.39027,28,4,(.80,.77,.72)),(43.6535,-79.3841,70,4,(.48,.46,.42)),(43.6671,-79.3947,60,8,(.55,.56,.58)),(43.66445,-79.3995,75,6,(.42,.40,.37)),(43.6414,-79.3893,110,8,(.62,.62,.60)),
 (43.64085,-79.3757,48,4,(.62,.56,.46)),(43.64177,-79.37565,30,0,(.40,.56,.52)),(43.64302,-79.37666,35,0,(.20,.34,.32)),(43.66576,-79.38557,35,0,(.24,.36,.38)),(43.66480,-79.38519,40,0,(.26,.40,.42)),(43.66461,-79.38523,40,0,(.30,.44,.44)),(43.65648,-79.36547,150,3,(.27,.115,.085)),(43.65357,-79.38386,60,4,(.60,.58,.53)),(43.6399,-79.3782,75,4,(.62,.55,.44)),(43.64184,-79.37906,28,9,(.72,.73,.74)),(43.64187,-79.37966,28,9,(.72,.73,.74)),(43.64411,-79.37766,55,0,(.07,.17,.33)),(43.6443,-79.3767,45,0,(.07,.17,.33)),
 (43.6420,-79.38159,28,1,(.62,.65,.66)),(43.6416,-79.38204,28,1,(.62,.65,.66)),(43.6594,-79.3830,55,0,(.22,.33,.42)),(43.65931,-79.38298,50,0,(.2,.31,.4)),(43.65547,-79.38918,45,0,(.2,.34,.44)),(43.6625,-79.3915,110,3,(.27,.13,.10)),(43.64533,-79.38462,45,0,(.34,.46,.55)),(43.6448,-79.37175,28,0,(.2,.3,.42)),(43.64455,-79.37102,28,0,(.2,.3,.42))]
def style(M):
    n=len(M); h=M[:,3]; r=rng.random(n); q=rng.random(n); st=np.full(n,3)
    st=np.where(h>13,np.select([r<.16,r<.36,r<.62,r<.82],[0,1,2,4],3),st); st=np.where(h>32,np.select([r<.36,r<.62,r<.88,r<.97],[0,1,2,4],5),st); st=np.where(h>85,np.select([r<.66,r<.90,r<.96,r<.985],[0,1,2,4],5),st)
    foot=M[:,4]*M[:,5]; st=np.where((h<13)&(foot>2500),np.where(q<.5,4,2),st)
    # west/north of the core is brick and concrete apartment country
    apt=(h>25)&(M[:,1]>2900)&(r<.6); st=np.where(apt,2,st)
    T=np.zeros((n,4),'f4'); T[:,3]=1
    for s,p in PAL.items():
        k=st==s; p=np.array(p); T[k,:3]=p[rng.integers(0,len(p),k.sum())]*rng.uniform(.85,1.15,(k.sum(),1))
    for la,lo,R,s,c in NAMED:
        x,y=ll(lo,la); k=(np.hypot(M[:,0]-x,M[:,1]-y)<R)&(h>(14 if s==3 else 30)); st[k]=s; T[k,:3]=c
    return st,T,rng.random(n)
def city(name,f):
    d=np.load(f); V,I,M=d['v'],d['i'],d['m']; st,T,r=style(M); np.savez(f'data/{name}_style.npz',st=st,T=T,r=r)
    return mesh(name,V,attrs=dict(bh=M[I,3],rnd=r[I],sty=st[I].astype('f4'),zb=M[I,2],tint=T[I]),mat=F.m)
city('city','data/city_units.npz'); city('far','data/far.npz')
# ---------- The One (hero, under construction, not in the city dataset)
import json; FR=json.load(open('data/solve0.json'))['free']; x0,y0=FR['one'][:2]; a=math.radians(-16.6); z0=float(ter(x0,y0)[0]); H1=round(FR['one'][2]-z0+6) 
class B:
    def __init__(s): s.v=[];s.t=[];s.c=[];s.s=[]
    def box(s,c,d,col,st,rz=0,axis=None):
        P=np.array([[i,j,k] for i in(-1,1) for j in(-1,1) for k in(-1,1)],float)*np.array(d)/2
        if axis is not None: P=P@np.array(axis)
        P=P+np.array(c); R=np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]]); P=P@R+[x0,y0,z0]
        for q in[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
            for t in[(0,1,2),(0,2,3)]: s.v.append(P[[q[i] for i in t]]); s.c.append((*col,1)); s.s.append(st)
    def beam(s,p,q,w,col,st=8):
        p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; u=np.cross(d,[0,0,1] if abs(d[2])<.95 else [1,0,0]); u/=np.linalg.norm(u); s.box((p+q)/2,(w,w,L),col,st,axis=[u,np.cross(d,u),d])
O=B(); br=(.42,.25,.13); W2=17.5; hx,hy=W2,W2; dk=(.035,.032,.03)
O.box((0,0,(H1-30)/2),(2*W2-1.6,2*W2-1.6,H1-30),(.2,.13,.08),7)
bands=[0,34,82,130,178,226,H1-30]
for z in bands[1:]: O.box((0,0,z),(2*W2+2.6,2*W2+2.6,8),(.05,.04,.035),8)
for sx,sy in[(1,1),(1,-1),(-1,1),(-1,-1)]:
    O.box((sx*(W2-1),sy*(W2-1),(H1-30)/2),(2.8,2.8,H1-30),(.58,.50,.43),8)
for f in range(4):
    ax=lambda t,z:[(t,-W2-.3,z),(W2+.3,t,z),(t,W2+.3,z),(-W2-.3,t,z)][f]
    for t in(-6.5,6.5): O.beam(ax(t,0),ax(t,H1-30),1.7,br)
    for i in range(len(bands)-1):
        z,w=bands[i],bands[i+1]; m=(z+w)/2
        for sg in(-1,1): O.beam(ax(sg*(W2-1),z),ax(sg*6.5,m),1.2,br); O.beam(ax(sg*6.5,m),ax(sg*(W2-1),w),1.2,br)
O.box((0,0,H1-18),(2*W2+2,2*W2+2,24),(.012,.012,.013),8); O.box((0,0,H1-5),(2*W2+4,2*W2+4,1.2),(.25,.25,.25),8)
g=(.45,.46,.47)
for i in np.linspace(-13,13,5):
    for j in(-13,13): O.beam((i,j,H1-5),(i,j,H1+9),.6,g); O.beam((j,i,H1-5),(j,i,H1+9),.6,g)
for j in(-13,13):
    for z in(H1+2,H1+9): O.beam((-13,j,z),(13,j,z),.6,g); O.beam((j,-13,z),(j,13,z),.6,g)
O.box((0,0,H1+1),(12,12,12),(.3,.3,.3),8)
cr=(.62,.33,.04); cx,cy=-W2-4,6
for sx in(-1,1):
    for sy in(-1,1): O.beam((cx+sx,cy+sy,H1-60),(cx+sx,cy+sy,H1+22),.3,cr)
for z in np.arange(H1-60,H1+21,3): O.beam((cx-1,cy-1,z),(cx+1,cy-1,z+3),.18,cr); O.beam((cx+1,cy+1,z),(cx-1,cy+1,z+3),.18,cr)
O.box((cx,cy,H1+23),(4,8,3),cr,8); O.beam((cx,cy,H1+24),(cx-14,cy-30,H1+62),1.0,cr); O.beam((cx,cy,H1+24),(cx+3,cy+9,H1+33),.6,cr); O.beam((cx+3,cy+9,H1+33),(cx-14,cy-30,H1+62),.15,cr)
n=len(O.v); mesh('the_one',np.array(O.v,'f4'),attrs=dict(bh=np.full(n,H1),rnd=np.full(n,.9),sty=np.array(O.s,'f4'),zb=np.full(n,z0),tint=np.array(O.c)),mat=F.m)
# ---------- SkyTower at Pinnacle One Yonge (also absent from the city dataset): 12-sided glass shaft
sx,sy,sz=FR['sky']; g0=float(ter(sx,sy)[0]); hs=sz-g0; T=[];Sx=[];Cx=[]
def prism(r,z1,z2,st,col,n=12):
    an=[2*math.pi*i/n+.26 for i in range(n)]; R=[(sx+r*math.cos(t),sy+r*math.sin(t)) for t in an]
    for i in range(n):
        p,q=R[i],R[(i+1)%n]
        for t in(((*p,z1),(*q,z1),(*q,z2)),((*p,z1),(*q,z2),(*p,z2)),((sx,sy,z2),(*p,z2),(*q,z2))): T.append(t); Sx.append(st); Cx.append((*col,1))
prism(20,g0,g0+hs-70,0,(.4,.45,.48)); prism(18.5,g0+hs-70,g0+hs-14,0,(.4,.45,.48)); prism(17,g0+hs-14,g0+hs,2,(.4,.4,.4)); n=len(T)
mesh('skytower',np.array(T,'f4'),attrs=dict(bh=np.full(n,hs),rnd=np.full(n,.2),sty=np.array(Sx,'f4'),zb=np.full(n,g0),tint=np.array(Cx)),mat=F.m)
# ---------- ground
def ground(name,ext,step,zoff,hole=None):
    x=np.arange(ext[0],ext[2]+step,step).clip(None,ext[2]); y=np.arange(ext[1],ext[3]+step,step).clip(None,ext[3]); X,Y=np.meshgrid(x,y)
    import cv2; w=cv2.imread(f'data/{name}_water.png',0); fx=((X-ext[0])/(ext[2]-ext[0])*(w.shape[1]-1)).astype('f4'); fy=((ext[3]-Y)/(ext[3]-ext[1])*(w.shape[0]-1)).astype('f4')
    wm=cv2.remap(cv2.blur(w,(9,9)),fx,fy,1)/255.; Z=ter(X.ravel(),Y.ravel()).reshape(X.shape); lk=Z<9; Z=np.where((wm>.02)&lk,Z*(1-wm),Z); Z=np.where((wm>.5)&(Z<4),0,Z)
    # buildings are seated on the unlowered terrain, so keep it unlowered under them
    from scipy.spatial import cKDTree; c=np.vstack([np.load('data/city_units.npz')['m'][:,:2],np.load('data/far.npz')['m'][:,:2]]); T0=ter(X.ravel(),Y.ravel()).reshape(X.shape)
    low=np.abs(Z-T0)>.05; P=np.c_[X[low],Y[low]]; near=cKDTree(c).query(P,distance_upper_bound=step*1.5)[0]<step*1.5; Zl=Z[low]; Zl[near]=T0[low][near]; Z[low]=Zl; print(name,'ground kept under shoreline buildings:',near.sum()); Z=Z+zoff
    ny,nx=X.shape; k=np.arange(ny*nx).reshape(ny,nx); q=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[:-1,:-1],k[1:,1:],k[1:,:-1]],-1).reshape(-1,3)
    if hole is not None:
        cx=X.ravel()[q].mean(1); cy=Y.ravel()[q].mean(1); q=q[~((cx>hole[0]+60)&(cx<hole[2]-60)&(cy>hole[1]+60)&(cy<hole[3]-60))]
    m=NT(name+'_mat'); g=m.n('ShaderNodeNewGeometry'); mp=m.n('ShaderNodeMapping',vector_type='POINT'); mp.inputs['Location'].default_value=(-ext[0]/(ext[2]-ext[0]),-ext[1]/(ext[3]-ext[1]),0); mp.inputs['Scale'].default_value=(1/(ext[2]-ext[0]),1/(ext[3]-ext[1]),0); m.l(g.outputs['Position'],mp.inputs[0])
    tx=[]
    for f,cs in((f'{name}.png','sRGB'),(f'{name}_water.png','Non-Color')):
        t=m.n('ShaderNodeTexImage',extension='EXTEND'); t.image=bpy.data.images.load(f'{root}/data/{f}'); t.image.colorspace_settings.name=cs; m.l(mp.outputs[0],t.inputs[0]); tx.append(t)
    d=m.n('ShaderNodeBsdfPrincipled'); d.inputs['Roughness'].default_value=.95; nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.25; nz.inputs['Detail'].default_value=6; m.l(g.outputs['Position'],nz.inputs['Vector']); mr=m.n('ShaderNodeMapRange'); mr.inputs[3].default_value=.6; mr.inputs[4].default_value=1.4; m.l(nz.outputs[0],mr.inputs[0])
    mu=m.n('ShaderNodeVectorMath',operation='SCALE'); m.l(tx[0].outputs[0],mu.inputs[0]); m.l(mr.outputs[0],mu.inputs['Scale']); m.l(mu.outputs[0],d.inputs['Base Color'])
    wa=water(m); mx=m.n('ShaderNodeMixShader'); m.l(tx[1].outputs[0],mx.inputs[0]); m.l(d.outputs[0],mx.inputs[1]); m.l(wa.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.o.inputs[0])
    o=mesh('ground_'+name,np.c_[X.ravel(),Y.ravel(),Z.ravel()],q,mat=m.m)
def water(m):
    b=m.n('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.008,.055,.13,1); w=m.n('ShaderNodeBsdfGlossy'); w.inputs[1].default_value=.22; w.inputs[0].default_value=(.75,.88,1,1); fr=m.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.33
    g=m.n('ShaderNodeNewGeometry'); h=None
    for sc_,st,di in((.035,.5,2.5),(.18,.5,.7),(.7,.35,.2)):
        z=m.n('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc_; z.inputs['Detail'].default_value=4; m.l(g.outputs['Position'],z.inputs['Vector']); bu=m.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=st; bu.inputs['Distance'].default_value=di; m.l(z.outputs[0],bu.inputs['Height'])
        if h: m.l(h.outputs[0],bu.inputs['Normal'])
        h=bu
    for q in(b.inputs['Normal'],w.inputs['Normal'],fr.inputs['Normal']): m.l(h.outputs[0],q)
    c=m.n('ShaderNodeMath',operation='MINIMUM'); c.inputs[1].default_value=.2; m.l(fr.outputs[0],c.inputs[0]); x=m.n('ShaderNodeMixShader'); m.l(c.outputs[0],x.inputs[0]); m.l(b.outputs[0],x.inputs[1]); m.l(w.outputs[0],x.inputs[2]); return x
ne=np.load('data/near_ext.npy'); fe=np.load('data/far_ext.npy'); ground('near',ne,12.5,0); ground('far',fe,25.,-.4,ne)
m=NT('lake'); m.l(water(m).outputs[0],m.o.inputs[0]); L=1.2e5; mesh('lake',np.array([[-L,-L,-2.5],[L,-L,-2.5],[L,L*.0+20000,-2.5],[-L,20000,-2.5]]),np.array([[0,1,2],[0,2,3]]),mat=m.m)
# ---------- trees
def leafmat(name,cols,bare=False):
    m=NT(name); oi=m.n('ShaderNodeObjectInfo'); r=m.n('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for i,c in enumerate(cols): e[i].position=i/(len(cols)-1); e[i].color=(*c,1)
    m.l(oi.outputs['Random'],r.inputs[0]); d=m.n('ShaderNodeBsdfDiffuse'); m.l(r.outputs[0],d.inputs[0])
    if bare: m.l(d.outputs[0],m.o.inputs[0]); return m.m
    t=m.n('ShaderNodeBsdfTranslucent'); m.l(r.outputs[0],t.inputs[0]); x=m.n('ShaderNodeMixShader'); x.inputs[0].default_value=.35; m.l(d.outputs[0],x.inputs[1]); m.l(t.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.o.inputs[0]); return m.m
LM=leafmat('leaf',[(.09,.13,.03),(.18,.23,.04),(.28,.32,.05),(.19,.15,.08),(.38,.37,.07),(.13,.18,.04),(.20,.12,.075),(.24,.29,.045)]); BM=leafmat('twig',[(.11,.095,.08),(.17,.15,.125),(.14,.125,.095)],True); EM=leafmat('ever',[(.018,.035,.014),(.03,.05,.02)])
tc=bpy.data.collections.new('trees'); 
def tree(i,mat,nl,size,shape):
    R=np.random.default_rng(i); nl=int(nl*3); size*=.6; d=R.normal(size=(nl,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); rad=R.uniform(.55,1,nl)[:,None]**.5
    lob=R.normal(size=(7,3)); lob/=np.linalg.norm(lob,axis=1,keepdims=True); bump=.78+.3*np.max(d@lob.T,1)[:,None]**3
    if shape=='cone': z=R.random(nl)**1.6; an=R.random(nl)*6.283; rr=(1-z)*.2*R.uniform(.6,1,nl); c=np.c_[rr*np.cos(an),rr*np.sin(an),.08+.92*z]
    else:
        nb=9; bc_=R.normal(size=(nb,3)); bc_/=np.linalg.norm(bc_,axis=1,keepdims=True); bc_=bc_*R.uniform(.35,1,(nb,1))*[.27,.27,.21]+[0,0,.62]; br_=R.uniform(.13,.24,nb); w_=R.integers(0,nb,nl); c=bc_[w_]+d*(rad*br_[w_][:,None])*[1,1,.85]
    u=R.normal(size=(nl,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); w=np.cross(u,R.normal(size=(nl,3))); w/=np.linalg.norm(w,axis=1,keepdims=True); s=size*R.uniform(.6,1.4,(nl,1)); th=.12 if mat is BM else 1
    T=np.stack([c-u*s,c+u*s,c+w*s*1.5*th],1); tr=[]
    for k in range(5):
        a0,a1=k*1.2566,(k+1)*1.2566; p=[(.018*math.cos(a0),.018*math.sin(a0),0),(.018*math.cos(a1),.018*math.sin(a1),0),(0,0,.6)]; tr.append(p)
    o=mesh(f'tree{i}',np.concatenate([T,np.array(tr)]).astype('f4'),mat=mat); S.collection.objects.unlink(o); tc.objects.link(o); return o
for i,(m_,nl,s_,sh) in enumerate([(LM,900,.045,'r'),(LM,750,.05,'r'),(LM,1000,.042,'r'),(LM,600,.045,'r'),(BM,800,.11,'r'),(BM,650,.12,'r'),(EM,700,.04,'cone')]): tree(i,m_,nl,s_,sh)
P=np.load('data/trees.npz')['p']; fm=np.load('data/far.npz')['m']; k=(fm[:,3]<11)&(np.hypot(fm[:,0],fm[:,1])<11000); q=fm[k]; q=np.repeat(q,2,0); q=q[rng.random(len(q))<.9]; an=rng.random(len(q))*6.283; rr=rng.uniform(9,17,len(q)); FP=np.c_[q[:,0]+rr*np.cos(an),q[:,1]+rr*np.sin(an),q[:,2],rng.uniform(8,16,len(q))]
P[(P[:,1]<-1250),3]*=.78  # island planting is lower than the mainland street canopy
P=np.concatenate([P,FP]).astype('f4'); print('tree instances',len(P))
pm=bpy.data.meshes.new('tree_pts'); pm.vertices.add(len(P)); pm.vertices.foreach_set('co',P[:,:3].ravel()); w=np.array([.17,.15,.17,.13,.19,.14,.05]); 
for k_,t_,v_ in(('ht','FLOAT',P[:,3]),('rot','FLOAT',rng.random(len(P))*6.283),('kind','INT',rng.choice(7,len(P),p=w))): pm.attributes.new(k_,t_,'POINT').data.foreach_set('value',v_.astype('i4' if t_=='INT' else 'f4'))
po=bpy.data.objects.new('trees_pts',pm); S.collection.objects.link(po); ng=bpy.data.node_groups.new('scatter','GeometryNodeTree'); ng.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
N=lambda k,**p:(lambda q:[setattr(q,a,b) for a,b in p.items()] and q or q)(ng.nodes.new(k)); gi,go=N('NodeGroupInput'),N('NodeGroupOutput'); ip=N('GeometryNodeInstanceOnPoints'); ci=N('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=tc; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; ip.inputs['Pick Instance'].default_value=True
def na(k,t): q=N('GeometryNodeInputNamedAttribute',data_type=t); q.inputs['Name'].default_value=k; return q.outputs[0]
L_=ng.links.new; L_(gi.outputs[0],ip.inputs['Points']); L_(ci.outputs[0],ip.inputs['Instance']); L_(na('kind','INT'),ip.inputs['Instance Index']); cb=N('ShaderNodeCombineXYZ'); L_(na('rot','FLOAT'),cb.inputs[2]); L_(cb.outputs[0],ip.inputs['Rotation']); L_(na('ht','FLOAT'),ip.inputs['Scale']); L_(ip.outputs[0],go.inputs[0]); po.modifiers.new('s','NODES').node_group=ng
# ---------- light, camera, render
W_=bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; nt=W_.node_tree; sky=nt.nodes.new('ShaderNodeTexSky'); print('sky types',[e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items]); nt.links.new(sky.outputs[0],nt.nodes['Background'].inputs[0]); sky.name='sky'
c=bpy.data.cameras.new('cam'); co_=bpy.data.objects.new('cam',c); S.collection.objects.link(co_); S.camera=co_; c.clip_end=2e5; c.clip_start=1
bpy.ops.wm.save_as_mainfile(filepath=root+'/'+os.environ.get('SCENE','data/scene.blend'),compress=False); print('saved',os.path.getsize(os.environ.get('SCENE','data/scene.blend'))/1e9)
