extends GdUnitTestSuite

const PARTS := "res://src/resources/weapons/parts/"
const PUNT_POLE := "res://src/resources/weapons/punt_pole.tres"


func _sickle() -> Weapon:
	var weapon := Weapon.new()
	weapon.display_name = "Reed sickle"
	weapon.head = load(PARTS + "head_sickle.tres")
	weapon.haft = load(PARTS + "haft_oak_handle.tres")
	weapon.binding = load(PARTS + "binding_leather_wrap.tres")
	return weapon


func test_punt_pole_builds_haft_head_and_binding() -> void:
	var model := WeaponVisual.build(load(PUNT_POLE))
	assert_object(model.get_node_or_null("Haft")).is_not_null()
	assert_object(model.get_node_or_null("Head")).is_not_null()
	assert_object(model.get_node_or_null("Binding")).is_not_null()
	model.free()


func test_head_sits_on_the_haft_head_socket() -> void:
	var model := WeaponVisual.build(load(PUNT_POLE))
	var socket := model.get_node("Haft").find_child("HeadSocket") as Node3D
	var head := model.get_node("Head") as Node3D
	assert_vector(head.position).is_equal_approx(socket.position, Vector3.ONE * 0.001)
	# The pole reaches forward (-Z) from the grip.
	assert_float(head.position.z).is_less(-1.0)
	model.free()


func test_weapon_without_models_builds_an_empty_node() -> void:
	var weapon := Weapon.new()
	weapon.display_name = "Bare"
	var model := WeaponVisual.build(weapon)
	assert_int(model.get_child_count()).is_equal(0)
	assert_bool(model.is_in_group(WeaponVisual.GROUP)).is_true()
	model.free()


func test_sickle_parts_fit_the_blade_family_and_have_models() -> void:
	var weapon := _sickle()
	assert_bool(WeaponVisual.is_complete(weapon)).is_true()
	for part: WeaponPart in [weapon.head, weapon.haft, weapon.binding]:
		assert_bool(part.fits(&"blade")).override_failure_message(String(part.id)).is_true()


func test_every_part_model_loads() -> void:
	for file in DirAccess.get_files_at(PARTS):
		if not file.ends_with(".tres"):
			continue
		var part: WeaponPart = load(PARTS + file)
		if part.visual == null:
			continue
		var node := part.visual.instantiate()
		assert_object(node).override_failure_message(file).is_not_null()
		node.free()
