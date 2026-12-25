## The mark a sling ball leaves on a creature (armi-oggetti-valuta.md, 7).
##
## Clay stains the body and drops smears on the ground as the creature walks,
## so Wren can follow it. Colour stains the body and shows the creature on the
## minimap, on the notebook map and with a sign over it. A new hit with the
## same kind starts the time again. Child of the marked node: it goes with it.
class_name CreatureMark
extends Node3D

const GROUP := &"creature_mark"
const STAIN_SHADER := preload("res://src/shaders/pigment_stain.gdshader")
const STAIN_LIVING_SHADER := preload("res://src/shaders/pigment_stain_living.gdshader")
const SMEAR_SHADER := preload("res://src/shaders/pigment_smear.gdshader")
## Metres walked between two smears.
const SMEAR_STEP := 1.6
const SMEAR_SIZE := 0.95
## Most smears kept on the ground by one mark.
const MAX_SMEARS := 90
## Seconds the stain and the smears take to fade at the end.
const FADE_TIME := 4.0
## World layer, for the ground under the smears.
const GROUND_MASK := 1

var ammo: SlingAmmoData
var time_left := 0.0

var _stain: ShaderMaterial
## Where the ball hit, in the space of the creature's visual.
var _spot := Vector3.ZERO
## The side of the body that was hit, in the same space.
var _side := Vector3.BACK
var _visual: Node3D
var _smears: Array[MeshInstance3D] = []
var _last_smear := Vector3.INF


## Marks `target` where the ball struck, flying along `flight`. Returns the
## mark, new or renewed.
static func apply(
	target: Node3D, kind: SlingAmmoData, hit_point: Vector3, flight := Vector3.ZERO
) -> CreatureMark:
	var mark := find(target, kind.id)
	if mark == null:
		mark = CreatureMark.new()
		mark.ammo = kind
		target.add_child(mark)
		Sfx.play_at(target, hit_point, "res://audio/sfx/sfx_combat_mark_%02d.wav")
	mark.time_left = kind.mark_time
	mark._place_stain(hit_point, flight)
	return mark


## The mark of kind `ammo_id` on `target`, or null.
static func find(target: Node, ammo_id: StringName) -> CreatureMark:
	for child in target.get_children():
		var mark := child as CreatureMark
		if mark != null and mark.ammo.id == ammo_id and not mark.is_queued_for_deletion():
			return mark
	return null


## Marks that the maps and the HUD show.
static func on_map(tree: SceneTree) -> Array[CreatureMark]:
	var out: Array[CreatureMark] = []
	for node in tree.get_nodes_in_group(GROUP):
		var mark := node as CreatureMark
		if mark != null and mark.ammo.shows_on_map and not mark.is_queued_for_deletion():
			out.append(mark)
	return out


## Where the creature is now, at the height of its lock-on point.
func point() -> Vector3:
	var body := get_parent()
	if body.has_method(&"get_lock_on_point"):
		return body.call(&"get_lock_on_point")
	return global_position + Vector3.UP


## Smears on the ground now. For tests.
func smear_count() -> int:
	return _smears.size()


func _ready() -> void:
	add_to_group(GROUP)
	_visual = get_parent().get_node_or_null(^"Visual") as Node3D
	if _visual == null:
		_visual = get_parent() as Node3D
	_stain = ShaderMaterial.new()
	_stain.shader = STAIN_SHADER
	var creature := get_parent() as Creature
	if creature != null and creature.living != null:
		creature.living.dress(_stain, STAIN_LIVING_SHADER)
	_stain.set_shader_parameter(&"colour", ammo.colour)
	_stain.set_shader_parameter(&"seed", float(hash(ammo.id) % 64))
	for node in _visual.find_children("*", "MeshInstance3D", true, false):
		_lay_stain(node as MeshInstance3D)


func _exit_tree() -> void:
	for smear in _smears:
		if is_instance_valid(smear):
			smear.queue_free()
	_smears.clear()
	if is_instance_valid(_visual):
		for node in _visual.find_children("*", "MeshInstance3D", true, false):
			_lift_stain(node as MeshInstance3D)


func _physics_process(delta: float) -> void:
	time_left -= delta
	if time_left <= 0.0:
		queue_free()
		return
	var strength := clampf(time_left / FADE_TIME, 0.0, 1.0)
	_stain.set_shader_parameter(&"centre", _visual.to_global(_spot))
	_stain.set_shader_parameter(&"side", (_visual.global_basis * _side).normalized())
	_stain.set_shader_parameter(&"strength", strength)
	if time_left < FADE_TIME:
		for smear in _smears:
			(smear.material_override as ShaderMaterial).set_shader_parameter(&"strength", strength)
	if ammo.leaves_trail:
		_drop_smears()


## The ball bursts on the side it came from: the splash is thrown on the skin
## along the flight, so it lands on the model whatever the hurtbox's shape.
func _place_stain(hit_point: Vector3, flight: Vector3) -> void:
	var side := -flight
	if side.is_zero_approx():
		side = hit_point - _visual.global_position
		side.y = 0.0
	if side.is_zero_approx():
		side = Vector3.BACK
	_spot = _visual.to_local(hit_point)
	_side = (_visual.global_basis.inverse() * side).normalized()


## The stain is one more pass over whatever overlay the mesh already has.
func _lay_stain(mesh: MeshInstance3D) -> void:
	var top := mesh.material_overlay
	if top == null:
		mesh.material_overlay = _stain
		return
	while top.next_pass != null and top != _stain:
		top = top.next_pass
	if top != _stain:
		top.next_pass = _stain


func _lift_stain(mesh: MeshInstance3D) -> void:
	if mesh.material_overlay == _stain:
		mesh.material_overlay = _stain.next_pass
		return
	var top := mesh.material_overlay
	while top != null:
		if top.next_pass == _stain:
			top.next_pass = _stain.next_pass
			return
		top = top.next_pass


func _drop_smears() -> void:
	var here := global_position
	if _last_smear == Vector3.INF:
		_last_smear = here
	var step := here - _last_smear
	step.y = 0.0
	if step.length() < SMEAR_STEP:
		return
	_last_smear = here
	var query := PhysicsRayQueryParameters3D.create(
		here + Vector3.UP * 0.6, here + Vector3.DOWN * 1.5, GROUND_MASK
	)
	var body := get_parent() as CollisionObject3D
	if body != null:
		query.exclude = [body.get_rid()]
	var ground := get_world_3d().direct_space_state.intersect_ray(query)
	if not ground.is_empty():
		_add_smear(ground["position"], ground["normal"], step.normalized())


func _add_smear(at: Vector3, normal: Vector3, along: Vector3) -> void:
	var smear := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE * SMEAR_SIZE
	smear.mesh = plane
	smear.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := ShaderMaterial.new()
	material.shader = SMEAR_SHADER
	material.set_shader_parameter(&"colour", ammo.colour)
	material.set_shader_parameter(&"seed", fposmod(at.x * 7.3 + at.z * 3.1, 64.0))
	smear.material_override = material
	get_parent().get_parent().add_child(smear)
	var side := along.cross(normal).normalized()
	var forward := normal.cross(side).normalized()
	smear.global_transform = Transform3D(Basis(side, normal, -forward), at + normal * 0.025)
	_smears.append(smear)
	if _smears.size() > MAX_SMEARS:
		_smears.pop_front().queue_free()
