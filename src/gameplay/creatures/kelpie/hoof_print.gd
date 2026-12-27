## One print of the kelpie pressed in the mud and full of water: a dark wet hollow in the shape of a
## hoof, its lip pushed up, its toe towards +Z.
class_name HoofPrint
extends Decal

## Side of the square it covers: the print itself is 22 cm long (m).
const SIDE := 0.44
const PIXELS := 128
## Colours of the mud: at the foot of the walls, under the water, and pushed up on the lip.
## The terrain hardly shines: the sky in the water is painted, from the deep side to the bright one.
const WALL := Color(0.24, 0.15, 0.1)
const DEEP_WATER := Color(0.17, 0.14, 0.13)
const BRIGHT_WATER := Color(0.36, 0.4, 0.47)
const LIP := Color(0.52, 0.35, 0.22)
const WATER_ROUGHNESS := 0.1
const LIP_ROUGHNESS := 0.6
## How steep walls and lip look in the light.
const RELIEF := 2.6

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
	# No edge of mud is clean: the outline wavers.
	var angle := at.angle()
	var waver := 0.03 * sin(angle * 3.0 + 0.7) + 0.022 * sin(angle * 7.0 + 2.1)
	waver += 0.012 * sin(angle * 13.0)
	# A round toe, straight quarters and blunt heels.
	var bend := 2.0 if at.y > 0.0 else 3.6
	var across := pow(absf(at.x) / 0.42, bend)
	var outline := pow(across + pow(absf(at.y) / 0.46, bend), 1.0 / bend) + waver
	var hollow := 1.0 - smoothstep(0.62, 1.06, outline)
	# The frog, a low wedge from the heel: it presses less than the wall of the hoof.
	var width := 0.12 * smoothstep(0.1, -0.5, at.y)
	var frog := 1.0 - smoothstep(width * 0.4, width + 0.07, absf(at.x))
	hollow *= 1.0 - 0.72 * frog * smoothstep(0.12, -0.12, at.y)
	var toe := lerpf(0.55, 1.0, smoothstep(-0.5, 0.5, at.y))
	return hollow - 0.32 * toe * exp(-pow((outline - 1.2) / 0.13, 2.0))


static func _draw_maps() -> Array[ImageTexture]:
	var colour := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var normal := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var orm := Image.create(PIXELS, PIXELS, true, Image.FORMAT_RGBA8)
	var step := 2.0 / PIXELS
	for y in PIXELS:
		for x in PIXELS:
			var at := Vector2(x + 0.5, y + 0.5) * step - Vector2.ONE
			var depth := pressed(at)
			var wet := smoothstep(0.35, 0.75, depth)
			var sky := 0.75 * smoothstep(-0.28, 0.36, at.y + 0.3 * at.x)
			var water := DEEP_WATER.lerp(BRIGHT_WATER, sky)
			var paint := LIP.lerp(WALL, smoothstep(-0.12, 0.35, depth)).lerp(water, wet)
			var seen := 1.0 - smoothstep(0.6, 0.95, at.length())
			var cover := maxf(smoothstep(0.02, 0.4, depth) * 0.92, clampf(-depth * 1.6, 0.0, 0.5))
			colour.set_pixel(x, y, Color(paint, seen * maxf(cover, 0.16)))
			# The water in the hollow lies flat; only the walls and the lip tilt.
			var tilt := Vector2(
				pressed(at + Vector2(step, 0.0)) - pressed(at - Vector2(step, 0.0)),
				pressed(at + Vector2(0.0, step)) - pressed(at - Vector2(0.0, step))
			)
			tilt *= (1.0 - wet) * RELIEF / (step * PIXELS * 0.12)
			var up := Vector3(tilt.x, -tilt.y, 1.0).normalized()
			normal.set_pixel(x, y, Color(up.x * 0.5 + 0.5, up.y * 0.5 + 0.5, up.z * 0.5 + 0.5))
			orm.set_pixel(x, y, Color(1.0, lerpf(LIP_ROUGHNESS, WATER_ROUGHNESS, wet), 0.0))
	var maps: Array[ImageTexture] = []
	for image: Image in [colour, normal, orm]:
		image.generate_mipmaps()
		maps.append(ImageTexture.create_from_image(image))
	return maps
