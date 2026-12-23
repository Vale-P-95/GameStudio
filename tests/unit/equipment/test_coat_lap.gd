extends GdUnitTestSuite
## CoatLap: the front of a coat follows the thigh only when it is raised.

const REST_HIP := Vector3(0.09, -0.2, 0.0)

var _skeleton: Skeleton3D


func before_test() -> void:
	_skeleton = auto_free(Skeleton3D.new())
	_bone("DEF-hips", "", Transform3D())
	# the thigh points down from the hips
	var down := Transform3D(Basis(Vector3.RIGHT, PI), REST_HIP)
	for side in ["L", "R"]:
		_bone("DEF-thigh." + side, "DEF-hips", down)
		_bone("DEF-shin." + side, "DEF-thigh." + side, Transform3D(Basis(), Vector3(0, 0.3, 0)))
		_bone("CLOTH-lap." + side, "DEF-hips", down)
		_bone("CLOTH-knee." + side, "DEF-shin." + side, Transform3D(Basis(), Vector3(0, -0.3, 0)))
		_bone("CLOTH-leg." + side, "DEF-thigh." + side, Transform3D())
	_skeleton.reset_bone_poses()
	add_child(_skeleton)


func _bone(bone_name: String, parent: String, rest: Transform3D) -> void:
	var bone := _skeleton.add_bone(bone_name)
	if parent != "":
		_skeleton.set_bone_parent(bone, _skeleton.find_bone(parent))
	_skeleton.set_bone_rest(bone, rest)


## Raises the left thigh forward by `degrees` and runs the modifier once.
func _raise(lap: CoatLap, degrees: float) -> void:
	var turned := Basis(Vector3.RIGHT, PI - deg_to_rad(degrees))
	_skeleton.set_bone_pose_rotation(
		_skeleton.find_bone("DEF-thigh.L"), turned.get_rotation_quaternion()
	)
	lap._process_modification_with_delta(0.016)


func _angle_to_thigh() -> float:
	var thigh := _skeleton.get_bone_global_pose(_skeleton.find_bone("DEF-thigh.L"))
	var lap := _skeleton.get_bone_global_pose(_skeleton.find_bone("CLOTH-lap.L"))
	return rad_to_deg(thigh.basis.y.angle_to(lap.basis.y))


func test_a_skeleton_without_helper_bones_gets_no_modifier() -> void:
	var bare: Skeleton3D = auto_free(Skeleton3D.new())
	bare.add_bone("DEF-hips")
	assert_object(CoatLap.attach(bare)).is_null()


func test_flexion_reads_a_raised_thigh() -> void:
	var lap := CoatLap.attach(_skeleton)
	_raise(lap, 90.0)
	var hips := _skeleton.get_bone_global_pose(0)
	var thigh := _skeleton.get_bone_global_pose(_skeleton.find_bone("DEF-thigh.L"))
	assert_float(CoatLap.flexion(hips, thigh)).is_equal_approx(90.0, 0.1)


func test_while_walking_the_cloth_stays_on_the_hips() -> void:
	var lap := CoatLap.attach(_skeleton)
	_raise(lap, 45.0)
	assert_float(_angle_to_thigh()).is_equal_approx(45.0, 0.1)


func test_when_crouched_the_cloth_lies_on_the_thigh_and_slims_it() -> void:
	var lap := CoatLap.attach(_skeleton)
	_raise(lap, 120.0)
	assert_float(_angle_to_thigh()).is_equal_approx(120.0 * (1.0 - CoatLap.DRAPE), 0.2)
	var slim := _skeleton.get_bone_pose_scale(_skeleton.find_bone("CLOTH-leg.L"))
	assert_vector(slim).is_equal_approx(
		Vector3(CoatLap.SLIM, 1.0, CoatLap.SLIM), Vector3.ONE * 0.001
	)


func test_the_other_leg_is_left_alone() -> void:
	var lap := CoatLap.attach(_skeleton)
	_raise(lap, 120.0)
	var other := _skeleton.get_bone_pose_scale(_skeleton.find_bone("CLOTH-leg.R"))
	assert_vector(other).is_equal_approx(Vector3.ONE, Vector3.ONE * 0.001)
