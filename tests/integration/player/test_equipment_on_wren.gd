extends GdUnitTestSuite

const WATER_COAT := "res://src/resources/equipment/outfits/outfit_water.tres"

const MARSH_WEAR := "res://src/resources/equipment/wear/wear_stillmere.tres"

const TEST_RANGE := "res://src/levels/test_range/test_range.tscn"

var _runner: GdUnitSceneRunner
var _player: Player


func before_test() -> void:
	_runner = scene_runner(TEST_RANGE)
	_player = _runner.find_child("Player")
	_player.read_device_input = false
	await PhysicsTicks.run(self, 5)


func after_test() -> void:
	OldWren.restore()


## Same test scene again, on the body that still has the paused moves.
func _reload_as_old_wren() -> void:
	_runner.scene().free()
	OldWren.use()
	await before_test()


func test_active_weapon_model_rides_in_the_hand_once_drawn() -> void:
	var held := func() -> Array:
		return _player.weapon_pivot.get_children().filter(
			func(n: Node) -> bool:
				return n.is_in_group(WeaponVisual.GROUP) and not n.is_queued_for_deletion()
		)
	# Wren starts with free hands: the weapon comes out when the player asks.
	assert_int(held.call().size()).is_equal(0)
	assert_bool(_player.weapon_pivot.get_node("PoleMesh").visible).is_false()
	_player.weapon_drawn = true
	await PhysicsTicks.run(self, 2)
	assert_int(held.call().size()).is_equal(1)
	_player.weapon_drawn = false
	await PhysicsTicks.run(self, 2)
	assert_int(held.call().size()).is_equal(0)


func test_switching_moves_the_other_pole_to_the_back() -> void:
	# The realistic Wren carries one sword only.
	assert_int(_player.stats.melee_weapons.size()).is_equal(1)
	# PAUSED MOVE: bring back to the realistic Wren when the second weapon returns.
	await _reload_as_old_wren()
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var back := rig.slot(rig.back_bone)
	var first: String = back.get_child(0).name
	_player.input.switch_weapon_pressed = true
	await PhysicsTicks.run(self, 3)
	assert_str(String(back.get_child(back.get_child_count() - 1).name)).is_not_equal(first)


func test_default_look_is_the_dressed_binder() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	_assert_dressed(rig, "default")
	var paint := rig.outfit_body().get_surface_override_material(0) as ShaderMaterial
	assert_object(paint.shader).is_same(WrenLook.BODY)


func test_each_coat_variant_dresses_wren_in_its_own_body() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var meshes := {}
	for variant: String in ["default", "laced", "water", "fever", "cold"]:
		var look: Outfit = load("res://src/resources/equipment/outfits/outfit_%s.tres" % variant)
		rig.apply_outfit(look)
		await get_tree().process_frame
		_assert_dressed(rig, variant)
		meshes[rig.outfit_body().mesh] = variant
		assert_int(rig.skeleton.find_children("OutfitBody*", "", false, false).size()).is_equal(1)
	assert_int(meshes.size()).is_equal(5)


func test_land_wear_lays_over_any_coat_and_cleans_off() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var coat: Outfit = load(WATER_COAT)
	var wear: CoatWear = load(MARSH_WEAR)
	rig.apply_outfit(coat)
	rig.apply_wear(wear)
	var visible_body := rig.outfit_body() if coat.body_scene != null else rig.body_mesh()
	var paint := visible_body.get_surface_override_material(0) as ShaderMaterial
	_assert_soiled(visible_body, wear)
	if coat.body_texture != null:
		assert_object(paint.get_shader_parameter(&"base_tex")).is_same(coat.body_texture)
	rig.apply_wear(null)
	paint = visible_body.get_surface_override_material(0) as ShaderMaterial
	assert_object(paint.get_shader_parameter(&"wear_tex")).is_null()


func test_a_dressed_outfit_swaps_the_body_and_back() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var coat: Outfit = load(WATER_COAT)
	rig.apply_outfit(coat)
	_assert_dressed(rig, "water")
	rig.apply_outfit(null)
	await get_tree().process_frame
	assert_object(rig.outfit_body()).is_null()
	assert_bool(rig.body_mesh().visible).is_true()


func test_the_face_is_painted_and_blinks() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var body := rig.outfit_body()
	var shaders: Array[Shader] = []
	for surface in body.mesh.get_surface_count():
		var paint := body.get_surface_override_material(surface) as ShaderMaterial
		assert_object(paint).is_not_null()
		shaders.append(paint.shader)
	assert_array(shaders).contains([WrenLook.SKIN, WrenLook.HAIR, WrenLook.EYE, WrenLook.BODY])
	assert_object(body.get_node_or_null(WrenLook.FACE_NODE)).is_not_null()


func _assert_dressed(rig: EquipmentRig, variant: String) -> void:
	var dressed := rig.outfit_body()
	assert_object(dressed).override_failure_message(variant).is_not_null()
	assert_object(dressed.skin).override_failure_message(variant).is_not_null()
	assert_object(dressed.get_node(dressed.skeleton)).is_same(rig.skeleton)
	assert_bool(rig.body_mesh().visible).override_failure_message(variant).is_false()


func test_wear_alone_keeps_the_default_colours() -> void:
	var rig: EquipmentRig = _runner.find_child("EquipmentRig")
	var body := rig.outfit_body() if rig.outfit_body() != null else rig.body_mesh()
	var colours: Texture2D = (body.get_active_material(0) as ShaderMaterial).get_shader_parameter(
		&"base_tex"
	)
	var wear: CoatWear = load("res://src/resources/equipment/wear/wear_floe.tres")
	rig.apply_wear(wear)
	var paint := body.get_surface_override_material(0) as ShaderMaterial
	assert_object(paint.get_shader_parameter(&"base_tex")).is_same(colours)
	_assert_soiled(body, wear)


func test_unrolled_wear_reaches_every_piece_with_a_second_uv() -> void:
	var wear: CoatWear = load(MARSH_WEAR)
	var body := _two_piece_body(true)
	WrenLook.dress_mesh(body)
	WrenLook.dress_mesh(body, wear)
	for surface in 2:
		var paint := body.get_surface_override_material(surface) as ShaderMaterial
		assert_object(paint.get_shader_parameter(&"wear_tex")).is_same(wear.unrolled)
		assert_float(paint.get_shader_parameter(&"wear_unrolled")).is_equal(1.0)
	WrenLook.dress_mesh(body)
	for surface in 2:
		var paint := body.get_surface_override_material(surface) as ShaderMaterial
		assert_object(paint.get_shader_parameter(&"wear_tex")).is_null()


func test_wear_without_a_second_uv_stays_on_the_first_piece() -> void:
	var wear: CoatWear = load(MARSH_WEAR)
	var body := _two_piece_body(false)
	WrenLook.dress_mesh(body, wear)
	var first := body.get_surface_override_material(0) as ShaderMaterial
	var second := body.get_surface_override_material(1) as ShaderMaterial
	assert_object(first.get_shader_parameter(&"wear_tex")).is_same(wear.albedo)
	assert_float(first.get_shader_parameter(&"wear_unrolled")).is_equal(0.0)
	assert_object(second.get_shader_parameter(&"wear_tex")).is_null()


## The first piece wears the dirt of the land: on the unrolled body if it has a second UV,
## in the layout of the coat otherwise.
func _assert_soiled(body: MeshInstance3D, wear: CoatWear) -> void:
	var paint := body.get_surface_override_material(0) as ShaderMaterial
	if WrenLook.is_unrolled(body.mesh, 0):
		assert_object(paint.get_shader_parameter(&"wear_tex")).is_same(wear.unrolled)
		return
	assert_object(paint.get_shader_parameter(&"wear_tex")).is_same(wear.albedo)
	assert_object(paint.get_shader_parameter(&"wear_mask")).is_same(wear.mask)


func _two_piece_body(second_uv: bool) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	for piece in 2:
		var tool := SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for corner: Vector2 in [Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN]:
			tool.set_normal(Vector3.BACK)
			tool.set_uv(corner)
			if second_uv:
				tool.set_uv2(corner)
			tool.add_vertex(Vector3(corner.x, corner.y, piece))
		var material := StandardMaterial3D.new()
		material.resource_name = "M_Piece%d" % piece
		material.albedo_texture = PlaceholderTexture2D.new()
		tool.set_material(material)
		tool.commit(mesh)
	var body: MeshInstance3D = auto_free(MeshInstance3D.new())
	body.mesh = mesh
	return body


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
