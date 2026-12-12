import bpy, time
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 16
print("denoisers:", [d.identifier for d in sc.cycles.bl_rna.properties["denoiser"].enum_items])
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    print("OIDN set ok")
except Exception as e:
    print("OIDN erro", e)
bpy.ops.mesh.primitive_uv_sphere_add()
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); cam.location=(0,-6,0); cam.rotation_euler=(1.5708,0,0); sc.camera=cam
l = bpy.data.objects.new("l", bpy.data.lights.new("l", 'SUN')); sc.collection.objects.link(l)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
sc.render.filepath = "/tmp/claude-0/-home-user-catecumenato/5c8f118b-9178-5d37-bb7c-542fcd743cb7/scratchpad/teste.png"
t=time.time(); bpy.ops.render.render(write_still=True); print("render s", round(time.time()-t,1))
