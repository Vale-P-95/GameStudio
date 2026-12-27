## The wet mark of a boot on dry earth or sand: sole and heel darker than the ground and a little
## pressed in. It dries from the thin edges inward and is gone. WetPrints lays them.
class_name WetPrint
extends Decal

## Width and length of the ground it covers (m): the boot itself is 11 by 29 cm.
const SIDE := Vector2(0.2, 0.36)
const PIXELS := Vector2i(72, 128)
const RELIEF := 0.9
const WET_ROUGHNESS := 0.35
## Wet earth keeps this much of the light of the dry one.
const DARKENED := 0.14
## Cover of a print of a soaked boot.
const COVER := 0.94

static var _maps: Dictionary[bool, Array] = {}

var _cover := 0.0
var _age := 0.0
var _life := 1.0


func _init() -> void:
	size = Vector3(SIDE.x, 0.22, SIDE.y)
	upper_fade = 1.5
	lower_fade = 0.6
	normal_fade = 0.35
	distance_fade_enabled = true
	distance_fade_begin = 22.0
	distance_fade_length = 8.0
	visible = false
	_wear(false)
	set_process(false)


## Lays the print at `at`, toes along `way`, on ground of `slope` (its normal). `wetness` is 0..1.
func lay(
	at: Vector3, way: Vector3, slope: Vector3, left: bool, soil: Color, wetness: float
) -> void:
	var up := slope.normalized()
	var toes := (way - up * way.dot(up)).normalized()
	global_transform = Transform3D(Basis(up.cross(toes), up, toes), at)
	_wear(left)
	_cover = COVER * wetness
	_age = 0.0
	modulate = Color(soil.r * DARKENED, soil.g * DARKENED, soil.b * DARKENED, _cover)
	visible = _cover > 0.0
	set_process(visible)


## Seconds the print takes to dry.
func dries_in(seconds: float) -> void:
	_life = maxf(seconds, 0.01)


func _process(delta: float) -> void:
	_age += delta
	modulate.a = _cover * left_after(_age / _life)
	if _age >= _life:
		visible = false
		set_process(false)


## How much of the print is left at a part (0..1) of its life: it holds, then dries.
static func left_after(part: float) -> float:
	return 1.0 - smoothstep(0.25, 1.0, part)


func _wear(left: bool) -> void:
	if _maps.is_empty():
		_maps[false] = _draw_maps(1.0)
		_maps[true] = _draw_maps(-1.0)
	texture_albedo = _maps[left][0]
	texture_normal = _maps[left][1]
	texture_orm = _maps[left][2]


## How much a point of the boot presses, 0..1. `at` is in metres from its middle, toes towards +y;
## the big toe is at -x, as on a right foot seen from above with the toes up.
static func pressed(at: Vector2) -> float:
	# The sole leans inward towards the toes and is narrow at the arch; the heel stands apart.
	var bend := -0.012 * smoothstep(-0.02, 0.13, at.y)
	var half := lerpf(0.036, 0.051, smoothstep(-0.05, 0.05, at.y))
	var waver := 0.0022 * sin(at.y * 95.0 + at.x * 40.0) + 0.0016 * sin(at.x * 170.0 + 1.3)
	var sole := _pill(at - Vector2(bend, 0.0), -0.018, 0.096, half) + waver
	var heel := _pill(at, -0.108, -0.094, 0.037) + waver
	var arch := absf(at.x - 0.012) - 0.02 if at.y < 0.0 and at.y > -0.09 else 1.0
	var out := 1.0 - smoothstep(-0.007, 0.004, minf(sole, heel))
	return maxf(out, 0.35 * (1.0 - smoothstep(-0.012, 0.006, arch)))


static func _pill(at: Vector2, from: float, to: float, radius: float) -> float:
	return Vector2(at.x, at.y - clampf(at.y, from, to)).length() - radius


static func _draw_maps(hand: float) -> Array[ImageTexture]:
	var colour := Image.create(PIXELS.x, PIXELS.y, true, Image.FORMAT_RGBA8)
	var normal := Image.create(PIXELS.x, PIXELS.y, true, Image.FORMAT_RGBA8)
	var orm := Image.create(PIXELS.x, PIXELS.y, true, Image.FORMAT_RGBA8)
	var grain := FastNoiseLite.new()
	grain.frequency = 0.11
	grain.seed = 7
	var step := SIDE.x / PIXELS.x
	for y in PIXELS.y:
		for x in PIXELS.x:
			var spot := (Vector2(x + 0.5, y + 0.5) / Vector2(PIXELS) - Vector2.ONE * 0.5) * SIDE
			spot.x *= hand
			var here := pressed(spot)
			# Water creeps a little past the sole and leaves dry grains inside it.
			var halo := pressed(spot * 0.93)
			var dry := smoothstep(0.1, 0.6, grain.get_noise_2d(x, y)) * 0.5
			var cover := maxf(here * (1.0 - dry), halo * 0.3)
			colour.set_pixel(x, y, Color(1.0, 1.0, 1.0, cover))
			var across := pressed(spot + Vector2(step, 0.0)) - pressed(spot - Vector2(step, 0.0))
			var along := pressed(spot + Vector2(0.0, step)) - pressed(spot - Vector2(0.0, step))
			var up := Vector3(across * hand, -along, 1.0 / RELIEF).normalized()
			normal.set_pixel(x, y, Color(up.x * 0.5 + 0.5, up.y * 0.5 + 0.5, up.z * 0.5 + 0.5))
			orm.set_pixel(x, y, Color(1.0, WET_ROUGHNESS, 0.0))
	var maps: Array[ImageTexture] = []
	for image: Image in [colour, normal, orm]:
		image.generate_mipmaps()
		maps.append(ImageTexture.create_from_image(image))
	return maps
