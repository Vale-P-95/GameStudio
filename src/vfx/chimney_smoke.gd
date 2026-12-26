## Slow blue-grey smoke of a chimney or of a camp fire: painted billows that climb, widen, curl
## and break apart, leaning with the shared wind. Sun, lamps and ambient light them. It casts no
## light and has no collision, and it is not drawn far away.
class_name ChimneySmoke
extends GPUParticles3D

const SMOKE_SHADER := preload("res://assets/art/shaders/chimney_smoke.gdshader")
const FLOW_NOISE := preload(
	"res://assets/art/3d/environments/hollow_plains/interiors/interior_wear_noise.png"
)
const PUFFS := 16
const LIFE := 7.0
const RANGE := 140.0
## Colour near the mouth of the chimney, colour of the high puffs and their opacity.
const LIT := Color("#C9BBAA")
const COOL := Color("#9FA9B8")
const DENSITY := 0.66
## The puffs are born this far down the flue (m): they are already thick when they come out.
const FLUE := 1.2
## Seconds between two looks at the distance: it thins out before it is no longer drawn.
const LOOK_EVERY := 0.1

## Width of a puff at the mouth of the chimney (m).
@export var size := 0.55

var _look: ShaderMaterial
var _wait := 0.0
var _shown := 1.0


func _ready() -> void:
	name = "ChimneySmoke"
	amount = PUFFS
	lifetime = LIFE
	preprocess = LIFE
	randomness = 0.2
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = RANGE
	# The wind moves the puffs in the shader, so the box must hold a storm in any direction.
	visibility_aabb = AABB(Vector3(-9.0, -1.0, -9.0), Vector3(18.0, 11.0, 18.0))
	process_material = _motion()
	var card := QuadMesh.new()
	card.size = Vector2.ONE * size
	_look = ShaderMaterial.new()
	_look.shader = SMOKE_SHADER
	_look.set_shader_parameter("flow_noise", FLOW_NOISE)
	_look.set_shader_parameter("lit_color", LIT)
	_look.set_shader_parameter("cool_color", COOL)
	_look.set_shader_parameter("density", DENSITY)
	_look.set_shader_parameter("life_time", LIFE)
	card.material = _look
	draw_pass_1 = card
	# Neighbouring chimneys look in different frames.
	_wait = LOOK_EVERY * fposmod(global_position.x * 0.37 + global_position.z * 0.61, 1.0)


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = LOOK_EVERY
	var camera := get_viewport().get_camera_3d()
	if camera == null or visibility_range_end <= 0.0:
		return
	var far := camera.global_position.distance_to(global_position)
	var shown := HearthFire.shown_from(far, visibility_range_end)
	if shown != _shown:
		_shown = shown
		_look.set_shader_parameter("density", DENSITY * shown)


func _motion() -> ParticleProcessMaterial:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = size * 0.2
	motion.emission_shape_offset = Vector3.DOWN * FLUE
	motion.direction = Vector3.UP
	motion.spread = 7.0
	motion.initial_velocity_min = 0.6
	motion.initial_velocity_max = 0.85
	motion.gravity = Vector3(0.0, 0.01, 0.0)
	motion.scale_min = 0.8
	motion.scale_max = 1.2
	var growth := Curve.new()
	growth.max_value = 4.0
	growth.add_point(Vector2(0.0, 1.05))
	growth.add_point(Vector2(1.0, 3.4))
	var texture := CurveTexture.new()
	texture.curve = growth
	motion.scale_curve = texture
	return motion
