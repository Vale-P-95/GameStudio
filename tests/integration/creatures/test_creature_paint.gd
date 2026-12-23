extends GdUnitTestSuite
## No creature turns black in the shade of a land that never does: every opaque part of the body
## wears the shared paint, with the textures and the line of ink of its model.

const SCENE := "res://src/gameplay/creatures/%s/%s.tscn"


func _model_of(id: String) -> Node3D:
	var creature: Creature = auto_free((load(SCENE % [id, id]) as PackedScene).instantiate())
	add_child(creature)
	return creature.get_node("Visual/Model") as Node3D


func test_every_opaque_part_is_painted_and_lights_are_not() -> void:
	for id: String in ["hodag", "kappa", "humbaba", "tarantasio"]:
		var painted := 0
		for node in _model_of(id).find_children("*", "MeshInstance3D", true, false):
			var mesh := node as MeshInstance3D
			for surface in mesh.mesh.get_surface_count():
				var worn := mesh.get_active_material(surface)
				var plain := mesh.mesh.surface_get_material(surface) as BaseMaterial3D
				if plain == null:
					# Water of the dish and the like: added by code, with a shader of its own.
					continue
				if not CreaturePaint.takes_paint(plain):
					assert_bool(worn is ShaderMaterial).is_false()
					continue
				painted += 1
				var paint := worn as ShaderMaterial
				assert_object(paint).is_not_null()
				assert_object(paint.get_shader_parameter(&"skin_tex")).is_same(plain.albedo_texture)
		assert_int(painted).override_failure_message("%s has no paint" % id).is_greater(0)


func test_the_paint_keeps_what_the_material_says() -> void:
	var plain := StandardMaterial3D.new()
	plain.roughness = 0.4
	plain.albedo_color = Color(0.5, 0.6, 0.7)
	plain.next_pass = ShaderMaterial.new()
	var paint := CreaturePaint.painted(plain)
	assert_object(paint.shader).is_same(CreaturePaint.CLOSED)
	assert_object(paint.next_pass).is_same(plain.next_pass)
	assert_float(paint.get_shader_parameter(&"roughness")).is_equal_approx(0.4, 0.001)
	assert_that(paint.get_shader_parameter(&"tint")).is_equal(plain.albedo_color)
	plain.cull_mode = BaseMaterial3D.CULL_DISABLED
	assert_object(CreaturePaint.painted(plain).shader).is_same(CreaturePaint.THIN)


func test_wings_and_lights_keep_their_material() -> void:
	var wing := StandardMaterial3D.new()
	wing.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var lamp := StandardMaterial3D.new()
	lamp.emission_enabled = true
	assert_bool(CreaturePaint.takes_paint(wing)).is_false()
	assert_bool(CreaturePaint.takes_paint(lamp)).is_false()
	assert_bool(CreaturePaint.takes_paint(null)).is_false()
