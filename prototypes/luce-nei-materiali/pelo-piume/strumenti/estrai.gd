# PROTOTYPE - NOT FOR PRODUCTION
## Writes the vertices of the coats as Godot draws them (with its own tangents), for bake_coat.py.
##   godot --headless --path . --script res://strumenti/estrai.gd -- basajaun volpe
extends SceneTree


func _init() -> void:
	for model: String in OS.get_cmdline_user_args():
		var index := 0
		var many: bool = int(CoatModels.LIST[model]["mesh"]) == -2
		for surface in CoatModels.surfaces(CoatModels.LIST[model]["file"]):
			if CoatModels.has_coat(model, surface, index):
				_write(model + ("_%d" % index if many else ""), surface)
			index += 1
	quit()


func _write(model: String, surface: Dictionary) -> void:
	var a: Array = surface["arrays"]
	var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var file := FileAccess.open("res://tmp_assets/%s.verts" % model, FileAccess.WRITE)
	var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	file.store_32(points.size())
	file.store_32(indices.size())
	file.store_buffer(points.to_byte_array())
	file.store_buffer((a[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array())
	file.store_buffer(PackedFloat32Array(a[Mesh.ARRAY_TANGENT]).to_byte_array())
	file.store_buffer((a[Mesh.ARRAY_TEX_UV] as PackedVector2Array).to_byte_array())
	file.store_buffer(indices.to_byte_array())
	file.close()
	var material := surface["material"] as BaseMaterial3D
	var paint := Image.create(8, 8, false, Image.FORMAT_RGB8)
	paint.fill(Color(0.5, 0.5, 0.5))
	if material != null and material.albedo_texture != null:
		paint = material.albedo_texture.get_image()
	paint.resize(1024, 1024, Image.INTERPOLATE_LANCZOS)
	paint.save_png("res://tmp_assets/%s_paint.png" % model)
	print(model, " ", points.size(), " vertices, ", indices.size() / 3, " triangles")
