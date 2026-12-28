## The crane on the quay, moved by Wren and by nothing else. She takes the crank with both hands and
## turns it: its pinion bites the pegs of the great wheel, whose axle winds the rope and lifts the
## load. Turned back it lowers it; left alone, a pawl holds it. Pushing the pole at the back turns
## the whole house on its pivot, from over the shore to over the planks where the load is put down.
## A low load cannot swing into the quay: it has to be lifted first.
##
## The model comes from tools/blender/narrows_porto/gru_ruota.py, which prints the pivots below.
## In the house the boom points to +z, the pole to -z and the crank is on the side of -x.
class_name HarbourCrane
extends FinishedCorner

signal landed(on_quay: bool)

const LAYER_WORLD := 1
const PARTS_OF_HOUSE: Array[String] = ["GruCasa", "GruArdesie"]
const WHEEL := "GruRuota"
const SHEAVE := "GruPuleggia"
const LOAD := "GruCarico"
const CRANK := "GruManovella"
const PAWL := "GruNottolino"
const CLACK := "res://audio/sfx/sfx_work_crank_%02d.wav"
const ROPE_MATERIAL := "res://assets/art/environments/narrows_porto/corda.tres"
const ROPE_RADIUS := 0.019
## Metres of rope for one repeat of its texture.
const ROPE_REPEAT := 0.12
const ROPE_TINT := Color(0.6, 0.44, 0.25)
## Half the distance between her hands on the handle (m).
const HANDS_APART := 0.085
## How far the pawl climbs on a tooth, and how far it is held off to lower the load (rad).
const PAWL_CLIMBS := 0.13
const PAWL_OFF := 0.32
## Half the width of her body plus a finger (m).
const BODY := 0.37
## Half the bar across the end of the pole (m).
const POLE_BAR := 0.42
## Radius of the basket, and how far the quay reaches from the pivot toward the sea (m).
const BASKET := 0.52

@export_group("Pivots")
## Middle of the wheel, and of the sheave at the tip, from the pivot of the house (m).
@export var axle := Vector3(-0.53, 2.5, 0.0)
@export var sheave := Vector3(0.35, 5.46, 6.5)
## Radii: where the rope lies on the axle and on the sheave (m).
@export var drum := 0.189
@export var groove := 0.169
## From the end of the rope to the bottom of the basket (m).
@export var load_height := 1.6
## The shaft of the crank where it goes through its post, and the pivot of the pawl (m).
@export var crank_at := Vector3(-1.2, 1.0, 0.261)
@export var pawl_at := Vector3(-1.365, 1.215, 0.056)
## Turns of the crank for one of the wheel.
@export var gear := 4.0
## Radius of the crank, and the middle of its handle along the shaft (m).
@export var crank_arm := 0.25
@export var handle := -0.44
## Teeth of the ratchet that holds the load.
@export var teeth := 12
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
## Turns a second she gives the crank, and how long it takes to get there and to stop (s).
@export var crank_speed := 0.75
@export var crank_time := 0.55
## Where she stands to work it, from the middle of the handle, on the platform (m).
@export var stand := Vector3(0.16, 0.0, -0.43)
## How far left of the way of the boom she faces: her body works the crank turned to the right, and
## so both her arms reach all the way round (degrees).
@export var stand_aside := 30.0
## How near that spot she has to be to take hold (m), and how long she takes to step up to it (s).
@export var within := 0.85
@export var step_time := 0.35
## How fast the pole goes when pushed (m/s), and how long it takes to get there and to stop (s).
@export var push_speed := 1.1
@export var push_time := 0.7
## Damping of the swing of the load (1/s).
@export var swing_damping := 0.35
## The view while she works, how far it turns from the way of the boom toward the load (degrees),
## and the seconds to get there.
@export var work_view: CameraView
@export var look_aside := 36.0
@export var look_time := 0.8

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
var _cranks: Array[Node3D] = []
var _pawls: Array[Node3D] = []
var _station: Station
var _clack: AudioStreamPlayer3D
## Speed of the crank (rad/s, positive lifting).
var _crank_speed := 0.0
var _tooth := 0
var _turn_speed := 0.0
var _swing := Vector2.ZERO
var _swing_speed := Vector2.ZERO
var _tip_before := Vector3.INF
var _tip_speed := Vector2.ZERO
var _is_worked := false
var _work_time := 0.0
var _came_from := Vector3.ZERO
var _came_facing := 0.0
var _was_held := true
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
		_cranks.append(_take(prefix + CRANK, _house, crank_at))
		_pawls.append(_take(prefix + PAWL, _house, pawl_at))
		_take(prefix + LOAD, _hung, Vector3.ZERO)
	_make_solid()
	_make_ropes()
	_make_station()
	_place(0.0)


## In a level that has one, the player.
func _find_walker() -> void:
	var level := get_parent() as NarrowsPorto
	if level != null and is_instance_valid(level.player):
		walker = level.player


func _physics_process(delta: float) -> void:
	if walker == null:
		_find_walker()
	_work(delta)
	_push(delta)
	_place(delta)


## Winds the wheel by `angle` as far as the load can go, and gives back what it did.
func _wind(angle: float) -> float:
	var before := payout
	payout = clampf(payout - angle * drum, shortest, longest(turn))
	var done := (before - payout) / drum
	wound += done
	for sheave_drawn in _sheaves:
		sheave_drawn.rotate_x(-(before - payout) / groove)
	var down := payout >= longest(turn) - 0.005
	if down and not _was_down:
		landed.emit(is_over_quay(turn))
	_was_down = down
	return done


## Takes hold of the crank with both hands, or lets it go. True if she has it.
func take_crank() -> bool:
	if _is_worked or walker == null or not can_take(walker.global_position):
		return _is_worked
	if not walker.work.start():
		return false
	_is_worked = true
	_work_time = 0.0
	_was_held = true
	_came_from = _house.global_transform.affine_inverse() * walker.global_position
	_came_facing = walker.visual.rotation.y
	_station.visible = false
	if walker.camera_rig != null and work_view != null:
		walker.camera_rig.use_view(work_view)
	return true


func leave_crank() -> void:
	if not _is_worked:
		return
	_is_worked = false
	_station.visible = true
	walker.work.stop()
	var level := get_parent() as NarrowsPorto
	if walker.camera_rig != null and level != null:
		walker.camera_rig.use_view(level.view)


## Whether someone at `at`, in the world, stands near enough to the crank.
func can_take(at: Vector3) -> bool:
	return at.distance_to(_house.global_transform * _working_spot()) < within


## Angle of the crank (rad): 0 with the handle on top, growing as it goes over toward the boom.
func crank_angle() -> float:
	return wound * gear


## Where she stands to work, in the house.
func _working_spot() -> Vector3:
	return Vector3(crank_at.x + handle, 0.0, crank_at.z) + stand


## Her arms on the crank: forward pushes it over the top and lifts, back lets the load down.
func _work(delta: float) -> void:
	if _is_worked and walker.state != Player.State.WORK:
		leave_crank()  # a blow has thrown her off
	var wanted := 0.0
	if _is_worked:
		_work_time += delta
		var asked := -walker.input.move.y
		if _work_time > step_time and absf(asked) > 0.25:
			wanted = signf(asked) * minf(absf(asked), 1.0) * crank_speed * TAU
		if _wants_to_leave():
			leave_crank()
			wanted = 0.0
	_crank_speed = move_toward(_crank_speed, wanted, crank_speed * TAU / crank_time * delta)
	if _crank_speed != 0.0:
		var asked_turn := _crank_speed * delta / gear
		if absf(_wind(asked_turn)) < absf(asked_turn) * 0.5:
			_crank_speed = 0.0
	_click()
	if _is_worked:
		_hold_her(delta)


## A new press of the key she took it with; a jump or a dodge lets go by itself (Player).
func _wants_to_leave() -> bool:
	var held := walker.input.interact_held
	var pressed := held and not _was_held
	_was_held = held
	return pressed


## She steps up to the crank, turns to the boom and keeps her hands on the handle.
func _hold_her(delta: float) -> void:
	var share := smoothstep(0.0, 1.0, _work_time / step_time)
	walker.velocity = Vector3.ZERO
	var spot := _came_from.lerp(_working_spot(), share)
	spot.y = _came_from.y
	walker.global_position = _house.global_transform * spot
	var ahead := MovementMath.yaw_of(_house.global_basis.z) + deg_to_rad(stand_aside)
	walker.visual.rotation.y = lerp_angle(_came_facing, ahead, share)
	var angle := crank_angle()
	var on_circle := Vector3(handle, cos(angle) * crank_arm, sin(angle) * crank_arm)
	var middle := _house.global_transform * (crank_at + on_circle)
	walker.work.hold(middle, _house.global_basis.x.normalized(), HANDS_APART, angle)
	if walker.camera_rig == null or work_view == null or _work_time > look_time * 2.0:
		return
	var toward := _house.global_basis.z.rotated(Vector3.UP, deg_to_rad(look_aside))
	var turned := 1.0 - exp(-delta * 3.0 / look_time)
	var yaw := MovementMath.yaw_of(toward)
	walker.camera_rig.yaw = lerp_angle(walker.camera_rig.yaw, yaw, turned)


## The pawl: it rides over the teeth going up, and falls behind each one with a clack; to let the
## load down it is held off them.
func _click() -> void:
	var along := crank_angle() * teeth / TAU
	var off := smoothstep(0.0, 1.0, -_crank_speed)
	var lifted := maxf(pawl_climb(along) * PAWL_CLIMBS, off * PAWL_OFF)
	for pawl in _pawls:
		pawl.rotation.x = -lifted
	var tooth := floori(along)
	if tooth != _tooth and _crank_speed > 0.0:
		_clack.stream = load(CLACK % (posmod(tooth, 3) + 1))
		_clack.pitch_scale = 1.0 + 0.06 * sin(tooth * 2.4)
		_clack.play()
	_tooth = tooth


## How far up a tooth the pawl is (0 to 1) with the ratchet at `along`, counted in teeth.
static func pawl_climb(along: float) -> float:
	return fposmod(along, 1.0)


## Her push on the pole: she walks into it, and the house comes round as fast as it lets her.
func _push(delta: float) -> void:
	var wanted := 0.0
	if walker != null and not _is_worked and walker.state == Player.State.MOVE:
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
	# At its end there is a bar across, to push with both hands: it is wider there.
	var wide := POLE_BAR if at.z < to.z + BODY + 0.1 else 0.0
	return signf(gap) if absf(gap) < BODY + 0.16 + wide else 0.0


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


func _place(delta: float) -> void:
	_house.rotation.y = turn
	for wheel in _wheels:
		wheel.rotation.x = wound
	for crank in _cranks:
		crank.rotation.x = crank_angle()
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
	# It leaves the axle from below: so the crank lifts when it is pushed over the top.
	from -= over * drum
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


## The slip that says there is something to take hold of.
func _make_station() -> void:
	_station = Station.create("UI.NARROWS.CRANE", 0.6)
	_station.position = _working_spot() + Vector3.UP * 0.9
	_station.used.connect(func(_who: Node3D) -> void: take_crank())
	_house.add_child(_station)
	_clack = AudioStreamPlayer3D.new()
	_clack.position = pawl_at
	_clack.unit_size = 4.0
	_clack.max_distance = 40.0
	_clack.volume_db = -9.0
	_house.add_child(_clack)


## What stops her: the posts, the sills, the pole and the side of the wheel, where nobody can go.
func _make_solid() -> void:
	for x: float in [-1.2, 0.75]:
		_box(_house, Vector3(0.26, 0.24, 3.4), Vector3(x, 0.34, 0.0))
		for z: float in [-1.5, 1.5]:
			_box(_house, Vector3(0.3, 4.6, 0.3), Vector3(x, 2.7, z))
	_box(_house, Vector3(0.26, 2.1, 0.26), Vector3(0.75, 1.5, 0.0))
	_box(_house, Vector3(0.48, 4.8, 0.26), Vector3(0.35, 2.6, 1.92))
	# Between the posts there is the wheel and its gear: nobody goes in.
	_box(_house, Vector3(1.95, 2.0, 2.8), Vector3(-0.225, 1.4, 0.0))
	var pole := pole_to - pole_from
	var lies := Basis.looking_at(pole.normalized())
	_box(_house, Vector3(0.14, 0.9, pole.length()), (pole_from + pole_to) * 0.5, lies)
	_box(_house, Vector3(POLE_BAR * 2.0, 0.9, 0.12), pole_to + Vector3(0.0, 0.0, 0.1))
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
