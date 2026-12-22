## The colour zones of a land (meadow, heath, wheat): one image tints the ground and the grass,
## another holds the weight of each zone, so flowers and shrubs grow where the ground says so.
## Both images are written by the layout generator and cover the whole land, north at the top.
class_name LandZones
extends RefCounted

## Channel of each zone in the weight image.
const CHANNELS := {"meadow": 0, "heath": 1, "wheat": 2}

var _tint: Image
var _weights: Image
var _size := 1.0


## Zones over a square land of `terrain_size` metres centred on the origin.
func _init(tint: Image, weights: Image, terrain_size: float) -> void:
	_tint = tint
	_weights = weights
	_size = terrain_size


## Reads the two images; null when one of them is missing.
static func load_from(tint_path: String, weights_path: String, terrain_size: float) -> LandZones:
	if not ResourceLoader.exists(tint_path) or not ResourceLoader.exists(weights_path):
		return null
	var images: Array[Image] = []
	for path: String in [tint_path, weights_path]:
		var image := (load(path) as Texture2D).get_image()
		image.decompress()
		images.append(image)
	return LandZones.new(images[0], images[1], terrain_size)


## Colour that multiplies the ground and the grass at a point.
func tint_at(x: float, z: float) -> Color:
	return _read(_tint, x, z)


## Weight (0-1) of a zone at a point; 0 for an unknown zone.
func weight_at(zone: String, x: float, z: float) -> float:
	if not CHANNELS.has(zone):
		return 0.0
	return _read(_weights, x, z)[CHANNELS[zone]]


## The tint at one pixel per metre, for the colour map of the terrain. Alpha 0.5 leaves the
## roughness of the ground as it is.
func ground_image() -> Image:
	var image := _tint.duplicate() as Image
	image.convert(Image.FORMAT_RGB8)
	image.resize(int(_size), int(_size), Image.INTERPOLATE_BILINEAR)
	image.convert(Image.FORMAT_RGBA8)
	var bytes := image.get_data()
	for i in range(3, bytes.size(), 4):
		bytes[i] = 128
	return Image.create_from_data(int(_size), int(_size), false, Image.FORMAT_RGBA8, bytes)


func _read(image: Image, x: float, z: float) -> Color:
	var u := clampi(int((x / _size + 0.5) * image.get_width()), 0, image.get_width() - 1)
	var v := clampi(int((z / _size + 0.5) * image.get_height()), 0, image.get_height() - 1)
	return image.get_pixel(u, v)
