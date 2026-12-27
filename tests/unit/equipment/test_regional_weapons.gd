extends GdUnitTestSuite
## The whole weapons of plates 49-81 (scripts/make_regional_resources.py): each one
## fits its family, shows its own model and is held like the others.

const DIR := "res://src/resources/weapons/regional/"
## Longest stretch a weapon may reach behind the fist, in metres.
const BEHIND := 0.75


func _weapons() -> Array[Weapon]:
	var out: Array[Weapon] = []
	for file in DirAccess.get_files_at(DIR):
		if file.ends_with(".tres"):
			out.append(load(DIR + file))
	return out


## Box of every mesh under `root`, in its space.
func _box(root: Node3D) -> AABB:
	var out := AABB()
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var piece := node as MeshInstance3D
		var xf := Transform3D.IDENTITY
		var at: Node = piece
		while at != root:
			if at is Node3D:
				xf = (at as Node3D).transform * xf
			at = at.get_parent()
		var box := xf * piece.get_aabb()
		out = box if out.size == Vector3.ZERO else out.merge(box)
	return out


func test_every_weapon_is_valid_and_shows_its_model() -> void:
	var weapons := _weapons()
	assert_int(weapons.size()).is_greater_equal(62)
	for weapon in weapons:
		var name := weapon.display_name
		assert_array(weapon.validate()).override_failure_message(name).is_empty()
		assert_bool(weapon.shows_hero()).override_failure_message(name).is_true()


func test_melee_weapons_point_forward_from_the_grip() -> void:
	for weapon in _weapons():
		if weapon.family.ranged:
			continue
		var model := WeaponVisual.build(weapon)
		var box := _box(model)
		var tip := -box.position.z
		var butt := box.end.z
		assert_float(tip).override_failure_message(weapon.display_name).is_greater(butt)
		assert_float(butt).override_failure_message(weapon.display_name).is_between(0.05, BEHIND)
		var trail := weapon.get_trail_span()
		assert_float(trail.y).override_failure_message(weapon.display_name).is_less_equal(
			tip + 0.02
		)
		model.free()


func test_changing_a_part_goes_back_to_the_parts() -> void:
	var other: WeaponPart = load("res://src/resources/weapons/parts/binding_glue_rope.tres")
	var weapon: Weapon
	for candidate in _weapons():
		if candidate.binding != other:
			weapon = candidate.duplicate()
			break
	weapon.binding = other
	assert_bool(weapon.shows_hero()).is_false()


func test_bows_bend_and_carry_their_arrow() -> void:
	for weapon in _weapons():
		if weapon.family.id != &"shortbow":
			continue
		var bow := weapon.hero_scene.instantiate() as BowVisual
		add_child(bow)
		bow.draw = 1.0
		assert_bool(bow.has_arrow()).override_failure_message(weapon.display_name).is_true()
		bow.free()


func test_slings_swing_with_their_stone() -> void:
	for weapon in _weapons():
		if weapon.family.id != &"sling":
			continue
		var sling := weapon.hand_scene.instantiate() as SlingSwing
		add_child(sling)
		assert_object(sling.simulator).override_failure_message(weapon.display_name).is_not_null()
		assert_object(sling.stone()).override_failure_message(weapon.display_name).is_not_null()
		sling.free()
