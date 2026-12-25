## PROTOTYPE - NOT FOR PRODUCTION
## The test land of the ground relief: one 256 m square on a 1 m grid (as a Terrain3D region),
## the share of four materials per metre, and the texture arrays both techniques read.
extends RefCounted

const Banco := preload("res://comune/banco.gd")
const SIZE := 256
## Order of the materials: the channels of the share map.
var names: Array[String] = ["straw_grass", "dirt_path", "river_cobbles", "ploughed_furrows"]
## The height (0..1) that sits on the smooth ground, so that feet stand on the stones.
const LEVEL: Array[float] = [0.25, 0.5, 0.72, 0.5]
const TEXELS := 1024
## Written by prepara.py: heights the right way up and their horizons.
const DATA := "res://uscita/suolo/dati/"

var heights := PackedFloat32Array()
var shares := PackedByteArray()
var height_map: ImageTexture
var share_map: ImageTexture
var colours: Texture2DArray
var normals: Texture2DArray
var reliefs: Texture2DArray
var horizon0: Texture2DArray
var horizon1: Texture2DArray
var tile := PackedFloat32Array()
var depth := PackedFloat32Array()


func build() -> void:
	var noise := FastNoiseLite.new()
	noise.seed = 7
	noise.frequency = 0.045
	var patches := FastNoiseLite.new()
	patches.seed = 21
	patches.frequency = 0.22
	heights.resize(SIZE * SIZE)
	shares.resize(SIZE * SIZE * 4)
	for z in SIZE:
		for x in SIZE:
			var i := z * SIZE + x
			heights[i] = _height(x, z, noise)
			var off := absf(x - path_x(z))
			var broken := patches.get_noise_2d(x, z)
			var stones := clampf(1.55 - off * 0.62 + broken * 0.9, 0.0, 1.0)
			var earth := clampf(2.6 - off * 0.62 + broken * 0.7, 0.0, 1.0) * (1.0 - stones)
			var field := clampf((x - path_x(z) - 6.0) * 0.7 + broken, 0.0, 1.0)
			var rest := (1.0 - stones) * (1.0 - earth)
			var w := [rest * (1.0 - field), earth, stones, rest * field]
			var sum: float = w[0] + w[1] + w[2] + w[3]
			for k in 4:
				shares[i * 4 + k] = int(round(255.0 * w[k] / sum))
	height_map = ImageTexture.create_from_image(height_image())
	share_map = ImageTexture.create_from_image(
		Image.create_from_data(SIZE, SIZE, false, Image.FORMAT_RGBA8, shares)
	)
	_load_materials()


static func path_x(z: float) -> float:
	return 128.0 + 1.6 * sin((z - 128.0) * 0.07)


## Ground height by the triangles' bilinear cell, as the shaders read it.
func height_at(x: float, z: float) -> float:
	var ix := clampi(int(x), 0, SIZE - 2)
	var iz := clampi(int(z), 0, SIZE - 2)
	var fx := x - ix
	var fz := z - iz
	var i := iz * SIZE + ix
	return lerpf(
		lerpf(heights[i], heights[i + 1], fx),
		lerpf(heights[i + SIZE], heights[i + SIZE + 1], fx),
		fz
	)


func height_image() -> Image:
	return Image.create_from_data(
		SIZE, SIZE, false, Image.FORMAT_RF, heights.to_byte_array()
	)


static func _height(x: float, z: float, noise: FastNoiseLite) -> float:
	# The path climbs to a crest at z = 108: a low camera there sees the ground against the sky.
	var crest := 4.2 * exp(-pow((z - 106.0) / 17.0, 2.0))
	var side := 1.2 * exp(-pow((x - 146.0) / 12.0, 2.0))
	return 10.0 + crest + side + 0.55 * noise.get_noise_2d(x, z)


func _load_materials() -> void:
	var sets := {"col": [], "nr": [], "h": [], "or0": [], "or1": []}
	for name in names:
		var spec := Banco.measures(name)
		tile.append(float(spec["tile_m"]))
		depth.append(float(spec["depth_m"]))
		var folder := ProjectSettings.globalize_path(Banco.MATERIALS)
		var data := ProjectSettings.globalize_path(DATA)
		for key: String in sets:
			var from := folder if key in ["col", "nr"] else data
			var image := Image.load_from_file(from + name + "_" + key + ".png")
			image.convert(Image.FORMAT_R8 if key == "h" else Image.FORMAT_RGBA8)
			sets[key].append(image)
	colours = _array(sets["col"])
	normals = _array(sets["nr"])
	reliefs = _array(sets["h"])
	horizon0 = _array(sets["or0"])
	horizon1 = _array(sets["or1"])


static func _array(images: Array) -> Texture2DArray:
	var typed: Array[Image] = []
	for image: Image in images:
		image.generate_mipmaps()
		typed.append(image)
	var texture := Texture2DArray.new()
	texture.create_from_images(typed)
	return texture

