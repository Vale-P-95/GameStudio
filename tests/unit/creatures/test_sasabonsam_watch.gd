extends GdUnitTestSuite
## The sasabonsam on his bough: whom he notices, how the bough bends, where his moves leave him
## (design/bestiary/schede-dettaglio/cedar-deep.md).

const CLIPS: Array[StringName] = [
	&"PerchIdle", &"Ambush", &"AmbushIdle", &"Idle", &"s_dive", &"Descend", &"Climb"
]
const SEAT := Vector3(4.0, 12.0, -3.0)
const STEP := 0.1

var _watch: SasabonsamWatch
var _wren: Node3D


func before_test() -> void:
	_wren = auto_free(Node3D.new())
	add_child(_wren)
	_wren.add_to_group(&"player")
	_wren.global_position = Vector3(200.0, 0.0, 0.0)
	_watch = auto_free(SasabonsamWatch.new())
	_watch.bough = auto_free(Node3D.new())
	add_child(_watch.bough)
	add_child(_watch)
	_watch.global_position = SEAT
	_watch.set_physics_process(false)
	var model := _model()
	_watch.add_child(model)
	_watch.setup(model)


## A skeleton with his named bones and empty clips of one second.
func _model() -> Node3D:
	var model := Node3D.new()
	var skeleton := Skeleton3D.new()
	for bone: String in ["perch", "neck", "head"]:
		skeleton.add_bone(bone)
	model.add_child(skeleton)
	var library := AnimationLibrary.new()
	for clip in CLIPS:
		var animation := Animation.new()
		animation.length = 1.0
		library.add_animation(clip, animation)
	var player := AnimationPlayer.new()
	player.add_animation_library(&"", library)
	model.add_child(player)
	return model


func _wait(seconds: float) -> void:
	for i in roundi(seconds / STEP):
		_watch._watch(_wren, STEP)


func test_he_notices_wren_below_and_forgets_her_only_after_a_while() -> void:
	_wait(1.0)
	assert_bool(_watch.is_lurking()).is_false()
	# The distance is taken on the ground: his height does not hide her.
	_wren.global_position = Vector3(SEAT.x + _watch.notice_distance - 1.0, 0.0, SEAT.z)
	_wait(STEP)
	assert_bool(_watch.is_lurking()).is_true()
	_wren.global_position.x = SEAT.x + _watch.forget_distance + 1.0
	_wait(_watch.patience - 1.0)
	assert_bool(_watch.is_lurking()).is_true()
	_wait(2.0)
	assert_bool(_watch.is_lurking()).is_false()


func test_the_bough_sinks_under_his_weight() -> void:
	_watch.bend_bough(-0.3)
	var seat := _watch.bough.basis * (_watch.bough_along * _watch.seat_from_bark)
	assert_float(seat.y).is_equal_approx(-0.3, 0.01)


func test_a_dive_ends_on_the_land_and_a_climb_back_on_the_seat() -> void:
	var land := 1.7
	_watch.ground = func(_x: float, _z: float) -> float: return land
	var bottom := _after(&"s_dive")
	assert_float(bottom.y).is_equal_approx(land, 0.01)
	var forward := float(SasabonsamWatch.TRAVEL[&"s_dive"]["forward"])
	assert_float(bottom.z - SEAT.z).is_equal_approx(forward, 0.01)
	assert_bool(_watch.on_bough).is_false()
	assert_vector(_after(&"Climb")).is_equal_approx(SEAT, Vector3.ONE * 0.01)
	assert_bool(_watch.on_bough).is_true()


## Where he is once `clip` is over.
func _after(clip: StringName) -> Vector3:
	_watch.play_move(clip)
	_watch._on_clip_finished(clip)
	return _watch.global_position


func test_his_head_never_turns_past_his_neck() -> void:
	var limit := deg_to_rad(SasabonsamGaze.REACH)
	var behind := SasabonsamGaze.turn_between(Vector3.BACK, Vector3(1.0, 0.0, -0.5), limit)
	assert_float(behind.length()).is_equal_approx(limit, 0.001)
	var near := SasabonsamGaze.turn_between(Vector3.BACK, Vector3(0.1, 0.0, 1.0), limit)
	assert_float(near.length()).is_equal_approx(atan(0.1), 0.001)
