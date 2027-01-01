## LimbCorrectives: which corrective shapes a bent joint turns on, and how much.
extends GdUnitTestSuite

const NEAR := 0.01
const HINGE := {
	"zone": "gomito",
	"bone": "DEF-forearm",
	"axis": [1.0, 0.0, 0.0],
	"along": [0.0, -1.0, 0.0],
	"angles": [60.0, 90.0, 140.0],
	"shapes": ["cor_gomito_60", "cor_gomito_90", "cor_gomito_140"],
}
## Two poses, at rest and one radian away: the weight is the angle in radians.
const BALL := {
	"along": [0.0, -1.0, 0.0],
	"centres": [[0.0, -1.0, 0.0], [0.0, -0.5403023, -0.841471]],
	"inverse": [[0.0, 1.0], [1.0, 0.0]],
}


func _bent(degrees: float) -> Basis:
	return Basis(Vector3.RIGHT, deg_to_rad(degrees))


func _weights(degrees: float) -> Array:
	return Array(LimbCorrectives.hinge_weights(HINGE, _bent(degrees)))


func _near(found: Array, expected: Array) -> void:
	assert_int(found.size()).is_equal(expected.size())
	for i in expected.size():
		assert_float(found[i]).is_equal_approx(expected[i], NEAR)


func test_a_straight_elbow_uses_no_shape() -> void:
	_near(_weights(0.0), [0.0, 0.0, 0.0])


func test_an_elbow_bent_the_wrong_way_uses_no_shape() -> void:
	_near(_weights(-40.0), [0.0, 0.0, 0.0])


func test_between_two_angles_the_shapes_share_the_work() -> void:
	_near(_weights(30.0), [0.5, 0.0, 0.0])
	_near(_weights(90.0), [0.0, 1.0, 0.0])
	_near(_weights(115.0), [0.0, 0.5, 0.5])


func test_past_the_last_angle_the_last_shape_stays_on() -> void:
	_near(_weights(150.0), [0.0, 0.0, 1.0])


func test_a_ball_joint_reads_where_the_limb_points() -> void:
	_near(Array(LimbCorrectives.ball_weights(BALL, Vector3.DOWN)), [0.0])
	var half := Vector3(0.0, -cos(0.5), -sin(0.5))
	_near(Array(LimbCorrectives.ball_weights(BALL, half)), [0.5])


func test_a_ball_joint_never_goes_past_its_limit() -> void:
	_near(Array(LimbCorrectives.ball_weights(BALL, Vector3.UP)), [LimbCorrectives.HIGHEST])


func test_a_skeleton_without_shapes_gets_no_modifier() -> void:
	var skeleton: Skeleton3D = auto_free(Skeleton3D.new())
	skeleton.add_bone("DEF-forearm.L")
	assert_object(LimbCorrectives.attach(skeleton, {"zones": [HINGE]})).is_null()


func test_bending_the_bone_turns_on_the_shape_of_the_mesh() -> void:
	var skeleton := Skeleton3D.new()
	skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	skeleton.add_bone("DEF-forearm.L")
	var skin := MeshInstance3D.new()
	skin.mesh = _mesh_with_shape("cor_gomito_90_L")
	skeleton.add_child(skin)
	add_child(skeleton)
	auto_free(skeleton)
	assert_object(LimbCorrectives.attach(skeleton, {"zones": [HINGE]})).is_not_null()
	skeleton.set_bone_pose_rotation(0, Quaternion(Vector3.RIGHT, PI / 2.0))
	await get_tree().physics_frame
	await get_tree().physics_frame
	assert_float(skin.get_blend_shape_value(0)).is_equal_approx(1.0, NEAR)


func _mesh_with_shape(shape: String) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.add_blend_shape(shape)
	var points := PackedVector3Array([Vector3.ZERO, Vector3.RIGHT, Vector3.UP])
	var normals := PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	var moved := []
	moved.resize(3)
	moved[0] = points
	moved[1] = normals
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [moved])
	return mesh
