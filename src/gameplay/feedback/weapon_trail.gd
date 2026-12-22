## Ribbon that follows a weapon while an attack is live (piano del moveset, PR C).
##
## Samples two points on the weapon (base and tip, in the weapon's local space)
## every frame it emits, and draws them as a strip that fades out with age.
## Purely visual: it never touches gameplay or collision (skill `game-feel`).
class_name WeaponTrail
extends MeshInstance3D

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
	life = maxf(seconds, 0.02)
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


func _rebuild() -> void:
	_mesh.clear_surfaces()
	if _points.size() < 2:
		return
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for point in _points:
		var fade := 1.0 - clampf(point.age / life, 0.0, 1.0)
		var c := Color(color.r, color.g, color.b, color.a * fade * fade)
		_mesh.surface_set_color(c)
		_mesh.surface_add_vertex(point.base)
		_mesh.surface_set_color(c)
		_mesh.surface_add_vertex(point.tip)
	_mesh.surface_end()
