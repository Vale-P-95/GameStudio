## The treadwheel crane on the quay, moved by Wren and by nothing else. Walking inside the wheel
## winds the rope on its axle and lifts the load; walking the other way lowers it. Pushing the pole
## at the back turns the whole house on its pivot, from over the shore to over the planks where the
## load is put down. A low load cannot swing into the quay: it has to be lifted first.
##
## The model comes from tools/blender/narrows_porto/gru_ruota.py, which prints the pivots below.
## In the house the boom points to +z, the pole to -z and the way into the wheel is from -x.
class_name HarbourCrane
extends FinishedCorner

signal landed(on_quay: bool)

const LAYER_WORLD := 1
const PARTS_OF_HOUSE: Array[String] = ["GruCasa", "GruArdesie"]
const WHEEL := "GruRuota"
const SHEAVE := "GruPuleggia"
const LOAD := "GruCarico"
const ROPE_MATERIAL := "res://assets/art/environments/narrows_porto/corda.tres"
const ROPE_RADIUS := 0.019
## Metres of rope for one repeat of its texture.
const ROPE_REPEAT := 0.12
const ROPE_TINT := Color(0.6, 0.44, 0.25)
## Room of the wheel where she counts as walking in it: half its width, half its length, height (m).
const INSIDE := Vector3(0.52, 1.6, 1.4)
## Half the width of her body plus a finger (m).
const BODY := 0.37
## Radius of the basket, and how far the quay reaches from the pivot toward the sea (m).
const BASKET := 0.52

@export_group("Pivots")
## Middle of the wheel, and of the sheave at the tip, from the pivot of the house (m).
@export var axle := Vector3(-0.45, 2.5, 0.0)
@export var sheave := Vector3(0.35, 5.46, 6.5)
## Radii: where she treads, where the rope lies on the axle and on the sheave (m).
@export var tread := 2.0
@export var drum := 0.189
@export var groove := 0.169
## From the end of the rope to the bottom of the basket (m).
@export var load_height := 1.6
## The pole, from the house to the hand (m).
@export var pole_from := Vector3(0.35, 0.6, -1.4)
@export var pole_to := Vector3(0.35, -0.34, -3.62)
@export_group("Working")
## Height of the quay and of the sand where boats are left dry at low tide, in the world (m).
@export var quay := 3.5
@export var sand := 0.0
## How far the house turns, from over the shore to over the planks (degrees).
@export var turn_most := 68.0
## Rope left out with the load all the way up (m).
@export var shortest := 1.1
## Rope out at the start (m).
@export var rope_out := 4.2
## How high over the quay the load must hang to pass its edge (m).
@export var passes_over := 0.25
@export_group("Feel")
## Fastest she walks in the wheel (m/s): it weighs almost a ton.
@export var tread_speed := 2.8
## How far ahead of the lowest point she stays while it turns (m): her weight is what turns it.
@export var lean := 0.42
## How fast the pole goes when pushed (m/s), and how long it takes to get there and to stop (s).
@export var push_speed := 1.1
@export var push_time := 0.7
## How fast the empty wheel comes to rest with its way in at the bottom (rad/s).
@export var settle_speed := 0.22
## Damping of the swing of the load (1/s).
@export var swing_damping := 0.35
## The view while she is in the wheel, from the side, and the seconds to get there.
@export var wheel_view: CameraView
@export var look_time := 0.7

## Angle of the house (rad) and of the wheel (rad, positive winding up).
var turn := 0.0
var wound := 0.0
## Rope between sheave and hook (m).
var payout := 0.0
## Nobody to move it when null: found by itself in a level with a player.
var walker: Player

var _house: AnimatableBody3D
var _wheels: Array[Node3D] = []
var _sheaves: Array[Node3D] = []
var _hung: AnimatableBody3D
var _fall: MeshInstance3D
var _lead: MeshInstance3D
var _wheel_speed := 0.0
var _turn_speed := 0.0
var _swing := Vector2.ZERO
var _swing_speed := Vector2.ZERO
var _tip_before := Vector3.INF
var _tip_speed := Vector2.ZERO
var _is_in := false
var _in_time := 0.0
var _was_down := false


func _ready() -> void:
	super()
	payout = rope_out
	_house = AnimatableBody3D.new()
	_house.name = "House"
	_house.sync_to_physics = false
	_house.collision_layer = LAYER_WORLD
	_house.collision_mask = 0
	add_child(_house)
	_hung = AnimatableBody3D.new()
	_hung.name = "Load"
	_hung.sync_to_physics = false
	_hung.collision_layer = LAYER_WORLD
	_hung.collision_mask = 0
	add_child(_hung)
	for prefix: String in ["", FAR, SHADOW + "_"]:
		for title in PARTS_OF_HOUSE:
			_take(prefix + title, _house, Vector3.ZERO)
		_wheels.append(_take(prefix + WHEEL, _house, axle))
		_sheaves.append(_take(prefix + SHEAVE, _house, sheave))
		_take(prefix + LOAD, _hung, Vector3.ZERO)
	_make_solid()
	_make_ropes()
	_place(0.0)


## In a level that has one, the player.
func _find_walker() -> void:
	var level := get_parent() as NarrowsPorto
	if level != null and is_instance_valid(level.player):
		walker = level.player


func _physics_process(delta: float) -> void:
	if walker == null:
		_find_walker()
	var treading := _tread(delta)
	if not treading:
		var home := settle(wound, _wheel_speed, settle_speed, delta)
		_wind(home, delta)
	_push(delta)
	_place(delta)


## Winds the wheel by `angle` as far as the load can go, and gives back what it did.
func _wind(angle: float, delta: float) -> float:
	var before := payout
	payout = clampf(payout - angle * drum, shortest, longest(turn))
	var done := (before - payout) / drum
	wound += done
	_wheel_speed = done / delta if delta > 0.0 else 0.0
	for sheave_drawn in _sheaves:
		sheave_drawn.rotate_x(-(before - payout) / groove)
	var down := payout >= longest(turn) - 0.005
	if down and not _was_down:
		landed.emit(is_over_quay(turn))
	_was_down = down
	return done


## Her steps in the wheel: it turns under her, and she stays a little ahead of its lowest point.
func _tread(delta: float) -> bool:
	if walker == null:
		return false
	var at := _house.global_transform.affine_inverse() * walker.global_position
	var from_axle := at - axle
	var inside := (
		absf(from_axle.x) < INSIDE.x
		and absf(from_axle.z) < INSIDE.y
		and from_axle.y < 0.0
		and walker.state == Player.State.MOVE
		and walker.is_on_floor()
	)
	if inside != _is_in:
		_step_in(inside)
	if not inside:
		return false
	_look(delta)
	# Walking away from the boom (-z) winds the rope: the bottom of the wheel goes to +z.
	var along := _house.global_basis.z
	var pace := walker.velocity.dot(along)
	if absf(pace) > tread_speed:
		walker.velocity -= along * (pace - signf(pace) * tread_speed)
		pace = signf(pace) * tread_speed
	var turned := _wind(-pace / tread * delta, delta)
	var held := -turned * tread
	# What the wheel gave way to, she does not go forward; the rest is a stop she walks up against.
	var rest := clampf(pace / tread_speed, -1.0, 1.0) * lean
	var free := absf(held) > absf(pace) * delta * 0.5
	var shift := -held if free else 0.0
	if free or absf(pace) < 0.1:
		shift += (rest - from_axle.z) * (1.0 - exp(-delta * 3.0))
	var aside := clampf(from_axle.x, -INF, INSIDE.x - BODY) - from_axle.x
	walker.global_position += along * shift + _house.global_basis.x * aside
	return true


func _step_in(inside: bool) -> void:
	_is_in = inside
	_in_time = 0.0
	if walker.camera_rig == null or wheel_view == null:
		return
	var level := get_parent() as NarrowsPorto
	if inside:
		walker.camera_rig.use_view(wheel_view)
	elif level != null:
		walker.camera_rig.use_view(level.view)


## The camera comes round to the open side, where wheel, boom and load are in one picture.
func _look(delta: float) -> void:
	_in_time += delta
	if walker.camera_rig == null or wheel_view == null or _in_time > look_time * 2.0:
		return
	var share := 1.0 - exp(-delta * 3.0 / look_time)
	var yaw := MovementMath.yaw_of(-_house.global_basis.x)
	walker.camera_rig.yaw = lerp_angle(walker.camera_rig.yaw, yaw, share)


## Her push on the pole: she walks into it, and the house comes round as fast as it lets her.
func _push(delta: float) -> void:
	var wanted := 0.0
	if walker != null and not _is_in and walker.state == Player.State.MOVE:
		var way := MovementMath.camera_relative(walker.input.move, walker.camera_yaw)
		var at := _house.global_transform.affine_inverse() * walker.global_position
		var side := pushed_side(at, pole_from, pole_to)
		var sweep := -_house.global_basis.x * side
		if side != 0.0 and way.dot(sweep) > 0.35:
			wanted = side * push_speed / absf(pole_to.z)
	_turn_speed = move_toward(_turn_speed, wanted, push_speed / absf(pole_to.z) / push_time * delta)
	var goal := clampf(turn + _turn_speed * delta, 0.0, deg_to_rad(turn_most))
	if goal != turn and may_turn(turn, goal, _bottom()):
		turn = goal
	else:
		_turn_speed = 0.0


## Which side of the pole `at` leans on, in the house: 1 on the side of +x, -1 of -x, 0 for none.
static func pushed_side(at: Vector3, from: Vector3, to: Vector3) -> float:
	if at.z > from.z - 1.2 or at.z < to.z - 0.3 or at.y > 0.2:
		return 0.0
	var gap := at.x - to.x
	return signf(gap) if absf(gap) < BODY + 0.16 else 0.0


## Where the load hangs, from the pivot of the house turned by `angle` (x, z in the world).
func hangs_at(angle: float) -> Vector2:
	var tip := Vector3(sheave.x, 0.0, sheave.z + groove).rotated(Vector3.UP, angle)
	return Vector2(tip.x, tip.z)


## The edge of the quay is the line z = 0 of the harbour.
func is_over_quay(angle: float) -> bool:
	return position.z + hangs_at(angle).y < BASKET


## The rope that puts the load down, on the sand or on the planks (m).
func longest(angle: float) -> float:
	var ground := quay + 0.1 if is_over_quay(angle) else sand
	return maxf(position.y + sheave.y - load_height - ground, shortest)


## Whether the load, with its bottom at that height, may go from one angle to the other.
func may_turn(from: float, to: float, bottom: float) -> bool:
	if bottom > quay + passes_over:
		return true
	return not is_over_quay(from) and not is_over_quay(to)


func _bottom() -> float:
	return position.y + sheave.y - payout - load_height


## The step that brings the empty wheel, with its four spokes on the side of the way in, to the
## nearest place where two of them leave the way free. It slows down by itself first.
static func settle(angle: float, speed: float, pace: float, delta: float) -> float:
	var home := roundf(angle / (PI * 0.5)) * PI * 0.5
	var glide := move_toward(speed, 0.0, 1.6 * delta)
	if absf(glide) > pace:
		return glide * delta
	return clampf(home - angle, -pace * delta, pace * delta)


func _place(delta: float) -> void:
	_house.rotation.y = turn
	for wheel in _wheels:
		wheel.rotation.x = -wound
	var tip := _house.transform * (sheave + Vector3(0.0, 0.0, groove))
	_sway(tip, delta)
	var down := Vector3(_swing.x, -payout, _swing.y).normalized()
	var upright := Basis(Quaternion(Vector3.DOWN, down))
	_hung.transform = Transform3D(upright * Basis(Vector3.UP, turn), tip + down * payout)
	_fall.transform = Transform3D(upright, tip + down * payout * 0.5)
	(_fall.mesh as CylinderMesh).height = payout
	_run(_fall, payout, -payout)
	_run(_lead, (_lead.mesh as CylinderMesh).height, -payout)


## The load is a pendulum: the boom takes it along, and it comes to rest by itself.
func _sway(tip: Vector3, delta: float) -> void:
	if delta <= 0.0 or not _tip_before.is_finite():
		_tip_before = tip
		return
	var moved := Vector2(tip.x - _tip_before.x, tip.z - _tip_before.z) / delta
	var pushed := (moved - _tip_speed) / delta
	_tip_speed = moved
	_tip_before = tip
	var pull := -_swing * 9.81 / maxf(payout + load_height * 0.7, 1.0)
	_swing_speed += (pull - pushed) * delta
	_swing_speed *= exp(-swing_damping * delta)
	if _was_down:
		_swing_speed = Vector2.ZERO
		_swing = _swing.move_toward(Vector2.ZERO, 0.4 * delta)
	_swing = (_swing + _swing_speed * delta).limit_length(payout * 0.3)


## Moves the strands of the rope along it with what goes in and out.
func _run(rope: MeshInstance3D, length: float, by: float) -> void:
	var worn := rope.material_override as StandardMaterial3D
	# The side of a cylinder takes only the upper half of the texture.
	worn.uv1_scale = Vector3(1.0, 2.0 * length / ROPE_REPEAT, 1.0)
	worn.uv1_offset.y = fposmod(by / ROPE_REPEAT, 1.0)


func _make_ropes() -> void:
	var from := Vector3(sheave.x, axle.y, axle.z)
	var to := sheave
	var along := (to - from).normalized()
	var over := Vector3(0.0, along.z, -along.y)
	from += over * drum
	to += over * groove
	_lead = _rope(from.distance_to(to))
	_house.add_child(_lead)
	_lead.transform = Transform3D(Basis(Quaternion(Vector3.DOWN, along)), (from + to) * 0.5)
	_fall = _rope(payout)
	add_child(_fall)


func _rope(length: float) -> MeshInstance3D:
	var strand := CylinderMesh.new()
	strand.top_radius = ROPE_RADIUS
	strand.bottom_radius = ROPE_RADIUS
	strand.height = length
	strand.radial_segments = 8
	strand.rings = 1
	strand.cap_top = false
	strand.cap_bottom = false
	var rope := MeshInstance3D.new()
	rope.mesh = strand
	var worn: StandardMaterial3D = load(ROPE_MATERIAL).duplicate()
	worn.albedo_color = ROPE_TINT
	rope.material_override = worn
	return rope


## Hangs the mesh called `title` on `holder`.
func _take(title: String, holder: Node3D, at: Vector3) -> Node3D:
	var part := find_child(title, true, false) as Node3D
	part.owner = null
	part.reparent(holder, false)
	part.position = at
	return part


## What stops her: the posts, the sills, the step, the pole and the planks of the wheel, which stay
## where they are while it turns.
func _make_solid() -> void:
	for x: float in [-1.2, 0.75]:
		_box(_house, Vector3(0.26, 0.24, 3.4), Vector3(x, 0.34, 0.0))
		for z: float in [-1.5, 1.5]:
			_box(_house, Vector3(0.3, 4.6, 0.3), Vector3(x, 2.7, z))
	_box(_house, Vector3(0.26, 2.1, 0.26), Vector3(0.75, 1.5, 0.0))
	_box(_house, Vector3(0.48, 4.8, 0.26), Vector3(0.35, 2.6, 1.92))
	_box(_house, Vector3(0.3, 0.16, 1.1), Vector3(-1.49, 0.19, 0.0))
	for i in range(-5, 6):
		var plank := Basis(Vector3.RIGHT, deg_to_rad(-13.0 * i))
		var middle := axle + plank * Vector3(0.0, -tread - 0.06, 0.0)
		_box(_house, Vector3(1.12, 0.12, 0.5), middle, plank)
	var pole := pole_to - pole_from
	var lies := Basis.looking_at(pole.normalized())
	_box(_house, Vector3(0.14, 0.9, pole.length()), (pole_from + pole_to) * 0.5, lies)
	_box(_house, Vector3(0.84, 0.9, 0.12), pole_to + Vector3(0.0, 0.0, 0.1))
	var basket := CollisionShape3D.new()
	var round_shape := CylinderShape3D.new()
	round_shape.radius = BASKET - 0.04
	round_shape.height = 0.56
	basket.shape = round_shape
	basket.position.y = -load_height + 0.28
	_hung.add_child(basket)
	var planks := StaticBody3D.new()
	planks.collision_layer = LAYER_WORLD
	planks.collision_mask = 0
	add_child(planks)
	var spot := hangs_at(deg_to_rad(turn_most))
	_box(planks, Vector3(1.48, 0.1, 1.44), Vector3(spot.x, quay - position.y + 0.05, spot.y))


func _box(body: Node3D, size: Vector3, at: Vector3, lies := Basis.IDENTITY) -> void:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.transform = Transform3D(lies, at)
	body.add_child(shape)
