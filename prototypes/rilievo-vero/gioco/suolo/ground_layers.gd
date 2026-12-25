## PROTOTYPE - NOT FOR PRODUCTION
## Swaps the painted textures of a terrain for the relief layers of prepara.py, and loads the maps
## that terrain_relief.gd needs. Reads PNG files at run time: in the game they would be imported.
extends RefCounted

const DIR := "res://prototypes/rilievo-vero/uscita/gioco-suolo/dati/"

var layers := {}
var _terrain: Terrain3D
var _old: Terrain3DAssets


## `names`: the layers in the order of the terrain. `swell`: share of the painted hollows by layer.
func swap(terrain: Terrain3D, names: Array, swell := {}, compress := true) -> void:
	_terrain = terrain
	_old = terrain.assets
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "layers.json"))
	var assets := Terrain3DAssets.new()
	var values := PackedVector4Array()
	var stacks := {"h": [] as Array[Image], "or0": [] as Array[Image], "or1": [] as Array[Image]}
	for i in names.size():
		var spec: Dictionary = table[names[i]]
		var old := _old.get_texture_asset(i)
		var asset := Terrain3DTextureAsset.new()
		asset.name = old.name
		asset.id = i
		asset.albedo_color = old.albedo_color
		asset.albedo_texture = _texture("%s_col" % names[i], compress)
		asset.normal_texture = _texture("%s_nr" % names[i], compress)
		asset.uv_scale = 1.0 / float(spec["tile_m"])
		asset.normal_depth = float(spec.get("normal_depth", old.normal_depth))
		asset.ao_strength = old.ao_strength
		asset.detiling_rotation = float(spec["detile"])
		asset.detiling_shift = float(spec["detile"])
		assets.set_texture_asset(i, asset)
		values.append(Vector4(spec["depth_m"], spec["level"], swell.get(names[i], 1.0), 0.0))
		for kind: String in stacks:
			stacks[kind].append(_image("%s_%s" % [names[i], kind]))
	values.resize(32)
	layers = {"table": values}
	for kind: String in stacks:
		var stack := Texture2DArray.new()
		stack.create_from_images(stacks[kind])
		layers["heights" if kind == "h" else kind] = stack
	terrain.assets = assets


func restore() -> void:
	_terrain.assets = _old


static func _image(file: String) -> Image:
	var image := Image.load_from_file(DIR + file + ".png")
	image.generate_mipmaps()
	return image


static func _texture(file: String, compress: bool) -> ImageTexture:
	var image := _image(file)
	if compress:
		image.compress(Image.COMPRESS_S3TC)
	return ImageTexture.create_from_image(image)
