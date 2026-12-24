## The sasabonsam of Watch Ridge (design/mechanics/incontro-sasabonsam.md,
## design/bestiary/schede-dettaglio/cedar-deep.md): a hunter who strikes from above.
##
## He waits on his bough as still as the wood, his face on Wren. Above her he drops to snatch her
## with his hooked feet and hangs there a moment; farther off he dives on her, fights clumsily on
## the ground, then climbs back. The bough tires with every move: when Wren breaks it he falls,
## and from then on the ground is all he has.
##
## The clips are written with the seat PERCH_HEIGHT above the ground. The ones in TRAVEL carry
## the body away from the node; the node catches up in the frame in which they end.
class_name Sasabonsam
extends Creature

## He saw Wren below, or gave her up.
signal lurking_changed(lurking: bool)
signal move_finished(clip: StringName)
## The bough, or his posture, gave way and he is falling.
signal fell

enum Place { BOUGH, AIR, GROUND }

const PERCHED := &"PerchIdle"
const AMBUSH := &"Ambush"
const LURKING := &"AmbushIdle"
const PERCH_HIT := &"PerchHit"
const IDLE := &"Idle"
const WALK := &"Walk"
const TIRED := &"TiredIdle"
const TIRED_WALK := &"TiredWalk"
const HIT := &"Hit"
const YIELD := &"Yield"
const GRAB := &"s_grab"
const DIVE := &"s_dive"
const RAKE := &"s_rake"
const SLAM := &"s_slam"
const DESCEND := &"Descend"
const CLIMB := &"Climb"
const FALL := &"Fall"
## Share of the Hit clip felt from the hips up when he is struck on the ground.
const FELT_LIGHT := 0.6
const FELT_HEAVY := 1.0
const LOOPS: Array[StringName] = [PERCHED, LURKING, IDLE, WALK, TIRED, TIRED_WALK]

## From the top of the bark to the ground, as the clips are written (CADUTA in
## tools/creature_pipeline/clip_sasabonsam.py), metres.
const PERCH_HEIGHT := 9.55
## Moves that change place: metres forward and up at the end, and the seconds between which he
## is in the air, where the land and the aim can be made up unseen.
const TRAVEL: Dictionary[StringName, Dictionary] = {
	DIVE: {"forward": 3.89, "up": -PERCH_HEIGHT, "from": 0.7, "to": 1.8},
	DESCEND: {"forward": 0.2, "up": -PERCH_HEIGHT, "from": 2.9, "to": 3.28},
	CLIMB: {"forward": 0.0, "up": PERCH_HEIGHT, "from": 0.55, "to": 1.1},
	FALL: {"forward": 1.62, "up": -PERCH_HEIGHT, "from": 0.2, "to": 1.4},
}
## Seconds of each clip in which his weight meets the ground.
const IMPACT: Dictionary[StringName, float] = {DIVE: 1.86, DESCEND: 3.3, FALL: 1.54, SLAM: 1.15}
## Where each blow lands: middle and size of its box, forward is -Z, metres.
const BLOWS: Dictionary[StringName, Array] = {
	GRAB: [Vector3(0.0, 1.2 - PERCH_HEIGHT, -0.4), Vector3(2.7, 2.4, 2.4)],
	DIVE: [Vector3(0.0, 1.1 - PERCH_HEIGHT, -3.7), Vector3(3.0, 2.2, 3.0)],
	RAKE: [Vector3(0.0, 1.3, -2.1), Vector3(4.2, 2.2, 3.0)],
	SLAM: [Vector3(0.0, 0.9, -2.9), Vector3(2.8, 1.8, 2.2)],
}
## The free fall of the hips in the Fall clip: height at the slip, and its second.
const FALL_TOP := 0.4
const FALL_SLIP := 0.16
## Second of the Fall clip in which he is on his feet again.
const FALL_UP := 6.0
## Strides of the clips at speed 1, m/s, and how fast he limps when his posture is cracked.
const WALK_PACE := 1.86
const TIRED_PACE := 0.7
const LIMP_SPEED := 0.95
## Seconds of the dive after which the landing point no longer follows Wren.
const DIVE_LOCK := 0.55
## Radians a second he gains each second when he turns, and the angle from which he turns to Wren
## before he raises his arm.
const SPIN_GAIN := 11.0
const TURN_FIRST := 0.6
## Flat metres from Wren past which his body is solid to her again after he came down on her.
const CLEAR_OF_WREN := 1.35
const FLAT := Vector3(1.0, 0.0, 1.0)
const CHEST := "chest"
const HIPS := "hips"
const PERCH_BONE := "perch"
const FEET: Array[String] = ["foot.L", "foot.R"]

@export_group("On the bough")
## Metres on the ground at which he notices Wren, and past which he forgets her.
@export var notice_distance: float = 22.0
@export var forget_distance: float = 30.0
## Seconds he stays flat after she is gone.
@export var patience: float = 4.0
## Metres from under the seat: within the first he snatches, up to the second he dives.
@export var grab_distance: float = 1.8
@export var dive_distance: float = 9.5
## A dive never lands closer than this to the foot of the bough.
@export var dive_shortest: float = 1.7
## Degrees he can turn in the air from the way he sits.
@export var dive_turn: float = 78.0
## Snatches in a row before he must do something else.
@export var most_grabs: int = 2
## Seconds between two moves on the bough, shortest and longest.
@export var pause_min: float = 1.3
@export var pause_max: float = 2.3
## Seconds Wren can keep out of his reach before he climbs down to look for her.
@export var reach_patience: float = 8.0

@export_group("On the ground")
## Seconds he fights on the ground before he goes back up.
@export var ground_time: float = 9.0
## Seconds after which he gives up reaching the bough and turns to fight.
@export var return_patience: float = 10.0

@export_group("The bough gives way")
## Share of max Resolve lost when the bough breaks under him.
@export var bough_share: float = 0.25
## Strength a blow on his feet takes from the bough he hangs from, and a stone on him.
@export var blow_wear: float = 25.0
@export var stone_wear: float = 4.0
## Strength his own moves take from it.
@export
var own_wear: Dictionary[StringName, float] = {GRAB: 12.0, DIVE: 10.0, DESCEND: 6.0, CLIMB: 16.0}

@export_group("Look")
## His coat is painted for the light of a studio and comes out darker than the concept: this brings
## its brown back.
@export var coat := Color(1.5, 1.42, 1.35)

## The bough under him. Without one he has nowhere to go back to.
var bough: SasabonsamBough
## Height of the land, Callable(x, z) -> metres.
var ground := Callable()
var place := Place.BOUGH

var _clips: AnimationPlayer
var _skeleton: Skeleton3D
var _gaze: SasabonsamGaze
var _hooks: SasabonsamHooks
var _reel: HitLayer
var _footing: CreatureFooting
var _mark: SasabonsamMark
var _bones: Dictionary[String, int] = {}
var _rng := RandomNumberGenerator.new()
var _seat := Vector3.ZERO
var _seat_yaw := 0.0
var _lurking := false
var _gone := 0.0
var _wait := 0.0
var _out_of_reach := 0.0
var _grabs := 0
var _ground_left := 0.0
var _returning := false
var _return_time := 0.0
## The one-shot that is playing, empty while a loop runs.
var _move := &""
var _move_from := Vector3.ZERO
var _yaw_from := 0.0
var _yaw_to := 0.0
## What the land and the aim ask beyond the travel written in the clip, metres, and when.
var _slack := Vector3.ZERO
var _slack_from := 0.0
var _slack_to := 1.0
## Radians a second he is turning at, and the last tick he did.
var _spin := 0.0
var _spin_tick := 0
## A blow waits for him to be turned to Wren.
var _turning_first := false
## Wren, while he stands where she is.
var _under: PhysicsBody3D
var _landed := false
var _aimed := false

@onready var _body_box: Area3D = $BodyHurtbox
@onready var _feet_boxes: Array[Area3D] = [$FootHurtboxL, $FootHurtboxR]
@onready var _solid: CollisionShape3D = $CollisionShape3D
@onready var _hook_part: BreakablePart = $HookPart


func _ready() -> void:
	animated = true
	has_tired_clips = true
	super._ready()
	var model := $Visual/Model as Node3D
	_clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	for bone: String in [CHEST, HIPS, PERCH_BONE] + FEET:
		_bones[bone] = _find_bone(bone)
	for clip in LOOPS:
		_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	_gaze = SasabonsamGaze.new()
	_gaze.name = "Gaze"
	_skeleton.add_child(_gaze)
	_hooks = SasabonsamHooks.new()
	_hooks.name = "Hooks"
	_skeleton.add_child(_hooks)
	_reel = HitLayer.new()
	_reel.name = "HitLayer"
	_reel.configure(_clips.get_animation(HIT), _skeleton)
	_skeleton.add_child(_reel)
	_footing = CreatureFooting.new()
	_footing.name = "Footing"
	_footing.configure(self, _skeleton)
	_footing.grounded = false
	_skeleton.add_child(_footing)
	_mark = SasabonsamMark.new()
	_mark.name = "Mark"
	add_child(_mark)
	CreaturePaint.tint(model, coat)
	_seat = global_position
	_seat_yaw = visual.rotation.y
	home = Vector3(_seat.x, _land(_seat), _seat.z)
	bt_player.set_active(false)
	_solid.disabled = true
	attack_started.connect(_on_attack)
	resolve.damaged.connect(_on_struck)
	resolve.resisting_again.connect(_on_resisting_again)
	_hook_part.broken.connect(_on_hooks_broken)
	if bough != null:
		bough.sitter = self
		bough.broken.connect(_on_bough_broken)
	_clips.play(PERCHED)
	_follow_body()


func _physics_process(delta: float) -> void:
	match place:
		Place.BOUGH:
			_live_on_bough(delta)
		Place.GROUND:
			_live_on_ground(delta)
	_carry()
	super._physics_process(delta)
	var stands := place == Place.GROUND and (_move == &"" or not TRAVEL.has(_move))
	_footing.grounded = stands
	_footing.in_gait = stands and _move == &"" and _clips.current_animation in [WALK, TIRED_WALK]
	if place == Place.GROUND:
		_show_steps()
		_make_room()
	_follow_body()
	_show_mark()


func _process(_delta: float) -> void:
	if bough == null or bough.is_broken():
		return
	var on_it := place == Place.BOUGH or (_move != &"" and TRAVEL.has(_move))
	var sag := 0.0
	if _move == FALL:
		# He slipped off and the wood springs back.
		var since := _clips.current_animation_position
		sag = -0.3 * exp(-3.0 * since) * cos(11.0 * since)
	elif on_it:
		var perch := _bones[PERCH_BONE]
		sag = (_skeleton.get_bone_pose_position(perch).y - _skeleton.get_bone_rest(perch).origin.y)
	bough.bend(sag)


func is_lurking() -> bool:
	return _lurking


## The clip that plays once now, empty while he only waits or walks.
func current_move() -> StringName:
	return _move


## Chest height, wherever the clip has taken him.
func get_lock_on_point() -> Vector3:
	return _bone_point(CHEST)


## Pitch the locked camera needs, seen from `eye`, to keep both him and the ground in view.
func lock_camera_pitch(eye: Vector3) -> float:
	var to := get_lock_on_point() - eye
	var flat := maxf(Vector2(to.x, to.z).length() + data.lock_camera_length, 1.0)
	var up := rad_to_deg(atan2(to.y, flat))
	return clampf(up - 24.0, data.lock_camera_pitch_degrees, 14.0)


## Only once he is down on the ground, bowed.
func can_be_catalogued() -> bool:
	return place == Place.GROUND and _move == YIELD and super.can_be_catalogued()


## On the bough he turns his head, never the seat; in the air the dive turns him. On the ground
## six hundred kilos start and stop turning with a little time.
func face(point: Vector3, delta: float, speed_scale := 1.0) -> void:
	var to := point - global_position
	to.y = 0.0
	if place != Place.GROUND or to.length_squared() < 0.01:
		return
	_turn_to(MovementMath.yaw_of(to), delta, minf(speed_scale, 1.2))


## Walks the way he looks: with the goal behind him he turns first. His tired clip has its own
## short step.
func move_toward_point(point: Vector3, speed: float, delta: float) -> void:
	var to := point - global_position
	to.y = 0.0
	var pace := LIMP_SPEED / CRACKED_PACE if resolve.is_cracked() else speed
	var ahead := clampf(facing().dot(to.normalized()) * 1.3 - 0.3, 0.0, 1.0)
	super.move_toward_point(point, pace * ahead, delta)


func _turn_to(yaw: float, delta: float, speed_scale := 1.0) -> void:
	var left := wrapf(yaw - visual.rotation.y, -PI, PI)
	var most := data.turn_speed * speed_scale
	var tick := Engine.get_physics_frames()
	if tick - _spin_tick > 1:
		_spin = 0.0
	_spin_tick = tick
	_spin = move_toward(_spin, clampf(left * 5.0, -most, most), SPIN_GAIN * delta)
	visual.rotation.y = wrapf(visual.rotation.y + _spin * delta, -PI, PI)


## Moves of the ground only; the bough has its own rules.
func pick_attack(distance: float) -> AttackData:
	var pool: Array[AttackData] = [data.get_attack(RAKE), data.get_attack(SLAM)]
	return AttackSelector.next_for(self, pool, distance, phase)


## A blow cut short on the ground throws him back. Up on the bough the weight is already moving:
## the clip goes on, but it no longer hurts.
func cancel_attack() -> void:
	var was_striking := is_attacking() and place == Place.GROUND
	super.cancel_attack()
	if was_striking and _move in [RAKE, SLAM]:
		_play_once(HIT, 0.16)


## Leaves the bough, or climbs back to it, with one of the clips of TRAVEL.
func travel(clip: StringName, blend := 0.15, at := 0.0) -> void:
	_play_once(clip, blend)
	if at > 0.0:
		_clips.seek(at, true)
	_move_from = global_position
	_yaw_from = visual.rotation.y
	_yaw_to = _yaw_from
	_landed = false
	_aimed = false
	_slack_from = maxf(float(TRAVEL[clip]["from"]), at)
	_slack_to = maxf(float(TRAVEL[clip]["to"]), at + 0.12)
	_gaze.target = null
	if clip == CLIMB:
		_yaw_to = _seat_yaw
		_solid.disabled = true
		place = Place.AIR
	elif clip == FALL:
		place = Place.AIR
	_aim_at(_natural_end())


# --- On the bough ---------------------------------------------------------------------------


func _live_on_bough(delta: float) -> void:
	if bough != null:
		global_position.y = _seat.y - bough.sink() if _move == &"" else global_position.y
	var wren := _wren()
	if resolve.has_yielded():
		if _move == &"":
			travel(DESCEND, 0.3)
		return
	_watch(wren, delta)
	if not _lurking or _move != &"" or wren == null:
		return
	_wait -= delta
	if _wait > 0.0 or resolve.is_incapacitated():
		return
	var move := choose_on_bough(wren.global_position, delta)
	if move == DESCEND:
		travel(DESCEND, 0.3)
	elif move != &"" and start_attack(data.get_attack(move)):
		_grabs = _grabs + 1 if move == GRAB else 0


## What he does about someone standing at `point`: snatch, dive, climb down, or wait.
func choose_on_bough(point: Vector3, delta := 0.0) -> StringName:
	var to := point - _seat
	to.y = 0.0
	var far := to.length()
	var hooked: bool = cooldowns.get(GRAB, 0.0) <= 0.0
	if far <= grab_distance and hooked and _grabs < most_grabs:
		_out_of_reach = 0.0
		return GRAB
	var seen := rad_to_deg(_seat_forward().angle_to(to.normalized())) <= dive_turn + 8.0
	if far <= dive_distance and (seen or far < dive_shortest):
		_out_of_reach = 0.0
		return DIVE
	_out_of_reach += delta
	if _out_of_reach < reach_patience:
		return &""
	_out_of_reach = 0.0
	return DESCEND


## Notices Wren, waits for her, forgets her.
func _watch(wren: Node3D, delta: float) -> void:
	var far := INF if wren == null else distance_to(wren)
	if not _lurking:
		if far >= notice_distance or _move != &"":
			return
		_lurking = true
		_gone = 0.0
		_wait = 0.6
		_play_once(AMBUSH, 0.35)
		_gaze.target = wren
		bt_player.blackboard.set_var(&"target", wren)
		GameSession.bestiary.sight(data.id)
		lurking_changed.emit(true)
		return
	_gone = _gone + delta if far > forget_distance else 0.0
	if _gone > patience and _move == &"":
		_forget()


func _forget() -> void:
	_lurking = false
	_gaze.target = null
	bt_player.blackboard.set_var(&"target", null)
	_loop(PERCHED, 1.2)
	lurking_changed.emit(false)


## The way he looks when he sits, flat.
func _seat_forward() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, _seat_yaw)


# --- On the ground --------------------------------------------------------------------------


func _live_on_ground(delta: float) -> void:
	if resolve.has_yielded():
		if _move != YIELD:
			_returning = false
			_play_once(YIELD, 0.25)
		return
	if resolve.is_incapacitated():
		return
	if _returning:
		_go_back(delta)
		return
	_ground_left -= delta
	var wanted := _ground_left <= 0.0 or target() == null
	if wanted and _bough_holds() and not is_attacking() and _move == &"":
		_returning = true
		_return_time = 0.0
		bt_player.set_active(false)


## Walks under his seat, turns as he sits, and climbs.
func _go_back(delta: float) -> void:
	_return_time += delta
	if not _bough_holds() or _return_time > return_patience:
		_fight_on_ground(ground_time * 0.5)
		return
	if _move != &"":
		stop()
		return
	var to := home - global_position
	to.y = 0.0
	if to.length() > 0.3:
		move_toward_point(home, data.run_speed, delta)
		return
	stop()
	if absf(wrapf(_seat_yaw - visual.rotation.y, -PI, PI)) > 0.05:
		_turn_to(_seat_yaw, delta)
		return
	_returning = false
	travel(CLIMB, 0.2)
	bough.holding = true


func _fight_on_ground(seconds: float) -> void:
	_returning = false
	_ground_left = seconds
	var wren := _wren()
	bt_player.blackboard.set_var(&"target", wren)
	_gaze.target = wren
	bt_player.set_active(true)


func _bough_holds() -> bool:
	return bough != null and not bough.is_broken()


## Idle, walk and their tired versions, at the pace of the feet.
func _show_steps() -> void:
	if _move != &"":
		return
	var speed := Vector2(velocity.x, velocity.z).length()
	if speed < 0.15 and Engine.get_physics_frames() - _spin_tick <= 1 and absf(_spin) > 0.5:
		# Turning on the spot: his feet go up and down.
		speed = absf(_spin) * 0.6
	var tired := resolve.is_cracked() or resolve.is_stunned()
	if speed < 0.15:
		_loop(TIRED if tired else IDLE, 0.35)
		return
	_loop(TIRED_WALK if tired else WALK, 0.3)
	_clips.speed_scale = clampf(speed / (TIRED_PACE if tired else WALK_PACE), 0.5, 1.6)


# --- Between the two ------------------------------------------------------------------------


## Moves the node by what the land and the aim ask, while he is in the air.
func _carry() -> void:
	if _move == &"":
		return
	var at := _clips.current_animation_position
	if _move == DIVE and not _aimed:
		_aim_dive()
		_aimed = at >= DIVE_LOCK
	if TRAVEL.has(_move):
		if place == Place.BOUGH and at >= float(TRAVEL[_move]["from"]):
			place = Place.AIR
			_tire_bough(_move)
		var share := smoothstep(_slack_from, _slack_to, at)
		global_position = _move_from + _slack * share
		visual.rotation.y = lerp_angle(_yaw_from, _yaw_to, share)
	if not _landed and IMPACT.has(_move) and at >= IMPACT[_move]:
		_landed = true
		_hit_the_ground()


## The dive ends on Wren, as far as he can turn and reach.
func _aim_dive() -> void:
	var wren := target()
	if wren == null:
		return
	var to := wren.global_position - _seat
	to.y = 0.0
	var turn := _seat_forward().signed_angle_to(to.normalized(), Vector3.UP)
	var most := deg_to_rad(dive_turn)
	turn = clampf(turn, -most, most)
	var far := clampf(to.length(), dive_shortest, dive_distance)
	_yaw_to = _yaw_from + turn
	_aim_at(_seat + _seat_forward().rotated(Vector3.UP, turn) * far)


## Where the clip leaves him by itself.
func _natural_end() -> Vector3:
	return _move_from + _travel_of(_move)


## Makes the clip in course end at `point`, on the ground or on the seat.
func _aim_at(point: Vector3) -> void:
	var end := point
	if _move == CLIMB:
		end = _seat + Vector3.DOWN * (bough.sink() if bough != null else 0.0)
	else:
		end.y = _land(point)
	_slack = end - _natural_end()


## Metres the clip carries him, in the world.
func _travel_of(clip: StringName) -> Vector3:
	var way := TRAVEL[clip]
	var forward := Vector3.FORWARD.rotated(Vector3.UP, _yaw_to)
	return forward * float(way["forward"]) + Vector3.UP * float(way["up"])


## Height of the land under `point`; without a map of it, what the clips expect.
func _land(point: Vector3) -> float:
	if ground.is_valid():
		return float(ground.call(point.x, point.z))
	return _seat.y - PERCH_HEIGHT


## Falls off the bough. If he was hanging from it he is already part of the way down.
func _slip() -> void:
	var at := 0.0
	if _move == GRAB:
		var hips := _skeleton.get_bone_global_pose(_bones[HIPS]).origin.y
		at = fall_second(hips)
	super.cancel_attack()
	travel(FALL, 0.3 if at > 0.0 else 0.15, at)
	fell.emit()


## Second of the Fall clip in which the hips pass `height` metres over the seat.
static func fall_second(height: float) -> float:
	var drop := maxf(FALL_TOP - height, 0.0)
	return 0.0 if drop < 0.05 else FALL_SLIP + sqrt(drop / 4.905)


func _fall(delta: float) -> void:
	if place != Place.GROUND:
		stop()
		velocity = Vector3.ZERO
		return
	super._fall(delta)


func _hit_the_ground() -> void:
	var point := _bone_point(HIPS)
	if _move == SLAM:
		point = global_position + facing() * absf((BLOWS[SLAM][0] as Vector3).z)
	point.y = _land(point) + 0.1
	var tier := Feedback.Tier.SMALL if _move == DESCEND else Feedback.Tier.MEDIUM
	Feedback.emit(tier, point, Feedback.DUST, 0.0)


## Coming down on Wren must not throw either of them out of the other: he is solid to her again
## once they are apart.
func _make_room() -> void:
	if _under != null and (not is_instance_valid(_under) or distance_to(_under) > CLEAR_OF_WREN):
		if is_instance_valid(_under):
			remove_collision_exception_with(_under)
			_under.remove_collision_exception_with(self)
		_under = null


func _pass_through(wren: PhysicsBody3D) -> void:
	if wren == null or _under != null:
		return
	_under = wren
	add_collision_exception_with(wren)
	wren.add_collision_exception_with(self)


func _tire_bough(move: StringName) -> void:
	if bough != null:
		bough.bear(own_wear.get(move, 0.0))


# --- Clips ----------------------------------------------------------------------------------


func _loop(clip: StringName, blend: float) -> void:
	if _clips.current_animation != clip:
		_clips.play(clip, blend)
	_clips.speed_scale = 1.0


func _play_once(clip: StringName, blend: float) -> void:
	_move = clip
	_clips.speed_scale = 1.0
	if _clips.current_animation == clip:
		_clips.stop(true)
	_clips.play(clip, blend)


func _on_clip_finished(clip: StringName) -> void:
	if clip != _move or clip == YIELD:
		return
	_move = &""
	if TRAVEL.has(clip):
		_arrive(clip)
	elif place == Place.BOUGH:
		_loop(LURKING if _lurking else PERCHED, 0.3)
		if clip == GRAB:
			_wait = _rng.randf_range(pause_min, pause_max)
	else:
		_loop(IDLE, 0.25)
	move_finished.emit(clip)


## The node takes the place the clip has reached. The next clip starts from the pose in which
## this one ended, so there is no blend, and nothing in between is drawn.
func _arrive(clip: StringName) -> void:
	visual.rotation.y = _yaw_to
	global_position = _move_from + _slack + _travel_of(clip)
	stop()
	velocity = Vector3.ZERO
	if clip == CLIMB:
		place = Place.BOUGH
		_clips.play(PERCHED, 0.0)
		_wait = _rng.randf_range(pause_min, pause_max)
		_gaze.target = target()
		if bough != null:
			bough.holding = false
			bough.bear(own_wear.get(CLIMB, 0.0))
	else:
		place = Place.GROUND
		_pass_through(_wren() as PhysicsBody3D)
		_solid.disabled = false
		_clips.play(IDLE, 0.0)
		if not resolve.has_yielded():
			_fight_on_ground(ground_time)
	_clips.advance(0.0)
	_skeleton.force_update_all_bone_transforms()
	reset_physics_interpolation()
	if place == Place.BOUGH and _lurking:
		_loop(LURKING, 0.7)


# --- What happens to him --------------------------------------------------------------------


func _on_attack(attack: AttackData) -> void:
	var blow: Array = BLOWS[attack.id]
	(hitbox_shape.shape as BoxShape3D).size = blow[1]
	hitbox_shape.position = blow[0]
	_landed = false
	_turning_first = false
	if attack.id == DIVE:
		travel(DIVE, 0.18)
		return
	if place == Place.GROUND and target() != null:
		var off := facing().angle_to((target().global_position - global_position) * FLAT)
		if off > TURN_FIRST:
			_turning_first = true
			extra_windup += (off - TURN_FIRST * 0.5) / data.turn_speed + 0.2
			return
	_play_once(attack.id, 0.15)


func _step_attack(delta: float) -> void:
	var was_active := _hit_active
	if _turning_first:
		if _attack_time + delta >= extra_windup:
			_turning_first = false
			_play_once(current_attack.id, 0.25)
		elif target() != null:
			face(target().global_position, delta)
	super._step_attack(delta)
	if place != Place.GROUND and is_attacking():
		_place_blow_from_above()
	if _hit_active and not was_active and current_attack.id == GRAB:
		_tire_bough(GRAB)


## The land under the bough is never exactly PERCH_HEIGHT below.
func _place_blow_from_above() -> void:
	var local: Vector3 = BLOWS[current_attack.id][0]
	var at := _strike_point() + Vector3.UP * (local.y + PERCH_HEIGHT)
	hitbox_shape.global_position = at


## The point of the ground that the blow from above will hit.
func _strike_point() -> Vector3:
	var local: Vector3 = BLOWS[current_attack.id][0]
	var yaw := visual.rotation.y
	var from := global_position
	if current_attack.id == DIVE:
		yaw = _yaw_to
		from = _move_from + _slack
	var at := from + Vector3(local.x, 0.0, local.z).rotated(Vector3.UP, yaw)
	at.y = _land(at)
	return at


func _show_mark() -> void:
	var share := -1.0
	if is_attacking() and current_attack.id in [GRAB, DIVE] and _attack_time >= 0.25:
		share = inverse_lerp(0.25, current_attack.windup, _attack_time)
	if share < 0.0:
		_mark.visible = false
		return
	_mark.width = (BLOWS[current_attack.id][1] as Vector3).x + 0.5
	_mark.show_at(_strike_point(), share)


## A stone in his face stops a blow only on the ground: from the bough he is already falling.
func _on_damaged_interrupt(info: DamageInfo) -> void:
	if place == Place.GROUND:
		super._on_damaged_interrupt(info)


func _on_struck(info: DamageInfo) -> void:
	if place != Place.BOUGH:
		if not resolve.has_yielded() and _move != FALL:
			var left := Vector3.UP.cross(facing())
			var felt := FELT_HEAVY if info.heavy else FELT_LIGHT
			_reel.strike(left.dot(info.direction), info.heavy, felt)
		return
	if bough != null:
		bough.strike(stone_wear if info.ranged else blow_wear)
	if _move == &"" and _lurking:
		_play_once(PERCH_HIT, 0.08)


func _on_bough_broken() -> void:
	if place != Place.BOUGH:
		return
	Events.feedback_requested.emit(0.35, 0.0)
	_slip()
	resolve.apply_tale_action(resolve.max_resolve * bough_share)
	resolve.stun_for(FALL_UP - _clips.current_animation_position)


func _on_posture_broken() -> void:
	Events.creature_stunned.emit(data.id)
	if _move == FALL:
		return
	cancel_attack()
	match place:
		Place.BOUGH:
			_slip()
			resolve.stun_for(FALL_UP - _clips.current_animation_position)
		Place.GROUND when _move != HIT:
			_play_once(HIT, 0.16)


func _on_yielded() -> void:
	super.cancel_attack()
	Events.creature_yielded.emit(data.id)


func _on_resisting_again() -> void:
	if _move == YIELD:
		_move = &""


## Wren fades: he goes back up to wait for her.
func _on_actor_died(actor: Node) -> void:
	super._on_actor_died(actor)
	_ground_left = 0.0
	_wait = pause_max


func _on_hooks_broken() -> void:
	_hooks.broken = true


# --- Body -----------------------------------------------------------------------------------


## The clips carry the body metres away from the node: what can be struck goes with it.
func _follow_body() -> void:
	_body_box.global_position = _bone_point(CHEST)
	for n in FEET.size():
		_feet_boxes[n].global_position = _bone_point(FEET[n])


func _bone_point(bone: String) -> Vector3:
	return (_skeleton.global_transform * _skeleton.get_bone_global_pose(_bones[bone])).origin


## The importer may write "foot.L" as "foot_L".
func _find_bone(bone: String) -> int:
	var found := _skeleton.find_bone(bone)
	return found if found >= 0 else _skeleton.find_bone(bone.replace(".", "_"))


func _wren() -> Node3D:
	for node in get_tree().get_nodes_in_group(&"player"):
		if node.has_method("is_targetable_by_creatures") and not node.is_targetable_by_creatures():
			continue
		return node as Node3D
	return null
