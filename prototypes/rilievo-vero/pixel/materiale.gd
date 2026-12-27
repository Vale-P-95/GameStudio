## PROTOTYPE - NOT FOR PRODUCTION
## Builds the relief materials. Load with preload("res://pixel/materiale.gd").
extends RefCounted

const BENCH := preload("res://comune/banco.gd")
const MAPS := "res://uscita/pixel/mappe/"
## Metres walked sideways by one step, measured on our maps for about 2-3% of wrong rays.
const STRIDE := {
	"drystone_wall": 0.024, "mortared_fieldstone": 0.030, "terracotta_tiles": 0.040,
	"thatch_layered": 0.016, "conifer_bark": 0.014, "granite_setts": 0.024, "atlas": 0.024,
}
static var _shaders := {}
static var _maps := {}


## `defines`: any of RELIEF_EDGE, RELIEF_SHELL, RELIEF_ATLAS, RELIEF_CONES.
static func make(name: String, defines: Array, values: Dictionary = {}) -> ShaderMaterial:
	var key := ",".join(defines)
	if not _shaders.has(key):
		var cut := defines.has("RELIEF_EDGE") or defines.has("RELIEF_SHELL")
		var code := "shader_type spatial;\nrender_mode cull_back%s;\n" % (", alpha_to_coverage" if cut else "")
		for word: String in defines:
			code += "#define %s\n" % word
		var shader := Shader.new()
		shader.code = code + "#include \"res://pixel/relief_surface.gdshaderinc\"\n"
		_shaders[key] = shader
	var material := ShaderMaterial.new()
	material.shader = _shaders[key]
	for kind: Array in [["colour_map", "col"], ["normal_map", "nr"], ["height_map", "hc"], ["horizon_a", "or0"], ["horizon_b", "or1"]]:
		material.set_shader_parameter(kind[0], _map(name, kind[1]))
	material.set_shader_parameter("depth_m", measures(name)["depth_m"])
	material.set_shader_parameter("stride_m", STRIDE[name])
	for word: String in values:
		material.set_shader_parameter(word, values[word])
	return material


static func measures(name: String) -> Dictionary:
	if name == "atlas":
		return {"tile_m": 2.4, "depth_m": 0.09}
	return JSON.parse_string(FileAccess.get_file_as_string(MAPS + name + ".json"))


static func _map(name: String, kind: String) -> Texture2D:
	var key := name + kind
	if _maps.has(key):
		return _maps[key]
	if kind == "hc":
		# the mips are made outside: mean height, but the NARROWEST cone
		var data := FileAccess.get_file_as_bytes(MAPS + name + "_hc.bin")
		var size := 2048 if name == "atlas" else 1024
		_maps[key] = ImageTexture.create_from_image(Image.create_from_data(size, size, true, Image.FORMAT_RGH, data))
	elif kind in ["or0", "or1"] or name == "atlas":
		var image := Image.load_from_file(ProjectSettings.globalize_path(MAPS + "%s_%s.png" % [name, kind]))
		image.generate_mipmaps()
		_maps[key] = ImageTexture.create_from_image(image)
	else:
		_maps[key] = BENCH.texture(name, kind)
	return _maps[key]
