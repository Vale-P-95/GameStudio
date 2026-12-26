extends GdUnitTestSuite
## Which things of a land share a prepared paint, and which need one of their own (PaintWarmup).


func _box(paint: Material) -> MeshInstance3D:
	var box: MeshInstance3D = auto_free(MeshInstance3D.new())
	box.mesh = BoxMesh.new()
	box.material_override = paint
	return box


func _warmup() -> PaintWarmup:
	return auto_free(PaintWarmup.new())


func test_colours_and_numbers_do_not_ask_for_another_one() -> void:
	var red := StandardMaterial3D.new()
	red.albedo_color = Color.RED
	red.roughness = 0.2
	var warmup := _warmup()
	assert_str(warmup.key_of(_box(red))).is_equal(warmup.key_of(_box(StandardMaterial3D.new())))


func test_a_picture_a_feature_or_a_shadow_does() -> void:
	var warmup := _warmup()
	var plain := warmup.key_of(_box(StandardMaterial3D.new()))
	var bumpy := StandardMaterial3D.new()
	bumpy.normal_enabled = true
	assert_str(warmup.key_of(_box(bumpy))).is_not_equal(plain)
	var painted := StandardMaterial3D.new()
	painted.albedo_texture = PlaceholderTexture2D.new()
	assert_str(warmup.key_of(_box(painted))).is_not_equal(plain)
	var dark := _box(StandardMaterial3D.new())
	dark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	assert_str(warmup.key_of(dark)).is_not_equal(plain)


func test_the_paint_behind_and_the_kind_of_node_count() -> void:
	var warmup := _warmup()
	var plain := warmup.key_of(_box(StandardMaterial3D.new()))
	var outlined := StandardMaterial3D.new()
	outlined.next_pass = StandardMaterial3D.new()
	assert_str(warmup.key_of(_box(outlined))).is_not_equal(plain)
	var many: MultiMeshInstance3D = auto_free(MultiMeshInstance3D.new())
	many.multimesh = MultiMesh.new()
	many.multimesh.mesh = BoxMesh.new()
	many.material_override = StandardMaterial3D.new()
	assert_str(warmup.key_of(many)).is_not_equal(plain)


func test_what_has_no_mesh_is_left_out() -> void:
	assert_str(_warmup().key_of(auto_free(MeshInstance3D.new()))).is_empty()


## Smaller than a pixel, wherever the thing was modelled.
func test_a_speck_stands_before_the_eye() -> void:
	var cliff := AABB(Vector3(300.0, -20.0, 80.0), Vector3(60.0, 40.0, 30.0))
	var speck := LevelBlend.before_the_eye(cliff, PaintWarmup.SIZE) * cliff
	assert_float(speck.get_longest_axis_size()).is_less(PaintWarmup.SIZE * 1.01)
	assert_float(speck.get_center().length()).is_less(PaintWarmup.SIZE)


## Regression: a visit to a house hides and shows again what stands in the land. The specks are
## gone by then, and the door of the house stopped on them.
func test_a_visit_to_a_house_does_not_count_it_among_the_things_of_the_land() -> void:
	var warmup: Node = _warmup()
	assert_bool(warmup is Node3D).is_false()


## The screen that covers a new land lifts only when the specks are gone.
func test_a_land_is_at_work_until_its_warmup_goes() -> void:
	# Out of the tree: without a renderer the warmup leaves as soon as it is ready.
	var land: Node = auto_free(Node.new())
	assert_bool(PaintWarmup.is_at_work(land)).is_false()
	var warmup := PaintWarmup.new()
	land.add_child(warmup)
	assert_bool(PaintWarmup.is_at_work(land)).is_true()
	warmup.queue_free()
	assert_bool(PaintWarmup.is_at_work(land)).is_false()


func test_the_cover_lifts_over_a_land_with_nothing_to_prepare() -> void:
	var land: Node = auto_free(Node.new())
	add_child(land)
	var fade: ScreenFade = auto_free(ScreenFade.cover(get_tree()))
	await fade.lift_over(land)
	assert_int(fade._shade.mouse_filter).is_equal(Control.MOUSE_FILTER_IGNORE)
