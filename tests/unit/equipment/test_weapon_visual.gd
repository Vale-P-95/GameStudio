extends GdUnitTestSuite

const PARTS := "res://src/resources/weapons/parts/"
const PUNT_POLE := "res://src/resources/weapons/punt_pole.tres"


func _sickle() -> Weapon:
	var weapon := Weapon.new()
	weapon.display_name = "Reed sickle"
	weapon.head = load(PARTS + "head_sickle.tres")
	weapon.haft = load(PARTS + "haft_short_oak.tres")
	weapon.binding = load(PARTS + "binding_leather_wrap.tres")
	return weapon


## The punt pole built from its parts, as after a change at the bench.
func _modular_pole() -> Weapon:
	var weapon: Weapon = (load(PUNT_POLE) as Weapon).duplicate()
	weapon.hero_scene = null
	return weapon


func test_punt_pole_builds_haft_head_and_binding() -> void:
	var model := WeaponVisual.build(_modular_pole())
	assert_object(model.get_node_or_null("Haft")).is_not_null()
	assert_object(model.get_node_or_null("Head")).is_not_null()
	assert_object(model.get_node_or_null("Binding")).is_not_null()
	model.free()


func test_head_sits_on_the_haft_head_socket() -> void:
	var model := WeaponVisual.build(_modular_pole())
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


func test_grafts_sit_on_the_graft_sockets_in_order() -> void:
	var weapon := (load(PUNT_POLE) as Weapon).duplicate()
	var grafts: Array[Graft] = [
		load("res://src/resources/weapons/grafts/graft_hodag_spine.tres"),
		load("res://src/resources/weapons/grafts/graft_beeswax.tres"),
	]
	weapon.grafts = grafts
	var model := WeaponVisual.build(weapon)
	var haft := model.get_node("Haft")
	for i in 2:
		var graft := model.get_node("Graft%d" % (i + 1)) as Node3D
		var socket := haft.find_child("GraftSocket%d" % (i + 1)) as Node3D
		assert_vector(graft.position).is_equal_approx(socket.position, Vector3.ONE * 0.001)
	assert_object(model.get_node_or_null("Graft3")).is_null()
	model.free()


func test_every_catalog_part_and_graft_has_a_model() -> void:
	var catalog: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://design/mechanics/data/armi-oggetti.json")
	)
	for entry: Dictionary in catalog.parts:
		var part: WeaponPart = load(PARTS + "%s.tres" % entry.id)
		assert_object(part.visual).override_failure_message(entry.id).is_not_null()
	for entry: Dictionary in catalog.grafts:
		var graft: Graft = load("res://src/resources/weapons/grafts/%s.tres" % entry.id)
		assert_object(graft.visual).override_failure_message(entry.id).is_not_null()


func test_a_hero_model_replaces_the_parts() -> void:
	var weapon: Weapon = load("res://src/resources/weapons/pole_billhook.tres")
	assert_object(weapon.hero_scene).is_not_null()
	var model := WeaponVisual.build(weapon)
	assert_object(model.get_node_or_null("Hero")).is_not_null()
	assert_object(model.get_node_or_null("Haft")).is_null()
	assert_bool(model.is_in_group(WeaponVisual.GROUP)).is_true()
	model.free()


func test_hero_models_point_the_head_forward_like_the_parts() -> void:
	for id: String in ["punt_pole", "pole_billhook", "marsh_fork", "serpent_blade", "reed_sickle"]:
		var weapon: Weapon = load("res://src/resources/weapons/%s.tres" % id)
		var model := WeaponVisual.build(weapon)
		var hero := model.get_node("Hero") as Node3D
		var box := AABB()
		for mesh: MeshInstance3D in hero.find_children("*", "MeshInstance3D", true, false):
			box = box.merge(_relative(hero, mesh) * mesh.get_aabb())
		box = hero.transform * box
		assert_float(-box.position.z).override_failure_message(id).is_greater(box.end.z)
		assert_float(box.size.z).override_failure_message(id).is_greater(box.size.y)
		model.free()


func test_stock_punt_pole_shows_the_whole_model() -> void:
	var model := WeaponVisual.build(load(PUNT_POLE))
	assert_object(model.get_node_or_null("Hero")).is_not_null()
	assert_object(model.get_node_or_null("Haft")).is_null()
	model.free()


func test_a_changed_part_or_a_graft_brings_the_parts_back() -> void:
	var changed: Weapon = (load(PUNT_POLE) as Weapon).duplicate()
	changed.head = load(PARTS + "head_sickle.tres")
	assert_bool(changed.shows_hero()).is_false()
	var model := WeaponVisual.build(changed)
	assert_object(model.get_node_or_null("Haft")).is_not_null()
	assert_object(model.get_node_or_null("Hero")).is_null()
	model.free()
	var grafted: Weapon = (load(PUNT_POLE) as Weapon).duplicate()
	grafted.grafts = [Graft.new()]
	assert_bool(grafted.shows_hero()).is_false()


func test_hero_without_stock_parts_always_shows() -> void:
	var weapon := _sickle()
	weapon.hero_scene = (load(PUNT_POLE) as Weapon).hero_scene
	assert_bool(weapon.shows_hero()).is_true()


## Transform of `node` in `root`'s space, for nodes outside the tree.
func _relative(root: Node3D, node: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var current: Node = node
	while current != root:
		xf = (current as Node3D).transform * xf
		current = current.get_parent()
	return xf


func test_whole_weapon_models_wear_the_scratched_metal() -> void:
	var model := WeaponVisual.build(load(PUNT_POLE))
	var dressed := 0
	for node in model.find_children("*", "MeshInstance3D", true, false):
		var piece := node as MeshInstance3D
		for i in piece.mesh.get_surface_count():
			var material := piece.get_active_material(i) as ShaderMaterial
			if material != null and material.shader == WeaponVisual.HERO_SHADER:
				dressed += 1
	assert_int(dressed).is_greater(0)
	model.free()


func test_a_graft_lashing_fits_the_haft() -> void:
	var weapon := _modular_pole()
	var grafts: Array[Graft] = [load("res://src/resources/weapons/grafts/graft_ox_horn.tres")]
	weapon.grafts = grafts
	var model := WeaponVisual.build(weapon)
	var socket := model.get_node("Haft").find_child("GraftSocket1") as Node3D
	var tie := model.get_node("Graft1").find_child("Tie") as Node3D
	var haft_radius := Vector2(socket.position.x, socket.position.y).length()
	assert_float(tie.scale.x * WeaponVisual.GRAFT_TIE_RADIUS).is_equal_approx(haft_radius, 0.0005)
	model.free()
