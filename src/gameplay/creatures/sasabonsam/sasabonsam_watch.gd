## The sasabonsam on his bough (design/bestiary/schede-dettaglio/cedar-deep.md): he sits so still
## that only his toes and his head move, goes flat and silent when Wren walks below, and keeps his
## face on her. The bough bends and answers to every move of his weight.
##
## The model hangs from `perch_height` above the ground: the clips that leave the bough or climb
## back end that far below or above, and `play_move` moves the node by that much when they stop.
class_name SasabonsamWatch
extends StaticBody3D

signal noticed
signal lost_her
signal move_finished(clip: StringName)

const PERCHED := &"PerchIdle"
const AMBUSH := &"Ambush"
const LURKING := &"AmbushIdle"
const GROUNDED := &"Idle"
const LOOPS: Array[StringName] = [
	&"PerchIdle", &"AmbushIdle", &"Idle", &"Walk", &"TiredIdle", &"TiredWalk"
]
## From the top of the bark to the ground, as the clips are written (CADUTA in
## tools/creature_pipeline/clip_sasabonsam.py), metres.
const PERCH_HEIGHT := 9.55
## Moves that change place: metres forward (+Z) and up at the end, and the seconds between which
## he is in the air, where a slope of the ground can be made up unseen.
const TRAVEL: Dictionary[StringName, Dictionary] = {
	&"s_dive": {"forward": 3.89, "up": -PERCH_HEIGHT, "from": 0.7, "to": 1.85},
	&"Descend": {"forward": 0.2, "up": -PERCH_HEIGHT, "from": 2.9, "to": 3.28},
	&"Climb": {"forward": 0.0, "up": PERCH_HEIGHT, "from": 0.9, "to": 1.1},
	&"Fall": {"forward": 1.62, "up": -PERCH_HEIGHT, "from": 0.2, "to": 1.4},
}
const PERCH_BONE := "perch"

## Metres on the ground at which he notices Wren, and past which he forgets her.
@export var notice_distance: float = 22.0
@export var forget_distance: float = 30.0
## Seconds he stays flat after she is gone.
@export var patience: float = 4.0
## Metres from the bark of the trunk to his seat, along the bough.
@export var seat_from_bark: float = 2.6

## The bough under him: it turns around the point where it leaves the trunk.
var bough: Node3D
## Towards the tip of the bough, in the world.
var bough_along := Vector3.RIGHT
## Height of the land, Callable(x, z) -> metres, for the moves that reach it.
var ground := Callable()
var on_bough := true

var _clips: AnimationPlayer
var _skeleton: Skeleton3D
var _gaze: SasabonsamGaze
var _perch := -1
var _bough_rest := Basis.IDENTITY
var _lurking := false
var _gone := 0.0
var _move := &""
var _seat := Vector3.ZERO
var _move_from := Vector3.ZERO
## What the land and the seat ask beyond the travel written in the clip, metres.
var _slack := Vector3.ZERO


## Takes the model already in the tree under him.
func setup(model: Node3D) -> void:
	_clips = model.find_children("*", "AnimationPlayer", true, false)[0]
	_skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	_perch = _skeleton.find_bone(PERCH_BONE)
	for clip in LOOPS:
		if _clips.has_animation(clip):
			_clips.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_clips.animation_finished.connect(_on_clip_finished)
	_gaze = SasabonsamGaze.new()
	_gaze.name = "Gaze"
	_skeleton.add_child(_gaze)
	if bough != null:
		_bough_rest = bough.basis
	_seat = global_position
	_clips.play(PERCHED)


func _physics_process(delta: float) -> void:
	if _clips == null:
		return
	if _move != &"":
		_follow_ground()
		return
	var wren := get_tree().get_first_node_in_group(&"player") as Node3D
	if on_bough:
		_watch(wren, delta)


func _process(_delta: float) -> void:
	if bough == null or _skeleton == null or not on_bough:
		return
	var sag := _skeleton.get_bone_pose_position(_perch).y - _skeleton.get_bone_rest(_perch).origin.y
	bend_bough(sag)


## Turns the bough so that his seat goes `sag` metres up (negative: down).
func bend_bough(sag: float) -> void:
	var side := bough_along.cross(Vector3.UP).normalized()
	bough.basis = Basis(side, atan2(sag, seat_from_bark)) * _bough_rest


func is_lurking() -> bool:
	return _lurking


## Plays a clip once; the moves of TRAVEL also carry him to where they end.
func play_move(clip: StringName, blend := 0.15) -> void:
	_move = clip
	_move_from = global_position
	_slack = Vector3.ZERO
	if TRAVEL.has(clip):
		var end := global_position + _travel(clip)
		if float(TRAVEL[clip]["up"]) > 0.0:
			_slack = _seat - end
		elif ground.is_valid():
			_slack.y = float(ground.call(end.x, end.z)) - end.y
	_gaze.target = null
	_clips.play(clip, blend)


## Notices Wren, waits for her, forgets her. `delta` in seconds.
func _watch(wren: Node3D, delta: float) -> void:
	var near := wren != null and _on_the_ground(wren) < notice_distance
	if near and not _lurking:
		_lurking = true
		_gone = 0.0
		_clips.play(AMBUSH, 0.35)
		_gaze.target = wren
		noticed.emit()
		return
	if not _lurking:
		return
	var far := wren == null or _on_the_ground(wren) > forget_distance
	_gone = _gone + delta if far else 0.0
	if _gone > patience:
		_lurking = false
		_gaze.target = null
		_clips.play(PERCHED, 1.2)
		lost_her.emit()


func _on_the_ground(node: Node3D) -> float:
	var to := node.global_position - global_position
	return Vector2(to.x, to.z).length()


## Metres the clip carries him, in the world.
func _travel(clip: StringName) -> Vector3:
	var way := TRAVEL[clip]
	return global_basis.z * float(way["forward"]) + Vector3.UP * float(way["up"])


## The land under the bough is never exactly PERCH_HEIGHT below: the difference goes into the air.
func _follow_ground() -> void:
	if not TRAVEL.has(_move):
		return
	var way := TRAVEL[_move]
	var share := smoothstep(float(way["from"]), float(way["to"]), _clips.current_animation_position)
	global_position = _move_from + _slack * share


func _on_clip_finished(clip: StringName) -> void:
	if clip == AMBUSH and _move == &"":
		_clips.play(LURKING, 0.3)
		return
	if clip != _move:
		return
	_move = &""
	if TRAVEL.has(clip):
		global_position = _move_from + _slack + _travel(clip)
		on_bough = float(TRAVEL[clip]["up"]) > 0.0
	_lurking = false
	# The first pose of the next clip is the last of this one: no blend across the change of place.
	_clips.play(PERCHED if on_bough else GROUNDED, 0.0)
	_clips.advance(0.0)
	_skeleton.force_update_all_bone_transforms()
	move_finished.emit(clip)
