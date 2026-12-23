extends GdUnitTestSuite
## Every creature in the game wears the thin sepia line, and never on eyes, mouth or lights
## (design/art/art-direction.md, D-049).

const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"


func test_the_body_has_the_line_and_the_eyes_do_not() -> void:
	for id: String in ["hodag", "kappa", "humbaba", "tarantasio"]:
		var creature: Creature = auto_free((load(SCENE % [id, id]) as PackedScene).instantiate())
		add_child(creature)
		var inked := 0
		var model := creature.get_node("Visual/Model")
		for node in model.find_children("*", "MeshInstance3D", true, false):
			var mesh := node as MeshInstance3D
			for surface in mesh.mesh.get_surface_count():
				var material := mesh.get_active_material(surface) as BaseMaterial3D
				if material != null and material.next_pass != null:
					inked += 1
					assert_str(material.resource_name).not_contains("Occhi")
					assert_bool(material.emission_enabled).is_false()
		assert_int(inked).override_failure_message("%s has no line" % id).is_greater(0)


func test_the_line_grows_with_the_body_within_its_limits() -> void:
	assert_float(CreatureInk.width_for(0.3)).is_equal(CreatureInk.WIDTH_MIN)
	assert_float(CreatureInk.width_for(30.0)).is_equal(CreatureInk.WIDTH_MAX)
	assert_float(CreatureInk.width_for(2.0)).is_between(
		CreatureInk.WIDTH_MIN, CreatureInk.WIDTH_MAX
	)
