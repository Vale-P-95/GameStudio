## LevelBlend: the levels of a thing change over a moment, never in one frame, and the engine
## gets its own numbers back.
extends GdUnitTestSuite

const BORDER := 20.0
const SHADERS: Array[String] = [
	"res://assets/art/shaders/",
	"res://assets/art/environments/narrows_porto/",
	"res://assets/art/environments/narrows_riva/",
	"res://src/levels/narrows_porto/",
]

var _land: Node3D
var _camera: Camera3D
var _blend: LevelBlend


func before_test() -> void:
	_land = auto_free(Node3D.new())
	add_child(_land)
	_camera = Camera3D.new()
	_camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_land.add_child(_camera)
	_camera.current = true


func test_a_border_joins_the_levels_that_share_a_place() -> void:
	var near := _level(0.0, BORDER)
	var far := _level(BORDER, 60.0)
	var other := _level(BORDER, 60.0, Vector3.RIGHT * 5.0)
	var found := LevelBlend.switches_of([near, far, other] as Array[Node])
	var pairs := found.filter(func(s: LevelBlend.Switch) -> bool: return not s.far.is_empty())
	assert_int(pairs.size()).is_equal(1)
	assert_array(pairs[0].near).contains_exactly([near])
	assert_array(pairs[0].far).contains_exactly([far])


func test_a_level_that_begins_a_hand_early_is_still_the_next_one() -> void:
	var near := _level(0.0, BORDER)
	var far := _level(BORDER - LevelBlend.OVERLAP + 0.05, 60.0)
	var found := LevelBlend.switches_of([near, far] as Array[Node])
	var pairs := found.filter(func(s: LevelBlend.Switch) -> bool: return not s.far.is_empty())
	assert_int(pairs.size()).is_equal(1)
	assert_array(pairs[0].far).contains_exactly([far])


func test_a_softened_thing_has_no_border_of_its_own() -> void:
	var far := _level(0.0, 60.0)
	far.set_meta(DrawDistance.DONE, true)
	assert_array(LevelBlend.switches_of([far] as Array[Node])).is_empty()
	far.remove_meta(DrawDistance.DONE)
	assert_int(LevelBlend.switches_of([far] as Array[Node]).size()).is_equal(1)


func test_plants_that_overlap_are_left_alone() -> void:
	var near := _level(0.0, BORDER * 1.1)
	var far := _level(BORDER * 0.9, 60.0)
	near.set_meta(DrawDistance.DONE, true)
	far.set_meta(DrawDistance.DONE, true)
	assert_array(LevelBlend.switches_of([near, far] as Array[Node])).is_empty()


func test_crossing_a_border_starts_one_change_and_ends_it() -> void:
	_pair()
	await _walk_to(BORDER - 1.0)
	assert_int(_blend.changes).is_equal(0)
	await _walk_to(BORDER + 1.5)
	assert_int(_blend.changes).is_equal(1)
	assert_int(_blend._changing.size()).is_equal(1)
	_blend._go_on(LevelBlend.LARGE_SECONDS)
	assert_array(_blend._changing).is_empty()


func test_a_thing_that_was_carried_away_changes_where_it_is_now() -> void:
	var levels := _pair()
	await await_idle_frame()
	for level in levels:
		level.position += Vector3.BACK * 5.0
	await _walk_to(BORDER + 1.5)
	assert_array(_blend._movers).is_not_empty()


func test_standing_on_the_border_does_not_go_back_and_forth() -> void:
	_pair()
	await _walk_to(BORDER - 0.5)
	for i in 6:
		await _walk_to(BORDER + (1.3 if i % 2 == 0 else 0.3))
	assert_int(_blend.changes).is_equal(1)
	_blend._go_on(LevelBlend.LARGE_SECONDS)
	await _walk_to(BORDER - 0.5)
	assert_int(_blend.changes).is_equal(2)


func test_a_cut_of_the_camera_changes_at_once() -> void:
	_pair()
	await _walk_to(5.0)
	_camera.position.z = 50.0
	await await_idle_frame()
	assert_int(_blend.changes).is_equal(0)
	assert_bool(_all()[0].is_far).is_true()


func test_a_thing_behind_the_camera_changes_at_once() -> void:
	_pair()
	await _walk_to(BORDER - 1.0)
	_camera.rotation.y = PI
	await _walk_to(BORDER + 2.0)
	assert_int(_blend.changes).is_equal(0)


func test_a_level_freed_during_its_change_is_forgotten() -> void:
	var levels := _pair()
	await _walk_to(BORDER + 1.5)
	levels[1].free()
	await _walk_to(BORDER + 2.0)
	assert_array(_blend._changing).is_empty()


func test_the_nodes_keep_the_numbers_of_their_data() -> void:
	var levels := _pair()
	await _walk_to(BORDER + 1.5)
	assert_float(levels[0].visibility_range_end).is_equal(BORDER)
	assert_float(levels[1].visibility_range_begin).is_equal(BORDER)


func test_every_shader_of_the_game_can_leave_out_pixels() -> void:
	for folder: String in SHADERS:
		for file in DirAccess.get_files_at(folder):
			if not file.ends_with(".gdshader"):
				continue
			var code := FileAccess.get_file_as_string(folder + file)
			if not code.contains("shader_type spatial"):
				continue
			var twin := Shader.new()
			twin.code = TwinCode.with_phase(code)
			var names := twin.get_shader_uniform_list().size()
			var shader := load(folder + file) as Shader
			assert_int(names).override_failure_message(file).is_equal(
				shader.get_shader_uniform_list().size()
			)
			assert_str(twin.code).override_failure_message(file).contains("discard")


## A pixel that left before a texture was read would spoil its neighbours: too small a mip.
func test_pixels_are_left_out_after_everything_else() -> void:
	var code := "shader_type spatial;\nvoid fragment() {\n\tif (UV.x > 0.5) { // a brace }\n"
	code += "\t\tALBEDO = vec3(1.0);\n\t\treturn;\n\t}\n\tALBEDO = vec3(0.5);\n}\nvoid light() {\n}\n"
	var twin := TwinCode.with_phase(code)
	assert_int(twin.count("discard")).is_equal(2)
	assert_int(twin.rfind("discard")).is_greater(twin.find("vec3(0.5)"))
	assert_int(twin.rfind("discard")).is_less(twin.find("void light"))


func test_the_twin_of_a_plain_paint_has_all_its_values() -> void:
	var paint := StandardMaterial3D.new()
	paint.normal_enabled = true
	paint.emission_enabled = true
	paint.uv1_triplanar = true
	paint.uv1_world_triplanar = true
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	var twin := Shader.new()
	twin.code = TwinCode.with_phase(TwinCode.of_plain(paint))
	var names := twin.get_shader_uniform_list().map(
		func(uniform: Dictionary) -> String: return uniform["name"]
	)
	for value in TwinCode.values_of(paint):
		assert_array(names).contains([String(value)])


func _level(begin: float, end: float, at := Vector3.ZERO) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = BoxMesh.new()
	node.position = at
	node.visibility_range_begin = begin
	node.visibility_range_end = end
	_land.add_child(node)
	return node


func _pair() -> Array[MeshInstance3D]:
	var levels: Array[MeshInstance3D] = [_level(0.0, BORDER), _level(BORDER, 60.0)]
	levels[1].set_meta(DrawDistance.DONE, true)
	_camera.position.z = 5.0
	_blend = LevelBlend.new()
	_land.add_child(_blend)
	return levels


## In steps shorter than a cut.
func _walk_to(gap: float) -> void:
	while not is_equal_approx(_camera.position.z, gap):
		_camera.position.z = move_toward(_camera.position.z, gap, 4.0)
		await await_idle_frame()


func _all() -> Array[LevelBlend.Switch]:
	var all: Array[LevelBlend.Switch] = []
	for metre in _blend._due:
		all.append_array(_blend._due[metre])
	return all


func test_a_thing_that_cannot_draw_back_goes_in_a_change() -> void:
	var far := _level(0.0, 60.0)
	LevelBlend.end_at(far, 100.0)
	var found := LevelBlend.switches_of([far] as Array[Node])
	assert_int(found.size()).is_equal(1)
	assert_float(found[0].distance).is_equal(100.0)


func test_shapes_made_by_the_engine_have_a_kind_of_vertices_too() -> void:
	assert_str(LevelBlend.vertex_kind(QuadMesh.new())).is_equal("QuadMesh")
	var built := ArrayMesh.new()
	built.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, QuadMesh.new().get_mesh_arrays())
	assert_str(LevelBlend.vertex_kind(built)).is_not_empty()


func test_a_twin_follows_the_shader_of_its_paint() -> void:
	var blend: LevelBlend = auto_free(LevelBlend.new())
	var paint := ShaderMaterial.new()
	paint.shader = ShorePlants.FADED_NEEDLES
	var first := (blend.twin_of(paint) as ShaderMaterial).shader
	paint.shader = ShorePlants.SHARP_NEEDLES
	assert_object((blend.twin_of(paint) as ShaderMaterial).shader).is_not_same(first)


## The twins were prepared while the land opened; then FSR 2 came on, and every first change stopped
## the game for the time of a new program.
func test_twins_are_prepared_again_when_the_picture_is_made_another_way() -> void:
	var view: SubViewport = auto_free(SubViewport.new())
	add_child(view)
	var land := Node3D.new()
	view.add_child(land)
	var near := _level(0.0, BORDER)
	near.material_override = StandardMaterial3D.new()
	near.reparent(land)
	_blend = LevelBlend.new()
	land.add_child(_blend)
	var found := LevelBlend.switches_of([near] as Array[Node])
	assert_int(_samples(found)).is_equal(1)
	assert_int(_samples(found)).is_equal(0)
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	assert_int(_samples(found)).is_equal(1)
	view.msaa_3d = Viewport.MSAA_2X
	assert_int(_samples(found)).is_equal(1)
	# Back to one already seen: nothing to make.
	view.msaa_3d = Viewport.MSAA_DISABLED
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	assert_int(_samples(found)).is_equal(0)


func _samples(switches: Array[LevelBlend.Switch]) -> int:
	var holder: Node3D = auto_free(_blend._samples_of(switches))
	return holder.get_child_count()
