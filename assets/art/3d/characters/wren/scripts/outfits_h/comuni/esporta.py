import bpy,sys
src,out=sys.argv[-2:]; bpy.ops.wm.open_mainfile(filepath=src)
bpy.ops.export_scene.gltf(filepath=out,export_animations=False,export_image_format='WEBP',export_image_quality=94,export_tangents=False)
