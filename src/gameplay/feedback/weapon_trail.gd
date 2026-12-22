## Ribbon of light that follows a weapon while an attack is live.
##
## Samples two points on the weapon (base and tip, in the weapon's local space)
## every frame it emits, rounds the path between them with a spline and draws a
## strip that fades out with age and toward the hands.
## Purely visual: it never touches gameplay or collision (skill `game-feel`).
class_name WeaponTrail
extends MeshInstance3D

## Curve points drawn between two samples: a fast swing leaves few samples,
## and straight segments between them read as a polygon.
const SMOOTH_STEPS := 6
## The light the attack's ink colour is lifted toward, and how far.
const GLOW := Color(1.0, 0.82, 0.42)
const GLOW_MIX := 0.85
## The light reads on pale ground only if it is stronger and lasts longer
## than the ink ribbon the attack data was tuned for.
const ALPHA_BOOST := 1.35
const LIFE_STRETCH := 1.6
## Where the bright core sits between the hands (0) and the tip (1).
const CORE := 0.75

## The node the trail follows (the weapon pivot).
@export var source: Node3D
## Point near the hands, in the source's local space.
@export var base_offset := Vector3(0.0, 0.0, -0.6)
## Point at the tip, in the source's local space.
@export var tip_offset := Vector3(0.0, 0.0, -1.8)

var emitting := false
var color := Color(0.12, 0.09, 0.06, 0.85)
var life := 0.15

var _points: Array[Dictionary] = []
var _mesh := ImmediateMesh.new()


func _ready() -> void:
	top_level = true
	global_transform = Transform3D.IDENTITY
	mesh = _mesh
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.vertex_color_use_as_albedo = true
	material_override = material


## Runs the ribbon between two distances from the grip, along the weapon (-Z).
func fit(span: Vector2) -> void:
	base_offset = Vector3(0.0, 0.0, -span.x)
	tip_offset = Vector3(0.0, 0.0, -span.y)


## Starts a trail with the attack's colour and point lifetime.
func start(trail_color: Color, seconds: float) -> void:
	color = trail_color
	life = maxf(seconds * LIFE_STRETCH, 0.02)
	emitting = true


## Stops adding points; the existing ones fade out.
func stop() -> void:
	emitting = false


## Number of live samples, for tests.
func point_count() -> int:
	return _points.size()


func _process(delta: float) -> void:
	for point in _points:
		point.age += delta
	while not _points.is_empty() and _points[0].age >= life:
		_points.pop_front()
	if emitting and source != null:
		var basis := source.global_transform
		_points.append({"base": basis * base_offset, "tip": basis * tip_offset, "age": 0.0})
	_rebuild()


## `samples` rounded with a Catmull-Rom spline, `steps` points per segment.
## Pure, so tests can check it.
static func rounded(samples: PackedVector3Array, steps: int) -> PackedVector3Array:
	var result := PackedVector3Array()
	var last := samples.size() - 1
	for i in last:
		var before := samples[maxi(i - 1, 0)]
		var after := samples[mini(i + 2, last)]
		for step in steps:
			var t := float(step) / steps
			result.append(samples[i].cubic_interpolate(samples[i + 1], before, after, t))
	if last >= 0:
		result.append(samples[last])
	return result


func _rebuild() -> void:
	_mesh.clear_surfaces()
	if _points.size() < 2:
		return
	var bases := PackedVector3Array()
	var tips := PackedVector3Array()
	for point in _points:
		bases.append(point.base)
		tips.append(point.tip)
	bases = rounded(bases, SMOOTH_STEPS)
	tips = rounded(tips, SMOOTH_STEPS)
	var glow := color.lerp(GLOW, GLOW_MIX)
	var core := glow.lerp(Color.WHITE, 0.6)
	# Two strips: clear at the hands up to a white core, then gold to the edge.
	for band in [[0.0, CORE, 0.0, 1.0, glow, core], [CORE, 1.0, 1.0, 0.55, core, glow]]:
		_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in tips.size():
			# Age of this curve point, between the two samples it lies between.
			var at := float(i) / SMOOTH_STEPS
			var from := mini(int(at), _points.size() - 1)
			var to := mini(from + 1, _points.size() - 1)
			var age := lerpf(_points[from].age, _points[to].age, at - from)
			var fade := 1.0 - clampf(age / life, 0.0, 1.0)
			var alpha := minf(color.a * ALPHA_BOOST, 1.0) * fade * sqrt(fade)
			var inner: Color = band[4]
			var outer: Color = band[5]
			inner.a = alpha * band[2]
			outer.a = alpha * band[3]
			_mesh.surface_set_color(inner)
			_mesh.surface_add_vertex(bases[i].lerp(tips[i], band[0]))
			_mesh.surface_set_color(outer)
			_mesh.surface_add_vertex(bases[i].lerp(tips[i], band[1]))
		_mesh.surface_end()
