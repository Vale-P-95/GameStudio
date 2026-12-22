extends GdUnitTestSuite
## The leprechaun at his bench (I-114): the tap falls on the blow, the hammer changes hands
## where the clip says, and a talk ends with him back at work.

const TICK := 1.0 / 60.0
## How far the face of the hammer may be from the sole when it lands, metres.
const LANDS_WITHIN := 0.004
const SOLE := Vector3(-0.012, 0.412, 0.285)

var _cobbler: CobblerAtWork
var _clips: AnimationPlayer


func before_test() -> void:
	_cobbler = CobblerAtWork.new()
	add_child(auto_free(_cobbler))
	_cobbler.set_process(false)
	_clips = _cobbler.find_children("*", "AnimationPlayer", true, false)[0]
	_clips.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL


func _advance(seconds: float) -> int:
	var blows := [0]
	var count := func() -> void: blows[0] += 1
	_cobbler.struck.connect(count)
	for tick in roundi(seconds / TICK):
		_clips.advance(TICK)
		_cobbler._process(TICK)
	_cobbler.struck.disconnect(count)
	return blows[0]


func _hammer() -> Node3D:
	return _cobbler.find_children("Hammer", "MeshInstance3D", true, false)[0]


func test_six_blows_are_heard_in_each_round_of_the_clip() -> void:
	_advance(0.1)
	assert_int(_advance(_clips.get_animation(&"Hammer").length)).is_equal(6)


func test_a_blow_is_found_across_the_seam_of_the_loop() -> void:
	assert_bool(CobblerAtWork.lands_between(4.5, 0.01)).is_true()
	assert_bool(CobblerAtWork.lands_between(0.01, 0.5)).is_false()
	assert_bool(CobblerAtWork.lands_between(0.55, 0.57)).is_true()


func test_the_hammer_lands_on_the_sole_at_every_blow() -> void:
	var skeleton: Skeleton3D = _cobbler.find_children("*", "Skeleton3D", true, false)[0]
	_advance(0.3)
	for blow in CobblerAtWork.BLOWS:
		_clips.seek(blow, true)
		skeleton.force_update_all_bone_transforms()
		var fist := _hammer().get_parent() as BoneAttachment3D
		fist.on_skeleton_update()
		var face := _hammer().global_transform * CobblerAtWork.HAMMER_FACE
		assert_float(face.distance_to(_cobbler.to_global(SOLE))).is_less(LANDS_WITHIN)


func test_he_lays_the_hammer_down_to_talk_and_picks_it_up_after() -> void:
	_cobbler.attend()
	assert_str(_cobbler.current_clip()).is_equal("HammerDown")
	assert_bool(_cobbler.holds_hammer()).is_true()
	_advance(1.4)
	assert_str(_cobbler.current_clip()).is_equal("Talk")
	assert_bool(_cobbler.holds_hammer()).is_false()
	assert_int(_cobbler.process_mode).is_equal(Node.PROCESS_MODE_ALWAYS)
	_cobbler.resume()
	assert_str(_cobbler.current_clip()).is_equal("HammerBow")
	_advance(4.2)
	assert_str(_cobbler.current_clip()).is_equal("Hammer")
	assert_bool(_cobbler.holds_hammer()).is_true()


func test_a_talk_cut_short_still_puts_the_hammer_back_in_his_hand() -> void:
	_cobbler.attend()
	_advance(0.3)
	_cobbler.resume()
	_advance(3.0)
	assert_str(_cobbler.current_clip()).is_equal("Hammer")
	assert_bool(_cobbler.holds_hammer()).is_true()
