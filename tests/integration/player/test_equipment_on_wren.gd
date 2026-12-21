extends GdUnitTestSuite

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	await PhysicsTicks.run(self, 5)


func test_active_weapon_model_rides_in_the_hand() -> void:
	var models := _player.weapon_pivot.get_children().filter(
		func(n: Node) -> bool: return n.is_in_group(WeaponVisual.GROUP)
	)
	assert_int(models.size()).is_equal(1)
	assert_bool(_player.weapon_pivot.get_node("PoleMesh").visible).is_false()


func test_switching_moves_the_other_pole_to_the_back() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var back := rig.slot(rig.back_bone)
	var first: String = back.get_child(0).name
	_player.input.switch_weapon_pressed = true
	await PhysicsTicks.run(self, 3)
	assert_str(String(back.get_child(back.get_child_count() - 1).name)).is_not_equal(first)


func test_default_look_carries_the_binders_kit() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	assert_object(rig.slot(&"DEF-hips").get_node_or_null("binders_kit")).is_not_null()
	assert_object(rig.body_mesh().get_surface_override_material(0)).is_null()


func test_each_coat_variant_dyes_the_body_and_adds_its_gear() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var gear := {"water": "oilskin_hat", "fever": "bark_mask", "cold": "fur_cap"}
	for variant: String in gear:
		var look: Outfit = load("res://src/resources/equipment/outfits/outfit_%s.tres" % variant)
		rig.apply_outfit(look)
		var material := rig.body_mesh().get_surface_override_material(0) as BaseMaterial3D
		assert_object(material).override_failure_message(variant).is_not_null()
		assert_object(material.albedo_texture).is_same(look.body_texture)
		var head := rig.slot(&"DEF-head")
		assert_object(head.get_node_or_null(String(gear[variant]))).is_not_null()
		assert_int(head.get_child_count()).override_failure_message(variant).is_equal(1)
