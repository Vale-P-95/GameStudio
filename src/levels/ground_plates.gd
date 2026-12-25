## Ground layers painted from the approved plate of a land (tools/art/ground_from_plate.py), one
## folder per land. They take the place of the layers in `environments/terrain`: every layer of the
## land must be there, in one size, because Terrain3D keeps them in one array.
class_name GroundPlates
extends RefCounted

const DIR := "res://assets/art/environments/ground/"
const SUFFIXES: Dictionary[String, String] = {"albedo": "albedo_height", "normal": "normal_rough"}


static func path(land: String, layer: String, kind: String) -> String:
	return "%s%s/%s_%s.webp" % [DIR, land, layer, SUFFIXES[kind]]


## Metres of one repeat of each layer; empty when the land has no painted ground.
static func metres(land: String) -> Dictionary:
	var file := DIR + land + "/ground.json"
	if land.is_empty() or not FileAccess.file_exists(file):
		return {}
	return JSON.parse_string(FileAccess.get_file_as_string(file))


## Sizes the layers in the game and takes off the tints that corrected the old textures.
static func apply(assets: Terrain3DAssets, land: String) -> void:
	var sizes := metres(land)
	for i in assets.get_texture_count():
		var asset := assets.get_texture_asset(i)
		if sizes.has(asset.name):
			asset.uv_scale = 1.0 / float(sizes[asset.name])
			asset.albedo_color = Color.WHITE
