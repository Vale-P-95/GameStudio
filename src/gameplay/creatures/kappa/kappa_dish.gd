## The water in the kappa's dish. The model carries an empty bowl
## (tools/creature_pipeline/blender/conca.py); this node lays the water in it,
## lets it slosh with the head and pours it out. The player reads the kappa's
## strength here: full, half (tipped by a heavy blow) or empty (it bowed).
## Design: design/mechanics/incontri-e-bestiario.md, tale actions of the kappa.
class_name KappaDish
extends Node3D

## Emitted when the last drop is gone.
signal emptied

const WATER := preload("res://src/shaders/kappa_dish_water.gdshader")
const SEGMENTS := 48
## Shape of the bowl's wall and its rim above the centre, as built by conca.py.
const WALL_POWER := 2.4
const RIM_HEIGHT := 0.008
const RIM_SHARE := 1.04

@export var bone: StringName = &"head"
@export_group("Bowl, in the model's rest pose")
@export var centre := Vector3(0.0013, 0.9687, 0.5835)
@export var up := Vector3(-0.0134, 0.8662, 0.4995)
@export var radii := Vector2(0.175, 0.143)
@export var depth: float = 0.055
@export_group("Pouring")
## Water left after a heavy blow tips the dish.
@export_range(0.0, 1.0) var tipped_level: float = 0.45
## Seconds to pour a full dish.
@export var pour_time: float = 0.8
## The bow pours only once the dish leans this far from upright, degrees.
@export var pour_lean: float = 58.0
## It pours anyway after this many seconds, if the bow never leans that far.
@export var longest_wait: float = 3.0
@export_group("Slosh")
@export var stiffness: float = 90.0
@export var damping: float = 5.0
## Largest lean of the surface, radians.
@export var max_lean: float = 0.09

## Water in the dish: 1 full, 0 empty.
var level := 1.0

var _target := 1.0
var _waits_for_lean := false
var _waited := 0.0
var _lean := Vector2.ZERO
var _lean_speed := Vector2.ZERO
var _last_position := Vector3.ZERO
var _last_velocity := Vector3.ZERO
var _bowl: Node3D
var _surface: MeshInstance3D
var _material: ShaderMaterial
var _drops: GPUParticles3D


func _ready() -> void:
	var kappa := get_parent() as Kappa
	var skeleton := _find_skeleton(kappa)
	if skeleton == null or skeleton.find_bone(bone) < 0:
		push_warning("KappaDish: the model has no bone '%s'" % bone)
		set_process(false)
		return
	_build(skeleton)
	kappa.dish_tipped.connect(func() -> void: pour_to(tipped_level))
	kappa.bowed_back.connect(_pour_with_the_bow)
	if not kappa.is_node_ready():
		await kappa.ready
	kappa.resolve.yielded.connect(_pour_with_the_bow)


## Pours the water down to `amount` (0 = empty), starting now.
func pour_to(amount: float) -> void:
	_target = minf(_target, clampf(amount, 0.0, 1.0))
	_waits_for_lean = false


## Fills the dish again at once.
func refill() -> void:
	level = 1.0
	_target = 1.0
	_waits_for_lean = false
	_apply()


## Radius of the water and its height from the centre of the bowl, for a level.
## x: share of the bowl's radius, y: metres along the bowl's axis.
static func surface_at(amount: float, bowl_depth: float) -> Vector2:
	var height := lerpf(-bowl_depth, 0.002, amount)
	var share := (height + bowl_depth) / (bowl_depth + RIM_HEIGHT)
	return Vector2(RIM_SHARE * pow(maxf(share, 0.0), 1.0 / WALL_POWER), height)


func _pour_with_the_bow() -> void:
	if _target <= 0.0:
		return
	_target = 0.0
	_waits_for_lean = true
	_waited = 0.0


func _process(delta: float) -> void:
	var axis := _bowl.global_basis.y.normalized()
	if _waits_for_lean:
		_waited += delta
		var lean := rad_to_deg(axis.angle_to(Vector3.UP))
		_waits_for_lean = lean < pour_lean and _waited < longest_wait
	var pouring := level > _target and not _waits_for_lean
	if pouring:
		level = move_toward(level, _target, delta / pour_time)
		if level <= 0.0:
			emptied.emit()
	_slosh(delta)
	_apply()
	_drops.emitting = pouring
	if pouring:
		_place_drops(axis)


## A damped spring pushed by the acceleration of the head.
func _slosh(delta: float) -> void:
	var velocity := (_bowl.global_position - _last_position) / maxf(delta, 0.001)
	var push := (velocity - _last_velocity) / maxf(delta, 0.001)
	_last_position = _bowl.global_position
	_last_velocity = velocity
	if push.length() > 200.0:  # Placed or teleported.
		push = Vector3.ZERO
	var local := _bowl.global_basis.orthonormalized().inverse() * push
	var step := minf(delta, 0.033)
	_lean_speed += (Vector2(local.x, local.z) * 0.9 - _lean * stiffness) * step
	_lean_speed *= exp(-damping * step)
	_lean = (_lean + _lean_speed * step).limit_length(max_lean)


func _apply() -> void:
	_surface.visible = level > 0.02
	var at := surface_at(level, depth)
	_surface.position = Vector3(0.0, at.y, 0.0)
	_surface.basis = (
		Basis(Vector3.BACK, _lean.x)
		* Basis(Vector3.LEFT, _lean.y)
		* Basis.from_scale(Vector3(radii.x * at.x, 1.0, radii.y * at.x))
	)
	_material.set_shader_parameter(&"level", level)
	_material.set_shader_parameter(&"agitation", clampf(_lean.length() / max_lean, 0.0, 1.0))


## The water leaves from the lowest point of the rim.
func _place_drops(axis: Vector3) -> void:
	var down := Vector3.DOWN - axis * Vector3.DOWN.dot(axis)
	if down.length() < 0.05:
		down = _bowl.global_basis.z
	var local := (_bowl.global_basis.inverse() * down).normalized()
	_drops.position = Vector3(local.x * radii.x, RIM_HEIGHT * 2.0, local.z * radii.y)
	var out := (down.normalized() * 0.8 + axis * 0.5).normalized()
	(_drops.process_material as ParticleProcessMaterial).direction = out


func _build(skeleton: Skeleton3D) -> void:
	var attachment := BoneAttachment3D.new()
	attachment.bone_name = bone
	skeleton.add_child(attachment)
	var y := up.normalized()
	var x := y.cross(Vector3.BACK).normalized()
	var frame := Transform3D(Basis(x, y, x.cross(y)), centre)
	_bowl = Node3D.new()
	_bowl.name = "Dish"
	var rest := skeleton.get_bone_global_rest(skeleton.find_bone(bone))
	_bowl.transform = rest.affine_inverse() * frame
	attachment.add_child(_bowl)
	_material = ShaderMaterial.new()
	_material.shader = WATER
	_surface = MeshInstance3D.new()
	_surface.name = "Water"
	_surface.mesh = _disc()
	_surface.material_override = _material
	_surface.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_bowl.add_child(_surface)
	_drops = _make_drops()
	_bowl.add_child(_drops)
	_last_position = _bowl.global_position
	_apply()


## Flat disc of radius 1, facing +Y.
func _disc() -> ArrayMesh:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in SEGMENTS:
		for turn: float in [-1.0, i, i + 1.0]:
			var angle := TAU * turn / SEGMENTS
			var p := Vector2.ZERO if turn < 0.0 else Vector2(cos(angle), sin(angle))
			tool.set_uv(p * 0.5 + Vector2(0.5, 0.5))
			tool.set_normal(Vector3.UP)
			tool.add_vertex(Vector3(p.x, 0.0, p.y))
	tool.generate_tangents()
	return tool.commit()


func _make_drops() -> GPUParticles3D:
	var drops := GPUParticles3D.new()
	drops.name = "Drops"
	drops.amount = 420
	drops.lifetime = 0.6
	drops.emitting = false
	drops.local_coords = false
	drops.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(0.05, 0.006, 0.05)
	process.spread = 12.0
	process.initial_velocity_min = 0.3
	process.initial_velocity_max = 1.2
	process.gravity = Vector3(0.0, -9.8, 0.0)
	process.scale_min = 0.35
	process.scale_max = 1.6
	drops.process_material = process
	var drop := SphereMesh.new()
	drop.radius = 0.0045
	drop.height = 0.05
	drop.radial_segments = 6
	drop.rings = 4
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(0.62, 0.88, 0.93, 0.6)
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.roughness = 0.08
	drop.material = look
	drops.draw_pass_1 = drop
	return drops


func _find_skeleton(kappa: Kappa) -> Skeleton3D:
	if kappa == null:
		return null
	var found := kappa.find_children("*", "Skeleton3D", true, false)
	return found[0] as Skeleton3D if not found.is_empty() else null
