extends GdUnitTestSuite

const PUNT_POLE := "res://src/resources/weapons/punt_pole.tres"
const BILLHOOK := "res://src/resources/weapons/pole_billhook.tres"
const SLING := "res://src/resources/weapons/leather_sling.tres"
const CAP_MODEL := "res://assets/art/3d/weapons/parts/wpn_head_iron_cap.glb"

var _root: Node3D
var _rig: EquipmentRig
var _hand: Node3D
var _placeholder: Node3D


func before_test() -> void:
	_root = auto_free(Node3D.new())
	var skeleton := Skeleton3D.new()
	for bone in ["DEF-hips", "DEF-spine.003", "DEF-head", "DEF-hand.L"]:
		skeleton.add_bone(bone)
	_root.add_child(skeleton)
	_hand = Node3D.new()
	_root.add_child(_hand)
	_placeholder = Node3D.new()
	_hand.add_child(_placeholder)
	_rig = EquipmentRig.new()
	_rig.skeleton = skeleton
	_rig.hand_mount = _hand
	_rig.placeholder = _placeholder
	_root.add_child(_rig)
	add_child(_root)


func _weapons_in(parent: Node) -> int:
	return (
		parent
		. get_children()
		. filter(func(n: Node) -> bool: return n.is_in_group(WeaponVisual.GROUP))
		. size()
	)


func test_weapons_go_to_hand_back_and_hip() -> void:
	var stowed: Array[Weapon] = [load(BILLHOOK)]
	_rig.show_weapons(load(PUNT_POLE), stowed, load(SLING))
	assert_int(_weapons_in(_hand)).is_equal(1)
	assert_int(_weapons_in(_rig.slot(&"DEF-spine.003"))).is_equal(1)
	assert_int(_weapons_in(_rig.slot(&"DEF-hips"))).is_equal(1)
	assert_bool(_placeholder.visible).is_false()


func test_switching_weapons_does_not_pile_up_models() -> void:
	var stowed: Array[Weapon] = [load(BILLHOOK)]
	_rig.show_weapons(load(PUNT_POLE), stowed, load(SLING))
	var swapped: Array[Weapon] = [load(PUNT_POLE)]
	_rig.show_weapons(load(BILLHOOK), swapped, load(SLING))
	assert_int(_weapons_in(_hand)).is_equal(1)
	assert_int(_weapons_in(_rig.slot(&"DEF-spine.003"))).is_equal(1)
	assert_int(_weapons_in(_rig.slot(&"DEF-hips"))).is_equal(1)


func test_slot_follows_its_bone_and_is_reused() -> void:
	var back := _rig.slot(&"DEF-spine.003")
	assert_str(String(back.bone_name)).is_equal("DEF-spine.003")
	assert_object(_rig.slot(&"DEF-spine.003")).is_same(back)
	assert_object(_rig.slot(&"no-such-bone")).is_null()


func test_outfit_attaches_accessories_and_clears_them() -> void:
	var accessory := Accessory.new()
	accessory.id = &"test_cap"
	accessory.bone = &"DEF-head"
	accessory.scene = load(CAP_MODEL)
	var look := Outfit.new()
	look.accessories = [accessory]
	_rig.apply_outfit(look)
	assert_object(_rig.slot(&"DEF-head").get_node_or_null("test_cap")).is_not_null()
	_rig.apply_outfit(null)
	assert_object(_rig.slot(&"DEF-head").get_node_or_null("test_cap")).is_null()


func test_twin_tools_fill_both_hands() -> void:
	var family := WeaponFamily.new()
	family.id = &"twin"
	var twin := Weapon.new()
	twin.display_name = "Awl pair"
	twin.family = family
	twin.head = load("res://src/resources/weapons/parts/head_binder_awl.tres")
	twin.haft = load("res://src/resources/weapons/parts/haft_bone_grip.tres")
	twin.binding = load("res://src/resources/weapons/parts/binding_sinew_twist.tres")
	_rig.show_weapons(twin, [], null)
	assert_int(_weapons_in(_hand)).is_equal(1)
	assert_int(_weapons_in(_rig.slot(&"DEF-hand.L"))).is_equal(1)
	_rig.show_weapons(load(PUNT_POLE), [], null)
	assert_int(_weapons_in(_rig.slot(&"DEF-hand.L"))).is_equal(0)


func test_the_sling_in_the_hand_uses_its_own_model_and_loses_the_stone() -> void:
	var stone := Node3D.new()
	stone.name = EquipmentRig.SLING_STONE
	var root := Node3D.new()
	root.name = "HandSling"
	root.add_child(stone)
	stone.owner = root
	var scene := PackedScene.new()
	scene.pack(root)
	root.free()
	var sling: Weapon = (load(SLING) as Weapon).duplicate()
	var path := create_temp_dir("sling").path_join("hand.tscn")
	ResourceSaver.save(scene, path)
	sling.hand_scene_path = path
	_rig.show_sling_in_hand(sling)
	var held := _hand.find_child(EquipmentRig.SLING_STONE, true, false) as Node3D
	assert_object(held).is_not_null()
	_rig.show_stone_in_sling(false)
	assert_bool(held.visible).is_false()
	_rig.show_stone_in_sling(true)
	assert_bool(held.visible).is_true()


func test_aiming_swaps_the_hand_weapon_for_the_sling() -> void:
	var stowed: Array[Weapon] = []
	_rig.show_weapons(load(PUNT_POLE), stowed, load(SLING))
	var hip := _rig.slot(&"DEF-hips")
	_rig.show_sling_in_hand(load(SLING))
	var held := _hand.get_children().filter(
		func(n: Node) -> bool: return n.is_in_group(EquipmentRig.SLING_HAND_GROUP)
	)
	assert_int(held.size()).is_equal(1)
	for child in _hand.get_children() + hip.get_children():
		if child.is_in_group(WeaponVisual.GROUP):
			assert_bool(child.visible).is_false()
	_rig.show_sling_in_hand(null)
	for child in _hand.get_children() + hip.get_children():
		if child.is_in_group(WeaponVisual.GROUP):
			assert_bool(child.visible).is_true()


func test_a_stowed_weapon_rests_on_the_back_of_the_outfit_worn() -> void:
	var stowed: Array[Weapon] = [load(BILLHOOK)]
	_rig.show_weapons(null, stowed, null)
	var look := Outfit.new()
	look.back_depth = 0.3
	_rig.apply_outfit(look)
	var model := _rig.slot(&"DEF-spine.003").get_child(0) as Node3D
	# the back faces -Z, and the weapon runs along it
	assert_float(model.position.z).is_equal_approx(-0.3 - stowed[0].family.stow_lift, 0.001)
	assert_float(model.transform.basis.z.z).is_equal_approx(0.0, 0.001)
