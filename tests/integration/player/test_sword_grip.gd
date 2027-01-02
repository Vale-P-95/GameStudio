extends GdUnitTestSuite
## The hand of the realistic Wren on the sword: the fingers follow the hilt, and the sword in the
## sheath is where the hand takes it.

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"
const GAUGE := "DEF-f_middle.02.R"

var _player: Player
var _wren: RealWren
## Bones as drawn: outside of this signal the skeleton shows the clip without its modifiers.
var _finger := Quaternion.IDENTITY
var _hand := Transform3D.IDENTITY


func before_test() -> void:
	_player = scene_runner(TEST_RANGE).find_child("Player")
	_player.read_device_input = false
	_wren = _player.real_wren
	_wren.skeleton.skeleton_updated.connect(_read_pose)
	await PhysicsTicks.run(self, 20)


func _read_pose() -> void:
	var skeleton := _wren.skeleton
	_finger = skeleton.get_bone_pose_rotation(skeleton.find_bone(GAUGE))
	_hand = skeleton.global_transform
	_hand *= skeleton.get_bone_global_pose(skeleton.find_bone("DEF-hand.R"))


func _wanted(grip: String) -> Quaternion:
	return SwordGrip._turn(SwordGrip.DATA.data[grip]["dita"][GAUGE])


func test_standing_the_fingers_hold_the_lowered_hilt() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 120)
	assert_float(_finger.angle_to(_wanted("bassa"))).is_less(0.02)


func test_in_a_blow_the_fingers_hold_the_hilt_firm() -> void:
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 120)
	_player.input.attack_heavy_pressed = true
	await PhysicsTicks.run(self, 30)
	assert_float(_finger.angle_to(_wanted("ferma"))).is_less(0.02)


func test_without_the_sword_the_hand_is_the_one_of_the_clip() -> void:
	assert_float(_wren._grip.held).is_equal(0.0)
	assert_float(_finger.angle_to(_wanted("bassa"))).is_greater(0.3)


func test_drawn_from_the_sheath_the_sword_stays_in_the_fist() -> void:
	_player.weapon_drawn = true
	for tick in 34:
		await get_tree().physics_frame
		if tick < 20:
			continue
		assert_bool(_wren._sheathed_sword.visible).is_true()
		var held := _hand * _wren._grip.firm
		var gap := held.origin.distance_to(_wren._sheathed_sword.global_position)
		assert_float(gap).is_less(0.015)
