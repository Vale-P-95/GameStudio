## The 3D material library: a ShaderMaterial for any surface by name, ready for a MeshInstance3D.
## var wall := Library3D.material("ashlar_city")
## var mossy := Library3D.material("river_cobbles", {"cover": "moss_thick", "cover_amount": 0.6})
## Extra keys of `options` are shader parameters of assets/art/shaders/library3d.gdshader.
class_name Library3D
extends RefCounted

const FOLDER := "res://assets/art/environments/library3d/"
const SHADER := preload("res://assets/art/shaders/library3d.gdshader")


static func names() -> PackedStringArray:
	var found := PackedStringArray()
	for file: String in DirAccess.get_files_at(FOLDER):
		if file.ends_with(".json"):
			found.append(file.get_basename())
	found.sort()
	return found


static func info(name: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(FOLDER + name + ".json"))


static func material(name: String, options: Dictionary = {}) -> ShaderMaterial:
	var data := info(name)
	var made := ShaderMaterial.new()
	made.shader = SHADER
	made.set_shader_parameter("albedo_height", load(FOLDER + name + "_albedo_height.webp"))
	made.set_shader_parameter("normal_rough", load(FOLDER + name + "_normal_rough.webp"))
	# the relief throws its own shadow
	made.set_shader_parameter("shade_low", load(FOLDER + name + "_shade_low.webp"))
	made.set_shader_parameter("shade_high", load(FOLDER + name + "_shade_high.webp"))
	made.set_shader_parameter("shade_strength", 0.85)
	made.set_shader_parameter("tile_m", float(data["tile_m"]))
	made.set_shader_parameter("depth_m", float(data["depth_m"]))
	# normals steeper than the relief itself blacken the faces when the sun is low
	made.set_shader_parameter(
		"normal_strength", clampf(2.0 / float(data.get("normal_steepness", 2.0)), 0.5, 1.0)
	)
	for key: String in options:
		if key == "cover":
			var cover: String = options[key]
			made.set_shader_parameter(
				"cover_albedo_height", load(FOLDER + cover + "_albedo_height.webp")
			)
			made.set_shader_parameter(
				"cover_normal_rough", load(FOLDER + cover + "_normal_rough.webp")
			)
			made.set_shader_parameter("cover_tile_m", float(info(cover)["tile_m"]))
		else:
			made.set_shader_parameter(key, options[key])
	return made
