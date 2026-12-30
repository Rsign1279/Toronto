"""Joint camera solve from landmark picks (x,y in 320x180 px). Unknown towers (The One, SkyTower) are triangulated along the way."""
import numpy as np,json,sys
from scipy.optimize import least_squares
from geo import *
ter=Terrain('data/terrain.npz'); d=np.load('data/city.npz'); V,I,M=d['v'],d['i'],d['m']
def top(lat,lon,hmin=100,R=70):
    x,y=ll(lon,lat); k=np.hypot(VV[:,0]-x,VV[:,1]-y)<R; v=VV[k]; v=v[v[:,2]>hmin]; assert len(v),(lat,lon)
    z=v[:,2].max(); t=v[v[:,2]>z-4]; c=(t.min(0)+t.max(0))/2; return np.array([c[0],c[1],z],float)
VV=V.reshape(-1,3); VV=VV[VV[:,2]>100]
cn=top(43.64257,-79.38706,400); zc=float(ter(cn[0],cn[1])[0])
P={'cn':cn,'pod':np.array([cn[0],cn[1],zc+345]),'obe':top(43.66992,-79.38588,240),'aura':top(43.65931,-79.38298,260),'fcp':top(43.64877,-79.38169,280),'scotia':top(43.64942,-79.37924,260),'sw1':top(43.6448,-79.37175,200,22),'sw2':top(43.64455,-79.37102,190,22),
 'fs':top(43.67186,-79.38991,200),'man':top(43.66914,-79.38839,170,60),'w16':top(43.6725,-79.39025,170,30),'tw1':top(43.67568,-79.39284,100,18),'tw2':top(43.67582,-79.39359,100,18),'cc1':top(43.64102,-79.3927,225,30),'cc2':top(43.64136,-79.39219,195,30),'ice':top(43.642,-79.38159,230,35),'u488':top(43.65547,-79.38918,200),'cibc':top(43.64411,-79.37766,230),'y1':top(43.67159,-79.38766,175,28)}
g=lambda la,lo,h=0:(lambda q:np.array([float(q[0]),float(q[1]),float(ter(*q)[0])+h]))(ll(lo,la))
hm=np.load('data/hmap.npz'); HM,hx,hy=hm['h'],float(hm['x0']),float(hm['y0'])
def at(c,px,py,r=8,ground=False):
    x0,y0=[float(q) for q in ll(*c)]; x,y=x0-500+px,y0+500-py; j,i=int((y-hy)/2),int((x-hx)/2); w=HM[j-r//2:j+r//2+1,i-r//2:i+r//2+1]; return np.array([x,y,float(ter(x,y)[0]) if ground else float(w.max())])
A_=(-79.3945,43.6625); B_=(-79.3775,43.6415)
P.update(ice2=at(B_,135,487),west2=at(B_,688,575),west1=at(B_,605,553),slab=at(B_,450,665),wbase=at(B_,700,590,ground=True),tdt=top(43.64533,-79.38462,200,60),leg=at(A_,685,500),mcl=at(A_,180,722),med=at(A_,678,692),kerr=g(43.65865,-79.37905),mlg=at((-79.3804,43.6622),500,500,30),dund=at((-79.3805,43.6563),500,500,40),hall=top(43.6535,-79.3841,80,90))
P.update(hp1=at(B_,380,460,20),hp2=at(B_,325,460,20))
P.update(oval=at(A_,450,580,ground=True),conv=at(A_,428,690),bc=at(A_,345,345,ground=True))
FREE={'one':g(43.66990,-79.38683,275),'el11':g(43.67153,-79.38833,223),'sky':g(43.6435,-79.37474,345)}
for k,v in {**P,**FREE}.items(): print(k,np.round(v,1))
F={'0905':[('cn',160.5,1),('pod',160,43),('cc1',87.5,70),('cc2',97.5,75),('ice',197,62),('ice2',180,64.5),('hp1',221,58),('hp2',213,61),('west2',244,86),('cibc',290,59),('sky',314,24)],
'0920':[('west2',166,60),('west1',142,67),('wbase',166,143),('hp1',95,-8),('hp2',71,-14),('cibc',269,-22)],
'0318':[('cn',157.5,53),('pod',157.5,71),('scotia',174.5,71),('sky',77.5,65),('sw1',53.5,79),('sw2',43,80)],
'0218':[('cn',165,54),('pod',165,69.5),('scotia',167.5,81),('sky',92,73),('sw1',72,88.5),('sw2',64.5,89.5)],
'0120':[('cn',166,35),('pod',166,48.5),('fcp',121,56),('tdt',149,60),('mlg',46,149),('sky',71,49),('sw1',41,62),('sw2',36,62.5),('aura',121,67),('scotia',97.5,57)],
'0731':[('one',168.5,37),('obe',149,48),('fs',237,57),('y1',174,67),('el11',191,51.5),('w16',251,79),('man',205,77),('cn',225,61),('pod',225,70)],
'0940':[('one',113,32.5),('obe',98,42),('fs',134.5,49),('y1',94,57),('el11',107,46),('man',147,64),('w16',129,66),('tw1',121,119),('tw2',154,124),('cn',237,45),('pod',237,56.5)],
'0530':[('one',120,32.5),('obe',110,39),('fs',142.5,45),('el11',125.5,42),('tw1',165,70.5),('tw2',178,70.5),('cn',188,41),('pod',188,50.5)],
'0154':[('cn',158,38),('pod',158,69),('obe',236,25),('scotia',32,76),('fcp',68,75),('aura',77,66),('onec',285,16)],
'0130':[('aura',218,31),('u488',142,30),('hall',38,76)],
'0540':[('sky',151,53),('aura',186,32),('scotia',197,61)],
'0510':[('oval',150,98),('conv',143,79),('bc',266,119),('leg',42,108),('med',36,86),('mcl',207,54)],
'0801':[('cn',249,92),('pod',246.3,103),('sky',158,84),('aura',172,88),('fcp',196,96)]}
HOR={'0920':None,'0905':None,'0318':None,'0218':60,'0120':56,'0731':80,'0940':71,'0530':63,'0154':98,'0510':21,'0801':None,'0540':99,'0130':3}
# x,y,z,yaw,pitch,roll,fov start values
G={'0905':[2263,-1897,52,-60,1.3,0,27.5],'0318':[2200,2600,220,220,-5,0,60],'0218':[2200,3800,450,215,-12,0,60],'0120':[-225,2650,290,184,-7,0,60],'0731':[-900,4700,200,170,-3,0,50],'0940':[-1900,5000,200,160,-3,0,55],'0530':[-1200,7500,200,170,-5,0,55],'0154':[-250,3400,240,187,0,0,55],'0130':[1617,2184,456,246,-10,0,25],'0540':[-440,2640,195,167,0,0,24],'0920':[2300,-2000,60,-52,0,0,10],'0510':[-450,2350,220,235,-15,0,65],'0801':[-300,3700,330,190,-8,12,60]}
def axes(yaw,pit,rol):
    h,p,r=np.radians([yaw,pit,rol]); f=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)]); R=np.array([np.cos(h),-np.sin(h),0]); U=np.cross(R,f); return R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r),f
def proj(c,X):
    R,U,f=axes(*c[3:6]); q=np.atleast_2d(X)-c[:3]; z=q@f; F_=160/np.tan(np.radians(c[6])/2); zz=np.where(z>1,z,1); return np.c_[160+F_*(q@R)/zz,90-F_*(q@U)/zz],z
if __name__=='__main__':
    names=[n for n in F]; fn=list(FREE); S=np.array([400,400,60,8,5,2,6.])
    def unpack(v): c={n:np.array(G[n])+v[i*7:i*7+7]*S for i,n in enumerate(names)}; o=len(names)*7; return c,{k:FREE[k]+v[o+3*i:o+3*i+3]*[30,30,30] for i,k in enumerate(fn)}
    def res(v):
        c,fr=unpack(v); Q={**P,**fr}; Q['onec']=Q['one']-np.array([0,0,24.]); r=[]
        for n in names:
            X=np.array([Q[k] for k,_,_ in F[n]]); uv,z=proj(c[n],X); t=np.array([[a,b] for _,a,b in F[n]]); e=(uv-t)/1.5; e[[k=='cn' for k,_,_ in F[n]],1]*=.25; e[z<50]=60; r+=list(np.clip(e,-200,200).ravel())
            r.append(c[n][5]/(.4 if n!='0801' else 30)); r.append((c[n][6]-G[n][6])/10)
            if HOR[n] is not None: y=90+160/np.tan(np.radians(c[n][6])/2)*np.tan(np.radians(c[n][4])); r.append((y-HOR[n])/3)
        for n in names: r.append(max(0,c[n][1]-2700)*.1 if n=='0540' else 0); r.append(min(0,c[n][2]-(30 if n=='0905' else 80))*.6)
        r+=list(v*.12); return np.array(r)
    s=least_squares(res,np.zeros(len(names)*7+3*len(fn)),loss='soft_l1',f_scale=3,max_nfev=4000); c,fr=unpack(s.x); Q={**P,**fr}; Q['onec']=Q['one']-np.array([0,0,24.])
    for n in names:
        uv,z=proj(c[n],np.array([Q[k] for k,_,_ in F[n]])); t=np.array([[a,b] for _,a,b in F[n]]); e=np.hypot(*(uv-t).T); print(n,np.round(c[n],1),'med',round(float(np.median(e)),1),{k:tuple(np.round(u-w,1).tolist()) for (k,_,_),u,w in zip(F[n],uv,t)})
    for k in fr: print(k,np.round(fr[k],1),np.round(inv(*fr[k][:2]),5),'h',round(fr[k][2]-float(ter(*fr[k][:2])[0]),1))
    json.dump({'cams':{n:list(map(float,c[n])) for n in names},'free':{k:list(map(float,v)) for k,v in fr.items()}},open('data/solve0.json','w'),indent=1)
