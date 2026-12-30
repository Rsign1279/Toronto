"""Criterion 5 against the ground meshes actually in the scene file: python tools/check_seating.py [scene.blend]"""
import sys,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1] if len(sys.argv)>1 else 'data/scene.blend')
def bvh(n):
    me=bpy.data.objects[n].data; v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',t); return BVHTree.FromPolygons(v.reshape(-1,3).tolist(),t.reshape(-1,3).tolist())
B={k:bvh('ground_'+k) for k in('near','far')}
for nm,f in dict(near='data/city_units.npz',far='data/far.npz').items():
    d=np.load(f); v,i,m=d['v'],d['i'],d['m']; lo=np.full(len(m),1e9); np.minimum.at(lo,i,v[...,2].min(1)); e=np.full(len(m),np.nan)
    for k,(x,y) in enumerate(m[:,:2]):
        for b in (B[nm],B['near'],B['far']):
            h=b.ray_cast(Vector((x,y,2000)),Vector((0,0,-1)))[0]
            if h: e[k]=lo[k]-h.z; break
    print(nm,'buildings',len(m),'no ground',np.isnan(e).sum(),'min %.2f max %.2f'%(np.nanmin(e),np.nanmax(e)),'floating>3',(e>3).sum(),'sunk>3',(e<-3).sum(),'non-finite verts',(~np.isfinite(v)).sum())
