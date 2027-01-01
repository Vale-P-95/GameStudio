## Smoke and dust that every light strikes from its true side: the sun behind a column burns
## through its thin parts, a fire under it lights its belly, a lamp beside it one flank. Painted
## billows as [ChimneySmoke], of which it is a drop-in alternative. Nothing uses it by default.
##
## [codeblock]
## add_child(SixWaySmoke.chimney(0.55))
## SixWaySmoke.heavy_blow(1.4).burst(level, hit_position)
## [/codeblock]
class_name SixWaySmoke
extends GPUParticles3D

const SHADER := preload("res://assets/art/shaders/six_way_smoke.gdshader")
## Light let through the puff, 64 moments each: tools/vfx/make_six_way_smoke.py.
const SHEET_A := preload("res://assets/art/textures/vfx/six_way_smoke_a.png")
const SHEET_B := preload("res://assets/art/textures/vfx/six_way_smoke_b.png")
## Half the side of the card at the corners of its octagon.
const CORNER := 0.41421356
## The puff fills its card, that of [ChimneySmoke] about four fifths: same smoke, smaller card.
const FILL := 0.82

## The card is an octagon: a sixth less screen to blend than a square, and nothing is cut.
static var _octagon: ArrayMesh

## Width of a puff when it is born (m).
@export var size := 0.45
## How many times wider it is at the end.
@export var growth := 3.4
@export_range(1, 64) var puffs := 16
## Seconds a puff lives.
@export var life := 7.0
@export_range(0.0, 1.0) var density := 0.66
## Colour of the young puffs and of the old ones.
@export var lit := Color("#C9BBAA")
@export var cool := Color("#9FA9B8")
@export_group("Light")
## Strength of the light that comes through from behind.
@export_range(0.0, 4.0) var through := 1.4
## Glow of the embers under the puffs that have just left them; black for none.
@export var mouth_glow := Color(0.5, 0.24, 0.1)
## Share of its own colour kept in the dark.
@export_range(0.0, 0.3) var night_lift := 0.1
@export_group("Motion")
## Slowest and fastest start (m/s), and how wide the cone of the directions is (degrees).
@export var speed := Vector2(0.6, 0.85)
@export var spread := 7.0
@export var damping := 0.0
@export var lift := 0.01
## Radius of the ball where the puffs are born, and how far under the node it lies (m).
@export var mouth := 0.11
@export var depth := 1.2
## Radius of a ring where they are born instead (m): smoke that comes out all around a hood.
@export var ring := 0.0
@export var wind_carry := 0.24
@export var curl := 0.34
## First and last moment of the sheets that are shown: dust starts already open.
@export var moments := Vector2(0.0, 1.0)
## Share of the life in which a puff appears, and the one from which it fades.
@export var fades := Vector2(0.07, 0.4)
@export_group("Reach")
## Beyond this it is not drawn (m).
@export var seen_from := 140.0
## Metres over which a puff fades where it meets something solid.
@export var soft_distance := 0.25
## Metres from the camera under which a puff fades out; 0 never fades.
@export var near_fade := 0.0


## The smoke of a chimney whose mouth is `width` metres wide.
static func chimney(width := 0.55) -> SixWaySmoke:
	var smoke := SixWaySmoke.new()
	smoke.size = width * FILL
	smoke.mouth = width * 0.2
	return smoke


## The thinner smoke of an open fire, lit from below by the light of the fire itself.
static func campfire(width := 0.5) -> SixWaySmoke:
	var smoke := SixWaySmoke.new()
	smoke.size = width
	smoke.mouth = width * 0.35
	smoke.puffs = 12
	smoke.life = 5.0
	smoke.growth = 3.0
	smoke.density = 0.42
	smoke.depth = 0.0
	smoke.spread = 10.0
	smoke.speed = Vector2(0.7, 1.0)
	smoke.lit = Color("#B5A797")
	smoke.mouth_glow = Color.BLACK
	smoke.fades = Vector2(0.18, 0.35)
	smoke.near_fade = 0.5
	return smoke


## One burst of dust thrown up by a heavy blow that reaches about `radius` metres.
static func heavy_blow(radius := 1.4) -> SixWaySmoke:
	var dust := SixWaySmoke.new()
	dust.one_shot = true
	dust.explosiveness = 0.95
	dust.size = radius * 0.46
	dust.growth = 2.3
	dust.puffs = 16
	dust.life = 1.5
	dust.density = 0.7
	dust.lit = Color("#C4A982")
	dust.cool = Color("#B7A182")
	dust.mouth_glow = Color.BLACK
	dust.night_lift = 0.04
	# Dust is heavier than smoke: less light comes through.
	dust.through = 0.6
	dust.mouth = radius * 0.35
	dust.depth = -radius * 0.12
	dust.speed = Vector2(radius * 0.4, radius * 1.9)
	dust.spread = 88.0
	dust.damping = radius * 2.6
	dust.lift = -0.8
	dust.curl = 0.0
	dust.moments = Vector2(0.1, 1.0)
	dust.fades = Vector2(0.04, 0.25)
	dust.soft_distance = 0.4
	dust.near_fade = 0.4
	return dust


func _ready() -> void:
	amount = puffs
	lifetime = life
	preprocess = 0.0 if one_shot else life
	randomness = 0.2
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	visibility_range_end = seen_from
	visibility_aabb = reach()
	process_material = _motion()
	draw_pass_1 = _card()
	material_override = look()


## Adds this burst to `parent` at `where`; it frees itself when the dust has settled.
func burst(parent: Node, where: Vector3) -> SixWaySmoke:
	parent.add_child(self)
	global_position = where
	finished.connect(queue_free)
	restart()
	return self


## The box that holds every puff, with a storm of three times the usual wind from any side:
## the wind moves the puffs in the shader, where the engine cannot see them.
func reach() -> AABB:
	var wide := size * growth
	var side := maxf(mouth, ring) + wide + curl + wind_carry * 3.0 * 1.35 * life
	side += sin(deg_to_rad(spread)) * speed.y * life
	var top := speed.y * life + absf(lift) * life * life * 0.5 + wide
	var bottom := maxf(depth, 0.0) + mouth + wide
	return AABB(Vector3(-side, -bottom, -side), Vector3(side * 2.0, bottom + top, side * 2.0))


## The material of the puffs, from the values above.
func look() -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	var values := {
		"sheet_a": SHEET_A,
		"sheet_b": SHEET_B,
		"lit_color": lit,
		"cool_color": cool,
		"density": density,
		"life_time": life,
		"moments": moments,
		"fades": fades,
		"wind_carry": wind_carry,
		"curl": curl,
		"soft_distance": soft_distance,
		"near_fade": near_fade,
		"through": through,
		"mouth_glow": mouth_glow,
		"night_lift": night_lift,
	}
	for key: String in values:
		paint.set_shader_parameter(key, values[key])
	return paint


func _motion() -> ParticleProcessMaterial:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = mouth
	if ring > 0.0:
		motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		motion.emission_ring_axis = Vector3.UP
		motion.emission_ring_radius = ring
		motion.emission_ring_inner_radius = ring * 0.75
		motion.emission_ring_height = mouth
	motion.emission_shape_offset = Vector3.DOWN * depth
	motion.direction = Vector3.UP
	motion.spread = spread
	motion.initial_velocity_min = speed.x
	motion.initial_velocity_max = speed.y
	motion.damping_min = damping
	motion.damping_max = damping
	motion.gravity = Vector3.UP * lift
	motion.scale_min = size * 0.8
	motion.scale_max = size * 1.2
	var wider := Curve.new()
	wider.max_value = maxf(growth, 1.0)
	wider.add_point(Vector2(0.0, 1.0))
	wider.add_point(Vector2(1.0, growth))
	var texture := CurveTexture.new()
	texture.curve = wider
	motion.scale_curve = texture
	return motion


## An octagon around the unit circle, with the UVs of the square it is cut from.
static func _card() -> ArrayMesh:
	if _octagon != null:
		return _octagon
	var points := PackedVector3Array()
	var uvs := PackedVector2Array()
	for i in 8:
		var angle := TAU * (i + 0.5) / 8.0
		var spot := Vector2.from_angle(angle) * sqrt(1.0 + CORNER * CORNER) * 0.5
		points.append(Vector3(spot.x, spot.y, 0.0))
		uvs.append(Vector2(spot.x + 0.5, 0.5 - spot.y))
	var triangles := PackedInt32Array()
	for i in range(1, 7):
		triangles.append_array([0, i + 1, i])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = triangles
	_octagon = ArrayMesh.new()
	_octagon.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return _octagon
