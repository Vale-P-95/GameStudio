## The last ray of the day on the place where the squonk weeps (bestiary sheet: "a single pale
## gold ray on its tears"). It guides the eye to the smallest creature of the wood, and it stays
## on the pool for a while when nobody is left to weep.
class_name DuskRay
extends Node3D

const SHAFT_SHADER := preload("dusk_ray.gdshader")
const GOLD := Color("#F2D9A0")
const HEIGHT := 9.0
## Where the ray comes from: low in the west, steep enough to slip between the trunks.
const TOWARDS := Vector3(0.45, -0.8, 0.3)
const ENERGY := 3.6
const SHAFT := 0.26
const GOBO := 128
const FADE_IN := 4.0
const FADE_OUT := 7.0

var light := SpotLight3D.new()
var _shaft_material := ShaderMaterial.new()
var _amount := 0.0
var _tween: Tween


func _init() -> void:
	name = "DuskRay"
	top_level = true
	visible = false


func _ready() -> void:
	var way := TOWARDS.normalized()
	light.light_color = GOLD
	light.spot_range = HEIGHT * 1.6
	light.spot_angle = 17.0
	light.spot_angle_attenuation = 0.5
	light.light_projector = _branches()
	light.spot_attenuation = 0.4
	light.light_specular = 1.4
	light.light_volumetric_fog_energy = 0.0
	light.shadow_enabled = true
	light.shadow_blur = 2.0
	light.distance_fade_enabled = true
	light.distance_fade_begin = 45.0
	light.distance_fade_length = 15.0
	light.distance_fade_shadow = 30.0
	light.look_at_from_position(-way * HEIGHT, Vector3.ZERO, Vector3.RIGHT)
	add_child(light)
	_shaft_material.shader = SHAFT_SHADER
	_shaft_material.set_shader_parameter("tint", GOLD)
	_shaft_material.set_shader_parameter("dust", _dust())
	var cone := CylinderMesh.new()
	cone.height = HEIGHT * 1.3
	cone.top_radius = 0.5
	cone.bottom_radius = 1.5
	cone.cap_top = false
	cone.cap_bottom = false
	cone.radial_segments = 32
	cone.rings = 1
	var shaft := MeshInstance3D.new()
	shaft.name = "Shaft"
	shaft.mesh = cone
	shaft.material_override = _shaft_material
	shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shaft.visibility_range_end = 90.0
	var side := way.cross(Vector3.RIGHT).normalized()
	shaft.basis = Basis(side, -way, side.cross(-way))
	shaft.position = -way * HEIGHT * 0.6
	add_child(shaft)
	_set_amount(_amount)


## The ray finds the ground at `at`.
func fall_on(at: Vector3) -> void:
	global_position = at
	_fade_to(1.0, FADE_IN)


## The sun goes down on it.
func leave() -> void:
	_fade_to(0.0, FADE_OUT)


func is_lit() -> bool:
	return _amount > 0.0


func _fade_to(amount: float, seconds: float) -> void:
	if _tween != null:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_method(_set_amount, _amount, amount, seconds).set_trans(Tween.TRANS_SINE)


func _set_amount(amount: float) -> void:
	_amount = amount
	visible = amount > 0.0
	light.light_energy = ENERGY * amount
	_shaft_material.set_shader_parameter("intensity", SHAFT * amount)


## What the branches let through: a soft patch broken by leaves, not the disc of a lamp.
static func _branches() -> ImageTexture:
	var leaves := FastNoiseLite.new()
	leaves.seed = 41
	leaves.frequency = 0.045
	leaves.fractal_octaves = 3
	var image := Image.create_empty(GOBO, GOBO, true, Image.FORMAT_RGB8)
	for y in GOBO:
		for x in GOBO:
			var at := Vector2(x + 0.5, y + 0.5) / GOBO * 2.0 - Vector2.ONE
			var gap := smoothstep(-0.35, 0.3, leaves.get_noise_2d(x, y) + 0.5 * (0.6 - at.length()))
			var glow := smoothstep(1.0, 0.1, at.length()) * lerpf(0.12, 1.0, gap)
			image.set_pixel(x, y, Color(glow, glow, glow))
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


static func _dust() -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.seed = 7
	noise.frequency = 0.05
	var image := noise.get_seamless_image(GOBO, GOBO)
	image.convert(Image.FORMAT_RGB8)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)
