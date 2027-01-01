## LimbHelpers: the shared roll and the half bones, on a small arm.
extends GdUnitTestSuite

const ARM := ["DEF-upper_arm.L", "DEF-forearm.L", "DEF-hand.L"]
const LENGTH := 0.25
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
	for i in ARM.size():
		_add(ARM[i], i - 1, LENGTH if i > 0 else 0.0)
	for n in range(1, 4):
		_add("DEF-upper_arm.tw%d.L" % n, 0, LENGTH * (n - 1) / 3.0)
		_add("DEF-forearm.tw%d.L" % n, 1, LENGTH * (n - 1) / 3.0)
	_add("DEF-elbow.L", 0, LENGTH)
	add_child(_skeleton)
	auto_free(_skeleton)
	assert_object(LimbHelpers.attach(_skeleton)).is_not_null()
	_probe = Probe.new()
	_skeleton.add_child(_probe)
	await get_tree().physics_frame


func _add(bone: String, parent: int, along: float) -> void:
	var i := _skeleton.add_bone(bone)
	_skeleton.set_bone_parent(i, parent)
	_skeleton.set_bone_rest(i, Transform3D(Basis.IDENTITY, Vector3.UP * along))
	_skeleton.reset_bone_pose(i)


func _turn(bone: String, axis: Vector3, degrees: float) -> void:
	_skeleton.set_bone_pose_rotation(
		_skeleton.find_bone(bone), Quaternion(axis, deg_to_rad(degrees))
	)
	await get_tree().physics_frame


func test_helpers_stay_at_rest_with_the_arm() -> void:
	await get_tree().physics_frame
	for bone: String in _probe.turns:
		assert_float(_probe.turns[bone].get_angle()).is_equal_approx(0.0, NEAR)
	assert_vector(_probe.places["DEF-elbow.L"]).is_equal_approx(
		Vector3.UP * LENGTH, Vector3.ONE * NEAR
	)


func test_forearm_takes_the_roll_of_the_hand_little_by_little() -> void:
	await _turn("DEF-hand.L", Vector3.UP, 90.0)
	for n in range(1, 4):
		var roll := LimbHelpers.roll(_probe.turns["DEF-forearm.tw%d.L" % n])
		assert_float(rad_to_deg(roll)).is_equal_approx(30.0 * n, 0.1)


func test_shoulder_end_undoes_the_roll_of_the_arm() -> void:
	await _turn("DEF-upper_arm.L", Vector3.UP, 60.0)
	assert_float(rad_to_deg(LimbHelpers.roll(_probe.turns["DEF-upper_arm.tw1.L"]))).is_equal_approx(
		-60.0, 0.1
	)
	assert_float(rad_to_deg(LimbHelpers.roll(_probe.turns["DEF-upper_arm.tw3.L"]))).is_equal_approx(
		-20.0, 0.1
	)


func test_elbow_turns_by_half_and_moves_outside_the_bend() -> void:
	await _turn("DEF-forearm.L", Vector3.RIGHT, 90.0)
	assert_float(rad_to_deg(_probe.turns["DEF-elbow.L"].get_angle())).is_equal_approx(45.0, 0.1)
	# The forearm swings toward +Z, so the outside of the elbow is up and toward -Z.
	var moved := _probe.places["DEF-elbow.L"] - Vector3.UP * LENGTH
	assert_float(moved.length()).is_equal_approx(0.006, 0.0001)
	assert_bool(moved.z < 0.0 and moved.y > 0.0).is_true()


func test_a_pure_roll_does_not_bend_the_elbow() -> void:
	await _turn("DEF-forearm.L", Vector3.UP, 80.0)
	assert_float(_probe.turns["DEF-elbow.L"].get_angle()).is_equal_approx(0.0, NEAR)


func test_old_skeleton_gets_no_helpers() -> void:
	var plain: Skeleton3D = auto_free(Skeleton3D.new())
	plain.add_bone("DEF-upper_arm.L")
	assert_object(LimbHelpers.attach(plain)).is_null()


func test_the_bend_always_takes_the_short_way() -> void:
	var turn := Quaternion(Vector3.RIGHT, 1.5)
	for same: Quaternion in [turn, -turn]:
		var bent := LimbHelpers.bend(same)
		assert_float(bent.w).is_greater_equal(0.0)
		assert_float(bent.get_angle()).is_equal_approx(1.5, 0.001)
