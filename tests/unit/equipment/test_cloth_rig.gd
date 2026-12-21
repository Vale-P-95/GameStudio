extends GdUnitTestSuite
## ClothRig: mantles skinned to CLOTH-* chains get spring bones and arm colliders.

const CAPE := "res://src/resources/equipment/accessories/acc_oilskin_cape.tres"
const CAPELET := "res://src/resources/equipment/accessories/acc_scale_capelet.tres"
const SHAWL := "res://src/resources/equipment/accessories/acc_wool_shawl.tres"
const HAT := "res://src/resources/equipment/accessories/acc_oilskin_hat.tres"
const ARM_BONES := ["DEF-upper_arm.L", "DEF-upper_arm.R", "DEF-forearm.L", "DEF-forearm.R"]

var _root: Node3D
var _body: Skeleton3D


func before_test() -> void:
	_root = auto_free(Node3D.new())
	_body = Skeleton3D.new()
	for bone in ["DEF-hips", "DEF-spine.003", "DEF-head"] + ARM_BONES:
		_body.add_bone(bone)
	_body.set_bone_rest(
		_body.find_bone("DEF-upper_arm.L"), Transform3D(Basis(), Vector3(0.16, 1.3, 0.0))
	)
	_body.reset_bone_poses()
	_root.add_child(_body)
	add_child(_root)


func _cloth_skeleton(chains: int) -> Skeleton3D:
	var skeleton := Skeleton3D.new()
	skeleton.add_bone("CLOTH-root")
	for k in chains:
		var one := skeleton.add_bone("CLOTH-%d.1" % k)
		skeleton.set_bone_parent(one, 0)
		var two := skeleton.add_bone("CLOTH-%d.2" % k)
		skeleton.set_bone_parent(two, one)
		skeleton.set_bone_rest(two, Transform3D(Basis(), Vector3(0.0, 0.1, 0.0)))
	return skeleton


func test_chain_roots_lists_each_chain_once() -> void:
	var skeleton: Skeleton3D = auto_free(_cloth_skeleton(3))
	assert_array(Array(ClothRig.chain_roots(skeleton))).is_equal(
		["CLOTH-0.1", "CLOTH-1.1", "CLOTH-2.1"]
	)


func test_attach_builds_one_setting_per_chain_and_four_arm_colliders() -> void:
	var model := Node3D.new()
	model.add_child(_cloth_skeleton(8))
	_root.add_child(model)
	var settings := Accessory.new()
	var rig := ClothRig.attach(model, _body, settings)
	assert_object(rig).is_not_null()
	assert_int(rig.simulator.setting_count).is_equal(8)
	assert_float(rig.simulator.get_stiffness(0)).is_equal_approx(settings.cloth_stiffness, 0.001)
	assert_float(rig.simulator.get_end_bone_length(0)).is_equal_approx(0.1, 0.001)
	assert_int(rig.colliders().size()).is_equal(4)


func test_colliders_follow_the_arm_bones() -> void:
	var model := Node3D.new()
	model.add_child(_cloth_skeleton(2))
	_root.add_child(model)
	var rig := ClothRig.attach(model, _body, Accessory.new())
	var capsule: Node3D = rig.colliders()[&"DEF-upper_arm.L"]
	# centred half an upper arm (0.31 m) along the bone from its head at (0.16, 1.3, 0)
	assert_vector(capsule.global_position).is_equal_approx(
		Vector3(0.16, 1.455, 0.0), Vector3.ONE * 0.001
	)


func test_rigid_accessory_gets_no_cloth_rig() -> void:
	var hat: Accessory = load(HAT)
	var model: Node3D = auto_free(hat.scene.instantiate())
	assert_object(ClothRig.attach(model, _body, hat)).is_null()


func test_every_mantle_model_has_eight_cloth_chains() -> void:
	for path in [CAPE, CAPELET, SHAWL]:
		var accessory: Accessory = load(path)
		var model: Node3D = auto_free(accessory.scene.instantiate())
		var cloth := ClothRig.find_cloth_skeleton(model)
		assert_object(cloth).override_failure_message(path + " has no cloth skeleton").is_not_null()
		if cloth != null:
			assert_int(ClothRig.chain_roots(cloth).size()).is_equal(8)
