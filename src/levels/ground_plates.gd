## Ground layers painted from the approved plate of a land (tools/art/ground_from_plate.py), one
## folder per land. They take the place of the layers in `environments/terrain`: every layer of the
## land must be there, in one size, because Terrain3D keeps them in one array.
class_name GroundPlates
extends RefCounted

const DIR := "res://assets/art/environments/ground/"
const SUFFIXES: Dictionary[String, String] = {"albedo": "albedo_height", "normal": "normal_rough"}
## The layers of a land without a plate (tools/art/make_terrain_textures.py).
const OLD_DIR := "res://assets/art/environments/terrain"
const FLAT_SIZE := 64


static func path(land: String, layer: String, kind: String) -> String:
	return "%s%s/%s_%s.webp" % [DIR, land, layer, SUFFIXES[kind]]


## Gives a layer its painted textures, those of the plate of `land` when it has one. A missing file
## leaves a flat `colour`. Albedo and normal must share one size for Terrain3D.
static func dress(asset: Terrain3DTextureAsset, land: String, colour: Color) -> void:
	asset.albedo_texture = _texture(land, asset.name, "albedo", colour, true)
	asset.normal_texture = _texture(land, asset.name, "normal", Color(0.5, 0.5, 1.0), false)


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


static func _texture(
	land: String, layer: String, kind: String, colour: Color, noisy: bool
) -> Texture2D:
	var file := "%s/terrain_%s_%s.png" % [OLD_DIR, layer, kind]
	if not land.is_empty():
		file = path(land, layer, kind)
	if ResourceLoader.exists(file):
		return load(file)
	var image := Image.create(FLAT_SIZE, FLAT_SIZE, true, Image.FORMAT_RGBA8)
	image.fill(colour)
	if noisy:
		var rng := RandomNumberGenerator.new()
		rng.seed = hash(colour.to_html())
		for y in FLAT_SIZE:
			for x in FLAT_SIZE:
				image.set_pixel(x, y, colour.lightened(rng.randf_range(-0.06, 0.06)))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
