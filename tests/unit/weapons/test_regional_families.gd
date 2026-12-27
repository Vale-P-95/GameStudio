extends GdUnitTestSuite
## The land weapons of the mauls, flails, hooks, twin tools and crossbows: numbers, what shows in
## the hand and how they ride on the back (design/mechanics/armi-oggetti-valuta.md §4, §15).

const DIR := "res://src/resources/weapons/regional/"
const FAMILIES: Array[String] = ["maul", "flail", "hook", "twin", "crossbow"]
const PER_LAND := 30
## The marking maul, the line-caster and the parted dividers, from the hidden caches.
const FROM_CACHES := 3


func _weapon(id: String) -> Weapon:
	return load(DIR + id + ".tres")


func _rig() -> EquipmentRig:
	var skeleton: Skeleton3D = auto_free(Skeleton3D.new())
	for bone in ["DEF-hips", "DEF-spine.003", "DEF-hand.L", "DEF-hand.R"]:
		skeleton.add_bone(bone)
	var hand := Node3D.new()
	skeleton.add_child(hand)
	add_child(skeleton)
	var rig: EquipmentRig = auto_free(EquipmentRig.new())
	rig.skeleton = skeleton
	rig.hand_mount = hand
	return rig


func test_every_land_weapon_of_the_five_families_is_valid() -> void:
	var count := 0
	for file in DirAccess.get_files_at(DIR):
		var name := file.trim_suffix(".remap")
		if name.get_extension() != "tres":
			continue
		var weapon := _weapon(name.get_basename())
		if not FAMILIES.has(String(weapon.family.id)):
			continue
		count += 1
		assert_array(weapon.validate()).override_failure_message(name).is_empty()
		assert_bool(weapon.shows_hero()).override_failure_message(name).is_true()
		assert_object(weapon.stow_holder).override_failure_message(name).is_not_null()
		assert_float(weapon.compute_stats().damage).is_greater(0.0)
	assert_int(count).is_equal(PER_LAND * 3 + FROM_CACHES)


func test_flail_in_the_hand_has_a_swinging_chain_and_on_the_back_a_still_one() -> void:
	var weapon := _weapon("vales_spiked_ball")
	var held: Node3D = auto_free(WeaponVisual.build(weapon, true))
	var stowed: Node3D = auto_free(WeaponVisual.build(weapon))
	add_child(held)
	add_child(stowed)
	assert_object((held.get_child(0) as SlingSwing).simulator).is_not_null()
	assert_bool(stowed.get_child(0) is SlingSwing).is_false()


func test_twin_tools_ride_as_a_mirrored_pair_with_their_straps() -> void:
	var rig := _rig()
	var stowed: Array[Weapon] = [_weapon("floe_awl")]
	rig.show_weapons(null, stowed, null)
	var pair := rig.slot(&"DEF-spine.003").get_children()
	assert_int(pair.size()).is_equal(2)
	var first := (pair[0] as Node3D).transform
	var second := (pair[1] as Node3D).transform
	assert_float(second.origin.x).is_equal_approx(-first.origin.x, 0.001)
	assert_float(second.origin.y).is_equal_approx(first.origin.y, 0.001)
	assert_float(second.basis.determinant()).is_greater(0.0)
	for model in pair:
		assert_object(model.get_node_or_null("Holder")).is_not_null()


func test_the_parted_dividers_are_two_different_halves_in_hand_and_on_the_back() -> void:
	var weapon := _weapon("scrivenhold_parted_dividers")
	var paths: Array[String] = []
	for in_hand: bool in [true, false]:
		for second: bool in [false, true]:
			var half: Node3D = auto_free(WeaponVisual.build(weapon, in_hand, second))
			var model: Node3D = half if half.scene_file_path != "" else half.get_child(0)
			paths.append(model.scene_file_path)
	assert_str(paths[0]).ends_with("parted_dividers.glb")
	assert_str(paths[1]).ends_with("parted_dividers_off.glb")
	assert_array(paths.slice(2)).is_equal(paths.slice(0, 2))


func test_the_other_twin_tools_are_the_same_in_both_hands() -> void:
	assert_object(_weapon("floe_awl").off_hand_scene).is_null()


func test_one_stowed_maul_is_one_model() -> void:
	var rig := _rig()
	var stowed: Array[Weapon] = [_weapon("floe_stone_hammer")]
	rig.show_weapons(null, stowed, null)
	assert_int(rig.slot(&"DEF-spine.003").get_child_count()).is_equal(1)


func test_crossbow_loses_its_bolt_with_the_shot_and_gets_it_back_after_the_reload() -> void:
	var visual: CrossbowVisual = auto_free(
		_weapon("floe_hunting_crossbow").hand_scene.instantiate()
	)
	add_child(visual)
	assert_bool(visual.is_loaded()).is_true()
	visual.follow(true, true, 2.0, 0.1)
	assert_bool(visual.is_loaded()).is_false()
	assert_float(visual.draw).is_equal(0.0)
	visual.follow(true, true, 2.0, 1.0)
	assert_float(visual.draw).is_equal_approx(0.5, 0.001)
	visual.follow(false, true, 2.0, 1.1)
	assert_bool(visual.is_loaded()).is_true()


func test_crossbow_without_bolts_left_shows_an_empty_rail() -> void:
	var visual: CrossbowVisual = auto_free(_weapon("vales_light_crossbow").hand_scene.instantiate())
	add_child(visual)
	visual.follow(false, false, 2.0, 0.1)
	assert_bool(visual.is_loaded()).is_false()


## The rail of a model lies on the side of the palm: without half a turn it is held upside down.
func test_crossbows_are_held_upright() -> void:
	var seen := 0
	var paths: Array[String] = ["res://src/resources/weapons/hunting_crossbow.tres"]
	for file in DirAccess.get_files_at(DIR):
		if file.contains(".tres"):
			paths.append(DIR + file.trim_suffix(".remap"))
	for path in paths:
		var weapon: Weapon = load(path)
		if weapon.family.id != &"crossbow":
			continue
		seen += 1
		assert_float(weapon.hero_roll_degrees).override_failure_message(path).is_equal(180.0)
		assert_float(weapon.stow_roll_degrees).override_failure_message(path).is_equal(180.0)
	assert_int(seen).is_greater(18)
