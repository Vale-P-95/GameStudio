## A ground danger laid by one of Ḫumbaba's area moves
## (design/mechanics/incontri-cedar-deep.md section 6, "Mosse"): the red ring
## of the stomp and of the root grasp, the cone of the flood voice, the
## burning root of the word of fire and the grey cloud of the death breath.
##
## It shows red for `warn_time` (no harm), then hurts Wren for `live_time`:
## once, or again every `rehit_interval` seconds while she stays inside.
## Full cover (group `cedar_cover`) between the source and Wren stops a cone.
class_name HumbabaHazard
extends Node3D

## Emitted each time the hazard hurts Wren.
signal struck(info: DamageInfo)

enum Shape { DISC, STRIP, CONE }

const COVER_GROUP := &"cedar_cover"
const WARN_COLOR := Color(0.6, 0.02, 0.06, 0.35)
const LIVE_COLOR := Color(0.85, 0.12, 0.04, 0.55)

@export var shape := Shape.DISC
## Disc radius, strip length or cone reach, in metres.
@export var size: float = 2.5
## Strip width in metres.
@export var width: float = 2.5
## Full cone angle in degrees.
@export var cone_angle: float = 60.0
@export var warn_time: float = 0.9
@export var live_time: float = 0.5
## Seconds between hits while Wren stays inside; 0 hits only once.
@export var rehit_interval: float = 0.0
## Metres per second the hazard drifts (the breath goes with the wind).
@export var drift := Vector3.ZERO

var attack: AttackData
var source: Node3D
var _age := 0.0
var _next_hit := 0.0
var _hit_once := false
var _material: StandardMaterial3D


## Creates a hazard for `attack` at `where`, facing `forward` (flat).
static func create(
	hazard_shape: Shape, from_attack: AttackData, by: Node3D, where: Vector3, forward: Vector3
) -> HumbabaHazard:
	var hazard := HumbabaHazard.new()
	hazard.shape = hazard_shape
	hazard.attack = from_attack
	hazard.source = by
	hazard.position = where
	var flat := Vector3(forward.x, 0.0, forward.z)
	if flat.length() > 0.01:
		hazard.basis = Basis.looking_at(flat.normalized(), Vector3.UP)
	return hazard


func _ready() -> void:
	_build_mesh()


func _physics_process(delta: float) -> void:
	_age += delta
	global_position += drift * delta
	if _age >= warn_time + live_time:
		queue_free()
		return
	if _age < warn_time:
		return
	_material.albedo_color = LIVE_COLOR
	if _hit_once and rehit_interval <= 0.0:
		return
	if _age < _next_hit:
		return
	for node in get_tree().get_nodes_in_group(&"player"):
		var player := node as Node3D
		if player != null and covers(player.global_position) and not _is_covered(player):
			_strike(player)


## True if `point` lies inside the shape (heights ignored).
func covers(point: Vector3) -> bool:
	var local := global_transform.affine_inverse() * point
	return HumbabaHazard.shape_covers(shape, Vector2(local.x, -local.z), size, width, cone_angle)


## Pure shape test on the flat plane: `local` has +y forward.
static func shape_covers(
	which: Shape, local: Vector2, reach: float, strip_width: float, angle: float
) -> bool:
	match which:
		Shape.DISC:
			return local.length() <= reach
		Shape.STRIP:
			return local.y >= 0.0 and local.y <= reach and absf(local.x) <= strip_width * 0.5
		Shape.CONE:
			if local.length() > reach or local.y <= 0.0:
				return false
			return rad_to_deg(absf(atan2(local.x, local.y))) <= angle * 0.5
	return false


func _is_covered(player: Node3D) -> bool:
	if shape != Shape.CONE:
		return false
	var space := get_world_3d().direct_space_state
	var from := global_position + Vector3.UP * 2.0
	var to := player.global_position + Vector3.UP * 1.0
	var query := PhysicsRayQueryParameters3D.create(from, to)
	query.collide_with_areas = false
	if source != null and source is CollisionObject3D:
		query.exclude = [(source as CollisionObject3D).get_rid()]
	var hit := space.intersect_ray(query)
	return not hit.is_empty() and (hit.collider as Node).is_in_group(COVER_GROUP)


func _strike(player: Node3D) -> void:
	_hit_once = true
	_next_hit = _age + rehit_interval if rehit_interval > 0.0 else INF
	if attack == null:
		return
	var hurtbox := player.get_node_or_null("Hurtbox") as Hurtbox
	if hurtbox == null:
		return
	var info := DamageInfo.from_attack(attack, source, player)
	var dir := player.global_position - global_position
	if shape == Shape.STRIP or dir.length() < 0.1:
		dir = -global_basis.z
	dir.y = 0.0
	info.direction = dir.normalized()
	if hurtbox.receive_hit(info):
		struck.emit(info)


func _build_mesh() -> void:
	_material = StandardMaterial3D.new()
	_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	_material.albedo_color = WARN_COLOR
	var mesh := MeshInstance3D.new()
	mesh.material_override = _material
	mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh.position.y = 0.06
	match shape:
		Shape.DISC:
			var disc := CylinderMesh.new()
			disc.top_radius = size
			disc.bottom_radius = size
			disc.height = 0.04
			mesh.mesh = disc
		Shape.STRIP:
			var strip := BoxMesh.new()
			strip.size = Vector3(width, 0.04, size)
			mesh.mesh = strip
			mesh.position.z = -size * 0.5
		Shape.CONE:
			mesh.mesh = _fan_mesh()
	add_child(mesh)


func _fan_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := 16
	var half := deg_to_rad(cone_angle * 0.5)
	for i in steps:
		var a0 := -half + 2.0 * half * i / steps
		var a1 := -half + 2.0 * half * (i + 1) / steps
		st.add_vertex(Vector3.ZERO)
		st.add_vertex(Vector3(sin(a0), 0.0, -cos(a0)) * size)
		st.add_vertex(Vector3(sin(a1), 0.0, -cos(a1)) * size)
	return st.commit()
