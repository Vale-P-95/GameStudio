## One print of the kelpie pressed in the mud and full of water: a dark wet hollow in the shape of a
## hoof, its lip pushed up, its toe towards +Z.
class_name HoofPrint
extends Decal

## Side of the square it covers: the print itself is 22 cm long (m).
const SIDE := 0.44
const PIXELS := 96
const WET_MUD := Color(0.11, 0.075, 0.055)
const WATER_ROUGHNESS := 0.13
const LIP_ROUGHNESS := 0.55

static var _maps: Array[ImageTexture] = []


func _init() -> void:
	if _maps.is_empty():
		_maps = _draw_maps()
	size = Vector3(SIDE, 0.3, SIDE)
	texture_albedo = _maps[0]
	texture_normal = _maps[1]
	texture_orm = _maps[2]
	normal_fade = 0.4
	distance_fade_enabled = true
	distance_fade_begin = 35.0
	distance_fade_length = 12.0


## How deep the mud is pressed at a point of the print, in half sides: 1 in the hollow, below 0 on
## the lip pushed up around it.
static func pressed(at: Vector2) -> float:
	# A hoof is a round toe and straighter quarters, open at the heel by the wedge of the frog.
	var outline := Vector2(at.x / 0.42, (at.y - 0.02) / 0.5).length()
	var hollow := 1.0 - smoothstep(0.88, 1.04, outline)
	var frog := smoothstep(0.06, 0.0, absf(at.x) - 0.16 * smoothstep(0.12, -0.5, at.y))
	hollow *= 1.0 - 0.75 * frog * smoothstep(0.14, 0.02, at.y)
	var lip := exp(-pow((outline - 1.17) / 0.12, 2.0))
	return hollow - 0.45 * lip


static func _draw_maps() -> Array[ImageTexture]:
	var colour := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var normal := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var orm := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var step := 2.0 / PIXELS
	for y in PIXELS:
		for x in PIXELS:
			var at := Vector2(x + 0.5, y + 0.5) * step - Vector2.ONE
			var depth := pressed(at)
			var wet := clampf(depth, 0.0, 1.0)
			var seen := 1.0 - smoothstep(0.62, 0.98, at.length())
			colour.set_pixel(x, y, Color(WET_MUD, seen * lerpf(0.3, 0.92, wet)))
			# The water in the hollow lies flat; only the walls and the lip tilt.
			var flat := 1.0 - smoothstep(0.7, 0.95, wet)
			var tilt := Vector2(
				pressed(at + Vector2(step, 0.0)) - pressed(at - Vector2(step, 0.0)),
				pressed(at + Vector2(0.0, step)) - pressed(at - Vector2(0.0, step))
			)
			var up := Vector3(tilt.x * flat * 1.6, -tilt.y * flat * 1.6, 1.0).normalized()
			normal.set_pixel(x, y, Color(up.x * 0.5 + 0.5, up.y * 0.5 + 0.5, up.z * 0.5 + 0.5))
			orm.set_pixel(x, y, Color(1.0, lerpf(LIP_ROUGHNESS, WATER_ROUGHNESS, wet), 0.0))
	var maps: Array[ImageTexture] = []
	for image: Image in [colour, normal, orm]:
		image.generate_mipmaps()
		maps.append(ImageTexture.create_from_image(image))
	return maps
