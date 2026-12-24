import bpy,os,sys,time
H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.frame_start=1; sc.frame_end=80
bpy.ops.mesh.primitive_cube_add(size=1,location=(3,0,7)); d=bpy.context.object; d.scale=(12,7,15); bpy.ops.object.transform_apply(location=False,rotation=False)
m=d.modifiers.new('F','FLUID'); m.fluid_type='DOMAIN'; s=m.domain_settings; s.domain_type='GAS'; s.resolution_max=120; s.cache_directory=os.environ.get('RAFT_CACHE',__import__('tempfile').gettempdir()+'/raft-battle')+'/fluid'; s.cache_type='ALL'; s.cache_frame_start=1; s.cache_frame_end=80; s.cache_data_format='OPENVDB'
s.use_adaptive_domain=False; s.vorticity=.35; s.burning_rate=.55; s.flame_smoke=1.3; s.flame_vorticity=.6; s.flame_max_temp=2.6; s.alpha=1; s.beta=3.2
bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=.5,location=(0,0,.4)); f=bpy.context.object; m=f.modifiers.new('F','FLUID'); m.fluid_type='FLOW'; q=m.flow_settings; q.flow_type='BOTH'; q.flow_behavior='INFLOW'; q.fuel_amount=1.4; q.surface_distance=.6
bpy.ops.object.effector_add(type='WIND',location=(-8,0,6),rotation=(0,1.5708,0)); bpy.context.object.field.strength=.75
bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,4)); bpy.context.object.field.strength=2.5; bpy.context.object.field.size=2
bpy.context.view_layer.objects.active=d; d.select_set(True); t=time.time(); print(bpy.ops.fluid.bake_all()); print('BAKE %.1f'%(time.time()-t))
