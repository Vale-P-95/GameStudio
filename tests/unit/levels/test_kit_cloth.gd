extends GdUnitTestSuite
## The washing of the kit gets the shared cloth material at every level of detail
## (assets/art/3d/environments/hollow_plains/hp_village_kit/README.md, "Panni stesi").

const LINES: Array[String] = ["clothesline_6", "clothesline_10"]


func _cloth_of(mesh: Mesh) -> Material:
	for i in mesh.get_surface_count():
		var material := mesh.surface_get_material(i)
		if material != null and material.resource_name == KitCloth.CLOTH_MATERIAL:
			return material
	return null


func test_every_washing_line_wears_the_shared_cloth_material() -> void:
	var first: Material = null
	for piece in LINES:
		for level in 3:
			var cloth := _cloth_of(KitLibrary.mesh(piece, level))
			assert_object(cloth).is_instanceof(ShaderMaterial)
			if first == null:
				first = cloth
			assert_object(cloth).is_same(first)


func test_a_mesh_without_cloth_is_left_alone() -> void:
	var mesh := BoxMesh.new()
	var paint := StandardMaterial3D.new()
	mesh.material = paint
	assert_int(KitCloth.dress(mesh)).is_equal(0)
	assert_object(mesh.material).is_same(paint)


func test_no_mesh_is_no_cloth() -> void:
	assert_int(KitCloth.dress(null)).is_equal(0)
