"""Ground colour/water rasters (1 m near, 6 m far) and tree placement, all from city vector data."""
import numpy as np,cv2,pyogrio,shapely
from pyproj import Transformer
from geo import *
R='data/raw/src/'; rng=np.random.default_rng(7)
def rd(f,cols,bb):
    m,_,g,a=pyogrio.raw.read(R+f,columns=cols,bbox=bb); return shapely.from_wkb(g),dict(zip(m['fields'],a))
def polys(g):
    for p in shapely.get_parts(np.atleast_1d(g)):
        if p.geom_type=='Polygon' and not p.is_empty: yield p
def lines(g):
    for p in shapely.get_parts(np.atleast_1d(g)):
        if p.geom_type=='LineString' and not p.is_empty: yield p
class Ras:
    def __init__(s,x0,y0,x1,y1,step): s.x0,s.y1,s.st=x0,y1,step; s.W=int((x1-x0)/step); s.H=int((y1-y0)/step)
    def px(s,c,conv=ll):
        x,y=conv(c[:,0],c[:,1]); return np.round(np.c_[(x-s.x0)/s.st,(s.y1-y)/s.st]*16).astype('i4')
    def poly(s,im,g,col,conv=ll):
        for p in polys(g): cv2.fillPoly(im,[s.px(np.array(r.coords),conv) for r in (p.exterior,*p.interiors)],col,cv2.LINE_AA,4)
    def line(s,im,g,col,w):
        for l in lines(g): cv2.polylines(im,[s.px(np.array(l.coords))],False,col,max(1,int(round(w/s.st))),cv2.LINE_AA,4)
W={'Local':8.5,'Collector':11,'Minor Arterial':14,'Major Arterial':17,'Laneway':4.5,'Expressway':14,'Expressway Ramp':7.5,'Major Arterial Ramp':7.5,'Collector Ramp':7,'Other Ramp':7,'Access Road':6,'Busway':8,'Other':6}
def build(r,bb,name,near):
    im=np.full((r.H,r.W,3),(112,120,122),'u1')  # BGR-agnostic: stored RGB below
    im[:]=(108,106,94); wat=np.zeros((r.H,r.W),'u1'); road=np.zeros((r.H,r.W),'u1')
    g,a=rd('green-spaces.gpkg',['AREA_CLASS'],bb); ok=~np.isin(a['AREA_CLASS'],['OTHER_ROAD','OTHER_CITY','Civic Centre Square','OTHER_PROVINCIAL_FEDERAL']); r.poly(im,g[ok],(98,108,62))
    g,_=rd('tr/TOPO_TREED_AREA_WGS84.shp',['subtype'],bb); r.poly(im,g,(74,84,46)); treed=g
    g,_=rd('topographic-mapping-railway.gpkg',['SUBTYPE_DESC'],bb); s=_['SUBTYPE_DESC']; r.line(im,g[s=='Rail Track'],(104,94,84),5)
    if near:
        r.line(im,g[s=='Rail Track'],(70,64,60),1)
        for la,lo,wx,wy,ang,c in [(43.66393,-79.39640,150,96,-16,(34,112,52)),(43.66705,-79.39735,72,118,-16,(44,120,62))]:
            x,y=ll(lo,la); t=np.radians(ang); q=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[wx/2,wy/2]; q=q@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]).T+[x,y]
            cv2.fillPoly(im,[np.round(np.c_[q[:,0]-r.x0,r.y1-q[:,1]]).astype('i4')],c)
        x,y=ll(-79.39512,43.66178); cv2.ellipse(im,(int(x-r.x0),int(r.y1-y)),(72,66),16,0,360,(88,122,48),-1)
    c,a=rd('toronto-centreline-tcl.gpkg',['FEATURE_CODE_DESC'],bb); t=a['FEATURE_CODE_DESC']
    if near:
        for k,w in W.items():
            if k in('Local','Collector','Minor Arterial','Major Arterial'): r.line(im,c[t==k],(158,154,146),w+5)
    r.line(im,c[t=='Trail'],(150,140,122),2.5)
    for k,w in W.items(): r.line(im,c[t==k],(82,82,84) if 'Exp' not in k else (112,110,106),w); r.line(road,c[t==k],255,w+2)
    if near:
        for k in('Major Arterial','Minor Arterial'): r.line(im,c[t==k],(150,136,84),1)
        r.line(im,g[s=='Streetcar Track'],(100,98,96),3)
    w,_=rd('topographic-mapping-waterbodies-and-rivers.gpkg',['SUBTYPE_DESC'],bb); box=shapely.box(bb[0]-.02,bb[1]-.02,bb[2]+.02,bb[3]+.02); w=shapely.intersection(shapely.make_valid(w),box); r.poly(wat,w,255)
    n=cv2.resize(rng.normal(0,1,(r.H//24+1,r.W//24+1)).astype('f4'),(r.W,r.H),interpolation=cv2.INTER_CUBIC)
    for ch in range(3): im[...,ch]=np.clip(im[...,ch]*(1+.07*n),0,255)
    cv2.imwrite(f'data/{name}.png',im[...,::-1]); cv2.imwrite(f'data/{name}_water.png',wat); np.save(f'data/{name}_ext.npy',[r.x0,r.y1-r.H*r.st,r.x0+r.W*r.st,r.y1]); print(name,im.shape,'water',round((wat>0).mean(),3)); return im,wat,road,treed
bb=(BBOX[0]-.002,BBOX[1]-.022,BBOX[2]+.002,BBOX[3]+.002); x0,y0=ll(BBOX[0],BBOX[1]-.02); x1,y1=ll(BBOX[2],BBOX[3])
N=Ras(float(x0),float(y0),float(x1),float(y1),1.); im,wat,road,treed=build(N,bb,'near',True)
fbb=(-79.75,43.40,-79.05,43.86); f0=ll(-79.64,43.50); f1=ll(-79.16,43.79); build(Ras(float(f0[0]),float(f0[1]),float(f1[0]),float(f1[1]),6.),fbb,'far',False)
# building mask + local height, to plant yard trees only beside low-rise houses
T=Transformer.from_crs(4326,3857,always_xy=True); m,_,g,a=pyogrio.raw.read(R+'fp/3DMassingShapefile_2025_WGS84.shp',bbox=(*T.transform(bb[0],bb[1]),*T.transform(bb[2],bb[3])),columns=['AVG_HEIGHT'])
bm=np.zeros((N.H,N.W),'u1'); lowm=np.zeros((N.H,N.W),'u1'); G=shapely.force_2d(shapely.from_wkb(g)); N.poly(bm,G,255,merc); N.poly(lowm,G[a[0]<9],255,merc)
low=cv2.blur(lowm.astype('f4'),(90,90))/255; bad=(cv2.erode(bm,np.ones((3,3),'u1'))>0)|(cv2.erode(road,np.ones((5,5),'u1'))>0)|(wat>0)
P=[]
g,a=rd('street-tree-data.gpkg',['DBH_TRUNK'],bb); c=shapely.get_coordinates(shapely.centroid(g)); x,y=ll(c[:,0],c[:,1]); d=np.nan_to_num(a['DBH_TRUNK'].astype(float),nan=15); P.append(np.c_[x,y,np.clip(3.5+d*.17,3.5,17)]); ns=len(x)
tm=np.zeros((N.H,N.W),'u1'); N.poly(tm,treed,255)
def scatter(prob,lo,hi):
    j,i=np.where(rng.random(prob.shape,dtype='f4')<prob); return np.c_[N.x0+i+rng.random(len(i)),N.y1-j-rng.random(len(i)),rng.uniform(lo,hi,len(i))]
# campus lawns and Queen's Park have mature trees the street inventory omits
pk=np.zeros((N.H,N.W),'u1'); gg,ga=rd('green-spaces.gpkg',['AREA_CLASS'],bb); N.poly(pk,gg[ga['AREA_CLASS']=='Park'],255); cx,cy=[float(q) for q in ll(-79.3940,43.6628)]; YY,XX=np.ogrid[:N.H,:N.W]; camp=((XX+N.x0-cx)**2+(N.y1-YY-cy)**2)<430**2; G_=im.astype(int); turf=(G_[...,1]-G_[...,0]>22)&(G_[...,1]-G_[...,2]>50); bad|=turf
P.append(scatter(np.where((tm>0)&~bad,1/38,0),10,19)); P.append(scatter(np.where((pk>0)&(tm==0)&~bad,1/170,0),8,17)); P.append(scatter(np.where(camp&(tm==0)&(pk==0)&~bad,1/130,0),8,17)); P.append(scatter(np.where((tm==0)&~bad,np.clip(low-.05,0,.22)/(7-3.6*np.clip((N.y1-YY-2300)/1200,0,1)),0),8,18))
P=np.concatenate(P); ix=((P[:,0]-N.x0)).astype(int); iy=((N.y1-P[:,1])).astype(int); k=(ix>=0)&(iy>=0)&(ix<N.W)&(iy<N.H); P=P[k]; k=wat[iy[k],ix[k]]==0; P=P[k]
np.savez('data/trees.npz',p=np.c_[P[:,0],P[:,1],Terrain('data/terrain.npz')(P[:,0],P[:,1]),P[:,2]].astype('f4')); print('trees',len(P),'street',ns)
v=cv2.resize(im[...,::-1],None,fx=.16,fy=.16,interpolation=cv2.INTER_AREA); v[cv2.resize(wat,v.shape[1::-1])>99]=(140,90,30); cv2.imwrite('/tmp/claude-0/s/157001992711/scratchpad/map.png',v)
