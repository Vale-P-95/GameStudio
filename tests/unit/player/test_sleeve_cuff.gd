## SleeveCuff: rolled cuffs bend with the forearm without being wrung by it.
extends GdUnitTestSuite

const LENGTH := 0.25
const SEAT := Vector3(0.02, 0.06, 0.0)
const NEAR := 0.001


## Records the poses the skin would get.
class Probe:
	extends SkeletonModifier3D
	var turns: Dictionary[String, Quaternion] = {}
	var places: Dictionary[String, Vector3] = {}

	func _process_modification_with_delta(_delta: float) -> void:
		var skeleton := get_skeleton()
		for i in skeleton.get_bone_count():
			turns[skeleton.get_bone_name(i)] = skeleton.get_bone_pose_rotation(i)
			places[skeleton.get_bone_name(i)] = skeleton.get_bone_pose_position(i)


var _skeleton: Skeleton3D
var _probe: Probe


func before_test() -> void:
	_skeleton = Skeleton3D.new()
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	for side: String in ["L", "R"]:
		var upper := _add("DEF-upper_arm." + side, -1, Vector3.ZERO)
		var fore := _add("DEF-forearm." + side, upper, Vector3.UP * LENGTH)
		_add("DEF-forearm.tw1." + side, fore, Vector3.ZERO)
		_add("DEF-cuff." + side, upper, Vector3.UP * LENGTH + SEAT)
	add_child(_skeleton)
	auto_free(_skeleton)
	assert_object(SleeveCuff.attach(_skeleton)).is_not_null()
	_probe = Probe.new()
	_skeleton.add_child(_probe)
	await get_tree().physics_frame


func _add(bone: String, parent: int, at: Vector3) -> int:
	var i := _skeleton.add_bone(bone)
	_skeleton.set_bone_parent(i, parent)
	_skeleton.set_bone_rest(i, Transform3D(Basis.IDENTITY, at))
	_skeleton.reset_bone_pose(i)
	return i


func _turn(bone: String, turn: Quaternion) -> void:
	_skeleton.set_bone_pose_rotation(_skeleton.find_bone(bone), turn)
	await get_tree().physics_frame


func test_cuff_rests_with_the_arm() -> void:
	await get_tree().physics_frame
	assert_float(_probe.turns["DEF-cuff.R"].get_angle()).is_equal_approx(0.0, NEAR)
	assert_vector(_probe.places["DEF-cuff.R"]).is_equal_approx(
		Vector3.UP * LENGTH + SEAT, Vector3.ONE * NEAR
	)


func test_right_cuff_takes_the_bend_and_not_the_roll() -> void:
	var bent := Quaternion(Vector3.RIGHT, deg_to_rad(60.0))
	await _turn("DEF-forearm.R", bent * Quaternion(Vector3.UP, deg_to_rad(90.0)))
	assert_float(_probe.turns["DEF-cuff.R"].angle_to(bent)).is_equal_approx(0.0, NEAR)


func test_left_cuff_follows_part_of_the_roll_of_the_bracer() -> void:
	await _turn("DEF-forearm.L", Quaternion(Vector3.UP, deg_to_rad(50.0)))
	assert_float(rad_to_deg(LimbHelpers.roll(_probe.turns["DEF-cuff.L"]))).is_equal_approx(
		50.0 * SleeveCuff.ROLL["L"], 0.1
	)


func test_cuff_stays_centred_on_the_flesh_when_it_rolls() -> void:
	var turn := Quaternion(Vector3.UP, deg_to_rad(90.0))
	await _turn("DEF-forearm.tw1.R", turn)
	assert_vector(_probe.places["DEF-cuff.R"]).is_equal_approx(
		Vector3.UP * LENGTH + turn * SEAT, Vector3.ONE * NEAR
	)


func test_skeleton_without_cuffs_gets_nothing() -> void:
	var plain: Skeleton3D = auto_free(Skeleton3D.new())
	plain.add_bone("DEF-forearm.L")
	assert_object(SleeveCuff.attach(plain)).is_null()
