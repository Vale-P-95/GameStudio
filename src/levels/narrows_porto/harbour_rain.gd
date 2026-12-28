## The rain on the new harbour: stone and wood that darken and shine, dry under every roof, drops
## that let go of the eaves. It follows the `amount` of the RainWeather beside it, which the clock
## makes, and dries slowly after it. What is under a roof comes from data/porto_tetti.bin, written
## by tools/blender/narrows_porto/tetti.py.
class_name HarbourRain
extends Node3D

const COAT := preload("res://assets/art/shaders/harbour_rain_coat.gdshader")
const STREAK := preload("res://assets/art/shaders/harbour_rain_streak.gdshader")
const EAVES := preload("res://assets/art/shaders/harbour_eaves.gdshader")
## As in tetti.py: cells on a side, first corner (x, z) and side (m).
const CELLS := 384
const CORNER := Vector2(-36.0, -60.0)
const SIDE := 96.0
## A drop as the eye sees it in a thirtieth of a second (m), how many there are and how fast they
## fall (m/s).
const DROP := Vector2(0.004, 0.28)
const DROPS := 9000
const FALL := 9.0
## Drops on their way from each point of the eaves.
const PER_POINT := 2

@export_file("*.bin") var roofs_path := "res://src/levels/narrows_porto/data/porto_tetti.bin"
## Seconds of full rain that wet the harbour through, and that it takes to dry after it.
@export var soaks_in := 45.0
@export var dries_in := 240.0
@export var sea_level := -0.3

## How wet the harbour is, from 0 to 1.
var soak := 0.0
var roofs: ImageTexture
## The highest thing over every cell (m).
var heights: Image
var coat: MeshInstance3D
var eaves: MultiMeshInstance3D

var _weather: RainWeather
## The rain the shaders were last told of.
var _said := 0.0


func _ready() -> void:
	var bytes := FileAccess.get_file_as_bytes(roofs_path)
	var many := CELLS * CELLS * 2
	heights = Image.create_from_data(CELLS, CELLS, false, Image.FORMAT_RH, bytes.slice(0, many))
	roofs = ImageTexture.create_from_image(heights)
	_make_coat()
	_make_eaves(bytes.slice(many).to_float32_array())
	_show()


func _process(delta: float) -> void:
	if _weather == null:
		_weather = get_node_or_null("../RainWeather") as RainWeather
		if _weather == null:
			return
		_weather.wear(_told(STREAK), DROP, DROPS, FALL)
	var falling := _weather.amount
	var before := soak
	soak = soaked(soak, falling, delta, soaks_in, dries_in)
	if soak != before or falling != _said:
		_show()


## Wet through at once, or dry, without waiting for the rain.
func set_soak(value: float) -> void:
	soak = value
	_show()


## How wet a thing that is `now` will be after `delta` seconds under this much rain. A light rain
## wets it through as well, only later.
static func soaked(now: float, falling: float, delta: float, wets: float, dries: float) -> float:
	if falling > 0.01:
		return minf(now + delta * falling / wets, 1.0)
	return maxf(now - delta / dries, 0.0)


## The highest thing over a point of the harbour (m), -50 where there is nothing.
func highest_over(at: Vector3) -> float:
	var cell := Vector2i(((Vector2(at.x, at.z) - CORNER) * CELLS / SIDE).floor())
	if not Rect2i(0, 0, CELLS, CELLS).has_point(cell):
		return -50.0
	return heights.get_pixelv(cell).r


func _show() -> void:
	_said = _weather.amount if _weather != null else 0.0
	var film := coat.material_override as ShaderMaterial
	film.set_shader_parameter(&"soak", soak)
	film.set_shader_parameter(&"rain", _said)
	coat.visible = soak > 0.0
	# The roofs go on dripping for a while after the rain.
	var flow := maxf(_said, smoothstep(0.75, 1.0, soak) * 0.35)
	(eaves.material_override as ShaderMaterial).set_shader_parameter(&"flow", flow)
	eaves.visible = flow > 0.01


func _told(shader: Shader) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = shader
	paint.set_shader_parameter(&"roofs", roofs)
	paint.set_shader_parameter(&"roofs_corner", CORNER)
	paint.set_shader_parameter(&"roofs_side", SIDE)
	return paint


func _make_coat() -> void:
	var sheet := QuadMesh.new()
	sheet.size = Vector2(2.0, 2.0)
	var film := _told(COAT)
	# Before the sea and all that can be seen through.
	film.render_priority = -99
	film.set_shader_parameter(&"grain", StorybookAtmosphere.noise_texture(512, 5.0, 4, 33, false))
	film.set_shader_parameter(&"sea_level", sea_level)
	coat = MeshInstance3D.new()
	coat.name = "Coat"
	coat.mesh = sheet
	coat.material_override = film
	coat.extra_cull_margin = 16384.0
	coat.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(coat)


## `points`: x, height, z and height of what is below, for each point of the eaves.
func _make_eaves(points: PackedFloat32Array) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_custom_data = true
	var sheet := QuadMesh.new()
	sheet.size = Vector2.ONE
	many.mesh = sheet
	many.instance_count = points.size() / 4 * PER_POINT
	var chance := RandomNumberGenerator.new()
	chance.seed = 71
	for i in many.instance_count:
		var n := i / PER_POINT * 4
		var off := Vector3(chance.randf_range(-0.12, 0.12), 0.0, chance.randf_range(-0.05, 0.05))
		var at := Vector3(points[n], points[n + 1], points[n + 2]) + off
		many.set_instance_transform(i, Transform3D(Basis.IDENTITY, at))
		var falls := points[n + 1] - points[n + 3]
		many.set_instance_custom_data(i, Color(falls, chance.randf(), chance.randf()))
	var drip := ShaderMaterial.new()
	drip.shader = EAVES
	eaves = MultiMeshInstance3D.new()
	eaves.name = "Eaves"
	eaves.multimesh = many
	eaves.material_override = drip
	eaves.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(eaves)
