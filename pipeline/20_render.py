"""usage: 20_render.py cams.json outdir W SPP [frame,frame..] [--clay]  -> multilayer EXR (colour, alpha, depth)"""
import bpy,sys,json,os,math,time
from mathutils import Matrix,Vector
a=sys.argv[1:]; clay='--clay' in a; a=[x for x in a if x!='--clay']; C=json.load(open(a[0])); out=os.path.abspath(a[1]); w,spp=int(a[2]),int(a[3]); os.makedirs(out,exist_ok=True)
root=os.getcwd(); bpy.ops.wm.open_mainfile(filepath=root+'/'+os.environ.get('SCENE','data/scene.blend')); S=bpy.context.scene; r=S.render
import _cycles; assert _cycles.osl_compile(root+'/pipeline/facade.osl',root+'/data/facade.oso')
r.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.shading_system=True; cy.samples=spp; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=spp>8
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=2; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6; r.use_persistent_data=True; r.film_transparent=True; r.threads_mode='AUTO'; cy.debug_use_compact_bvh=True; cy.use_auto_tile=False
r.resolution_x=w; r.resolution_y=w*9//16; r.resolution_percentage=100; r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
vl=S.view_layers[0]; vl.use_pass_z=True
if clay: m=bpy.data.materials.new('clay'); m.use_nodes=True; vl.material_override=m
sky=S.world.node_tree.nodes['sky']; sky.sky_type='MULTIPLE_SCATTERING'; bg=S.world.node_tree.nodes['Background']; cam=S.camera
for k,c in C.items():
    if len(a)>4 and k not in a[4].split(','): continue
    h,p,ro=[math.radians(c[q]) for q in('yaw','pitch','roll')]
    f=Vector((math.sin(h)*math.cos(p),math.cos(h)*math.cos(p),math.sin(p))); rt=Vector((math.cos(h),-math.sin(h),0)); u=rt.cross(f); R=rt*math.cos(ro)+u*math.sin(ro); U=u*math.cos(ro)-rt*math.sin(ro)
    M=Matrix((R,U,-f)).transposed().to_4x4(); M.translation=Vector(c['pos']); cam.matrix_world=M; cam.data.sensor_fit='HORIZONTAL'; cam.data.angle=math.radians(c['fov'])
    L=c.get('sun',{}); sky.sun_elevation=math.radians(L.get('el',35)); sky.sun_rotation=math.radians(L.get('az',200)); sky.sun_disc=L.get('disc',True); sky.sun_intensity=L.get('int',1.); sky.sun_size=math.radians(L.get('size',.6)); sky.air_density=1; sky.aerosol_density=L.get('dust',1.); bg.inputs[1].default_value=L.get('str',.1)
    for n in bpy.data.materials['facade'].node_tree.nodes:
        if n.type=='SCRIPT': n.inputs['lit'].default_value=L.get('lit',0)
    for mt in bpy.data.materials:
        for n in (mt.node_tree.nodes if mt.node_tree else []):
            if n.type=='MATH' and n.operation=='MINIMUM': n.inputs[1].default_value=L.get('lake',.2)
    r.filepath=f'{out}/t{k}.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDERED',k,round(time.time()-t,1),flush=True)

import resource; print('peak GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
