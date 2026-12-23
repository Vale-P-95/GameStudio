## The bough the sasabonsam sits on (design/mechanics/incontro-sasabonsam.md): it bends under
## him, wears out with every move of his weight, opens at the trunk and at last snaps.
##
## His own weight never breaks it: the last part is Wren's, with stones on the bough or blows on
## the feet he hangs down. The node stands where the bough leaves the bark, X towards the tip.
class_name SasabonsamBough
extends Node3D

## A piece of its strength went; `share` is what is left, 1 to 0.
signal worn(share: float)
signal broken
## The broken piece reached the ground at `point`.
signal landed(point: Vector3)

const WHOLE := {
	"model": "tree_cedar_bough",
	"atlas": "cedar",
	"lod_ends": [30.0, 90.0],
	"visible_to": 320.0,
}
const STUB := "tree_cedar_bough_stub"
const PIECE := "tree_cedar_bough_snapped"
## The lower side of the break (BREAK in tools/blender/trees/make_bough.py), where the last
## fibres hold: the piece turns around it, so the wood opens on the upper side.
const HINGE := Vector3(1.28, -0.4, 0.17)
const BREAK := Vector3(1.28, 0.0, 0.17)
const RADIUS := 0.42
## Middle and length of the piece that falls, along X.
const PIECE_MIDDLE := 3.7
const PIECE_LENGTH := 4.8
const LAYER_WORLD := 1
const LAYER_HURTBOX := 16
const SOUND := "res://audio/sfx/sfx_sasabonsam_bough_%s_%02d.wav"
const PALE_WOOD := Color(0.86, 0.68, 0.44)
const DARK_BARK := Color(0.22, 0.15, 0.11)

@export var strength: float = 100.0
## What a move of his can wear it down to, and no further.
@export var own_weight_floor: float = 25.0
## Strength a thrown stone takes from it.
@export var stone_wear: float = 10.0
## Share of strength under which the break shows.
@export var opens_at: float = 0.6
## Degrees the piece hangs lower just before it snaps.
@export var last_droop: float = 6.5
## Seconds from the crack to the piece coming off, as in the Fall clip.
@export var tear_time: float = 0.16
@export var piece_mass: float = 280.0

## Who sits on it: he gets up among the wood of his own bough, and is not thrown by it.
var sitter: PhysicsBody3D
## Metres from the bark to his seat.
var seat_from_bark := 2.6
## While true a blow leaves it hanging by a thread: he is climbing onto it.
var holding := false
var left := -1.0

var _whole: Node3D
var _halves: Node3D
var _hinge: Node3D
var _hurtbox: Hurtbox
var _sag := 0.0
var _droop := 0.0
var _tearing := -1.0
var _splinters: GPUParticles3D
var _crumbs: GPUParticles3D
var _players: Dictionary[StringName, AudioStreamPlayer3D] = {}


func _ready() -> void:
	if left < 0.0:
		left = strength
	_build_wood()
	_build_hurtbox()
	_splinters = _burst(Vector3(0.05, 0.46, 0.03), PALE_WOOD, 64, 4.2)
	_splinters.position = BREAK
	_crumbs = _burst(Vector3(0.06, 0.09, 0.03), DARK_BARK, 44, 0.9)
	_crumbs.position = Vector3(seat_from_bark, -RADIUS, 0.0)
	(_crumbs.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(
		2.0, 0.1, 0.3
	)
	for sound: StringName in [&"creak", &"snap", &"thud"]:
		_players[sound] = _player(sound)


func _process(delta: float) -> void:
	if _tearing >= 0.0:
		_tear(delta)
		return
	if is_broken():
		return
	var open := 1.0 - clampf(share() / opens_at, 0.0, 1.0)
	_droop = move_toward(_droop, deg_to_rad(last_droop) * open, delta * 0.6)
	var turn := atan2(_sag, seat_from_bark)
	if _hinge == null:
		_whole.rotation.z = turn
		return
	# Once open, the trunk side hardly moves: the piece takes the bend.
	_halves.rotation.z = turn * 0.3
	_hinge.rotation.z = turn * 0.7 - _droop


## Metres his seat goes up from its rest (negative: down). Set every frame by his weight.
func bend(sag: float) -> void:
	_sag = sag


## Metres the seat has sunk because the wood is open.
func sink() -> float:
	return sin(_droop) * (seat_from_bark - HINGE.x)


func share() -> float:
	return left / strength


func is_broken() -> bool:
	return left <= 0.0


## His own moves tire it, down to `own_weight_floor`.
func bear(amount: float) -> void:
	if is_broken():
		return
	_lose(amount, minf(own_weight_floor, left))


## Wren's blows, which can break it.
func strike(amount: float) -> void:
	if not is_broken():
		_lose(amount, 1.0 if holding else 0.0)


## Hurtbox interface: stones thrown at the wood.
func can_be_hit() -> bool:
	return not is_broken()


func apply_damage(info: DamageInfo) -> float:
	strike(stone_wear * (2.0 if info.heavy else 1.0))
	return 0.0


func _lose(amount: float, floor_at: float) -> void:
	var before := left
	left = maxf(left - amount, floor_at)
	if left >= before:
		return
	_crumbs.restart()
	if is_broken():
		_snap()
		return
	_play(&"creak")
	if share() <= opens_at:
		_open()
		_splinters.amount_ratio = 0.3
		_splinters.restart()
	worn.emit(share())


## From here on the bough is two pieces that still fit into each other.
func _open() -> void:
	if _halves != null:
		return
	_whole.visible = false
	_halves = Node3D.new()
	add_child(_halves)
	_halves.add_child(_wood(STUB))
	_hinge = Node3D.new()
	_hinge.position = HINGE
	_halves.add_child(_hinge)
	var piece := _wood(PIECE)
	piece.position = -HINGE
	_hinge.add_child(piece)


func _snap() -> void:
	_open()
	_tearing = 0.0
	_hurtbox.set_deferred(&"monitorable", false)
	_splinters.amount_ratio = 1.0
	_splinters.restart()
	_play(&"snap")
	worn.emit(0.0)
	broken.emit()


## The last fibres hold for a moment while the piece starts to turn, then it comes off.
func _tear(delta: float) -> void:
	_tearing += delta
	var share_torn := clampf(_tearing / tear_time, 0.0, 1.0)
	_hinge.rotation.z = -_droop - deg_to_rad(5.0) * share_torn * share_torn
	if _tearing < tear_time:
		return
	_tearing = -1.0
	_drop()


func _drop() -> void:
	var body := RigidBody3D.new()
	body.name = "FallenPiece"
	body.mass = piece_mass
	body.collision_layer = 0
	body.collision_mask = LAYER_WORLD
	body.angular_damp = 0.6
	body.contact_monitor = true
	body.max_contacts_reported = 2
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.33
	capsule.height = PIECE_LENGTH
	var shape := CollisionShape3D.new()
	shape.shape = capsule
	shape.rotation.z = PI * 0.5
	shape.position = Vector3(PIECE_MIDDLE, 0.05, 0.0) - HINGE
	body.add_child(shape)
	var at := _hinge.global_transform
	add_child(body)
	body.top_level = true
	if sitter != null:
		body.add_collision_exception_with(sitter)
		sitter.add_collision_exception_with(body)
	body.global_transform = at
	var wood := _hinge.get_child(0) as Node3D
	wood.reparent(body, false)
	_hinge.queue_free()
	_hinge = null
	body.reset_physics_interpolation()
	# The speed the hinge had, and a push away from the side he falls to.
	body.angular_velocity = -global_basis.z.normalized() * 1.1
	body.linear_velocity = global_basis.z.normalized() * 0.7
	body.body_entered.connect(_on_piece_landed.bind(body), CONNECT_ONE_SHOT)


func _on_piece_landed(_ground: Node, body: RigidBody3D) -> void:
	var point := body.to_global(Vector3(PIECE_MIDDLE, 0.0, 0.0) - HINGE)
	_players[&"thud"].global_position = point
	_play(&"thud")
	Feedback.emit(Feedback.Tier.MEDIUM, point, Feedback.DUST, 0.0)
	landed.emit(point)
	# It lies where it stopped, and Wren walks around it.
	await get_tree().create_timer(3.5).timeout
	if is_instance_valid(body):
		body.freeze = true
		body.collision_layer = LAYER_WORLD


func _build_wood() -> void:
	_whole = _wood(WHOLE["model"])
	add_child(_whole)


func _wood(model: String) -> Node3D:
	var spec := WHOLE.duplicate()
	spec["model"] = model
	return TreeLibrary.build(spec, Transform3D.IDENTITY)


## The wood that stones can break: from the trunk to under his feet.
func _build_hurtbox() -> void:
	_hurtbox = Hurtbox.new()
	_hurtbox.name = "BoughHurtbox"
	_hurtbox.collision_layer = LAYER_HURTBOX
	_hurtbox.collision_mask = 0
	_hurtbox.damageable = self
	_hurtbox.receiver = self
	var box := BoxShape3D.new()
	box.size = Vector3(2.6, 1.1, 1.1)
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = Vector3(1.5, -0.1, 0.0)
	_hurtbox.add_child(shape)
	add_child(_hurtbox)


## Chips of wood thrown once: long ones from the break, crumbs of bark from under him.
func _burst(chip: Vector3, color: Color, amount: int, speed: float) -> GPUParticles3D:
	var out := GPUParticles3D.new()
	out.emitting = false
	out.one_shot = true
	out.amount = amount
	out.lifetime = 2.2
	out.explosiveness = 0.92
	out.visibility_aabb = AABB(Vector3(-5.0, -13.0, -5.0), Vector3(10.0, 16.0, 10.0))
	var way := ParticleProcessMaterial.new()
	way.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	way.emission_box_extents = Vector3(0.2, 0.25, 0.25)
	way.direction = Vector3.UP
	way.spread = 110.0
	way.initial_velocity_min = speed * 0.25
	way.initial_velocity_max = speed
	way.gravity = Vector3(0.0, -9.8, 0.0)
	way.damping_min = 0.2
	way.damping_max = 1.4
	way.angle_min = -180.0
	way.angle_max = 180.0
	way.angular_velocity_min = -420.0
	way.angular_velocity_max = 420.0
	way.particle_flag_rotate_y = false
	way.scale_min = 0.3
	way.scale_max = 1.35
	way.color = color
	out.process_material = way
	var mesh := PrismMesh.new()
	mesh.size = chip
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.roughness = 1.0
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.material = paint
	out.draw_pass_1 = mesh
	add_child(out)
	return out


func _player(sound: StringName) -> AudioStreamPlayer3D:
	var out := AudioStreamPlayer3D.new()
	out.bus = &"SFX"
	out.unit_size = 12.0
	out.max_distance = 80.0
	out.position = BREAK
	var takes := AudioStreamRandomizer.new()
	takes.random_pitch = 1.05
	var n := 1
	while ResourceLoader.exists(SOUND % [sound, n]):
		takes.add_stream(-1, load(SOUND % [sound, n]))
		n += 1
	out.stream = takes if n > 1 else null
	add_child(out)
	return out


func _play(sound: StringName) -> void:
	if _players[sound].stream != null:
		_players[sound].play()
