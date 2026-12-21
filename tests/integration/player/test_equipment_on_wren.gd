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


func test_land_wear_lays_over_any_coat_and_cleans_off() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var coat: Outfit = load("res://src/resources/equipment/outfits/outfit_water.tres")
	var wear: CoatWear = load("res://src/resources/equipment/wear/wear_stillmere.tres")
	rig.apply_outfit(coat)
	rig.apply_wear(wear)
	var material := rig.body_mesh().get_surface_override_material(0) as BaseMaterial3D
	assert_bool(material.detail_enabled).is_true()
	assert_object(material.detail_albedo).is_same(wear.albedo)
	assert_object(material.detail_mask).is_same(wear.mask)
	assert_object(material.albedo_texture).is_same(coat.body_texture)
	rig.apply_wear(null)
	material = rig.body_mesh().get_surface_override_material(0) as BaseMaterial3D
	assert_bool(material.detail_enabled).is_false()


func test_wear_alone_keeps_the_default_colours() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var base := rig.body_mesh().get_active_material(0) as BaseMaterial3D
	rig.apply_wear(load("res://src/resources/equipment/wear/wear_floe.tres"))
	var material := rig.body_mesh().get_surface_override_material(0) as BaseMaterial3D
	assert_object(material.albedo_texture).is_same(base.albedo_texture)
	assert_bool(material.detail_enabled).is_true()


func test_a_quick_tool_shows_in_the_off_hand_only_during_the_gesture() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var hand := rig.slot(rig.off_hand_bone)
	var held := func() -> Array:
		return hand.get_children().filter(
			func(n: Node) -> bool: return n.is_in_group(EquipmentRig.QUICK_TOOL_GROUP)
		)
	await PhysicsTicks.run(self, 15)  # land first: tools start from the ground
	_player.input.tool_pressed = 3
	await PhysicsTicks.run(self, 2)
	_player.input.tool_pressed = -1
	assert_int(_player.state).is_equal(Player.State.TOOL)
	var models: Array = held.call()
	assert_int(models.size()).is_equal(1)
	if models.size() == 1:
		assert_str(String(models[0].name)).is_equal("Tool_bandage")
	await PhysicsTicks.run(self, ceili(_player.belt.tool_at(3).gesture_time * 60.0) + 5)
	assert_int(_player.state).is_not_equal(Player.State.TOOL)
	await PhysicsTicks.run(self, 1)
	assert_int(held.call().size()).is_equal(0)


func test_every_quick_tool_has_a_hand_model() -> void:
	for id: String in ["bait", "smoke", "cucumber", "bandage"]:
		var tool: QuickToolData = load("res://src/resources/tools/%s.tres" % id)
		assert_object(tool.hand_model).override_failure_message(id).is_not_null()
