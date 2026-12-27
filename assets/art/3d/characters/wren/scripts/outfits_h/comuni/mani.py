import bpy,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='raw/corpo.glb')
s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.show_cavity=True; s.render.resolution_x=700; s.render.resolution_y=700
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=.13; cam.data.clip_start=.001
for i,(d,D) in enumerate([((.1,-.2,-1),.3),((-1,0,-.35),.09),((1,0,.2),.3)]):
    d=Vector(d).normalized(); cam.location=Vector((.275,-.005,.56))+d*D; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); s.render.filepath=f'raw/m{i}.png'; bpy.ops.render.render(write_still=True)
