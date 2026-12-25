## The height field, the scan of the land, the patches of the shaders and the switch of the horizon
## shadows.
extends GdUnitTestSuite

const Scan := preload("res://src/rendering/horizon_scan.gd")
const SHADERS := "res://assets/art/shaders/"
const TERRAIN := (
	"varying vec3 v_vertex;\nvarying vec3 v_camera_pos;\nvoid fragment() {\n\tpaint();\n"
	+ "	vec3 normal_map = fma(a, b, c);\n	ROUGHNESS = roughness;\n}\n"
	+ "void light() {\n\t%s\n}\n" % HorizonShadowCode.LIT_LINE
)


func _flat(side: int) -> HorizonField:
	return HorizonField.new(side, 1.0, func(_x: float, _z: float) -> float: return 0.0)


func _box(size: Vector3) -> PackedVector3Array:
	var box := BoxMesh.new()
	box.size = size
	return box.get_faces()


## A trunk from the ground and a crown in the air, on one mesh of two surfaces.
func _tree_job(at: Transform3D) -> HorizonField.Job:
	var job := HorizonField.Job.new()
	job.leaves = Transform3D(Basis.IDENTITY, Vector3(0, 5, 0)) * _box(Vector3(4, 4, 4))
	job.solid = Transform3D(Basis.IDENTITY, Vector3(0, 2, 0)) * _box(Vector3(0.5, 4, 0.5))
	job.box = AABB(Vector3(-2, 0, -2), Vector3(4, 7, 4))
	job.spots = [at]
	return job


func test_field_takes_the_ground_and_starts_without_crowns() -> void:
	var field := HorizonField.new(8, 2.0, func(x: float, _z: float) -> float: return x)
	assert_vector(field.at(1.0, 1.0)).is_equal(
		Vector4(1.0, 1.0, HorizonField.NO_TOP, HorizonField.NO_BASE)
	)
	assert_float(field.max_height).is_equal(7.0)


## Heights stand on the corners of the terrain, cells are read at their middle: half a step apart.
func test_the_ground_of_the_plugin_lands_on_the_right_cell() -> void:
	var heights := PackedFloat32Array()
	for z in 12:
		for x in 12:
			heights.append((x - 6.0) * 2.0 + (z - 6.0))
	var field := HorizonField.new(8, 1.5)
	field.lay_ground(heights, 12)
	assert_float(field.at(0.75, 0.75).x).is_equal_approx(2.25, 0.001)
	assert_float(field.at(-3.75, 2.25).x).is_equal_approx(-5.25, 0.001)


func test_a_solid_raises_the_roof() -> void:
	var field := _flat(16)
	var job := HorizonField.Job.new()
	job.solid = _box(Vector3(4, 4, 4))
	job.box = AABB(Vector3(-2, -2, -2), Vector3(4, 4, 4))
	job.spots = [Transform3D(Basis.IDENTITY, Vector3(0, 2, 0))]
	field.add(job)
	assert_float(field.at(0.5, 0.5).y).is_equal_approx(4.0, 0.001)
	assert_float(field.at(0.5, 0.5).z).is_equal(HorizonField.NO_TOP)
	assert_int(field.stamped).is_equal(1)


func test_the_trunk_does_not_close_the_air_under_a_crown() -> void:
	var field := _flat(16)
	field.add(_tree_job(Transform3D.IDENTITY))
	var cell := field.at(0.1, 0.1)
	assert_float(cell.y).is_equal(0.0)
	assert_float(cell.z).is_equal_approx(7.0 + HorizonField.LEAF_DEPTH, 0.001)
	assert_float(cell.w).is_equal_approx(3.0 - HorizonField.LEAF_DEPTH, 0.001)


func test_a_bush_is_solid_down_to_the_ground() -> void:
	var field := _flat(16)
	field.add(_tree_job(Transform3D(Basis.from_scale(Vector3.ONE * 0.3), Vector3.ZERO)))
	assert_float(field.at(0.1, 0.1).z).is_equal(HorizonField.NO_TOP)
	assert_float(field.at(0.1, 0.1).y).is_greater(1.5)


func test_low_things_are_left_to_the_near_shadow() -> void:
	var field := _flat(8)
	field.add(_tree_job(Transform3D(Basis.from_scale(Vector3.ONE * 0.1), Vector3.ZERO)))
	assert_int(field.stamped).is_equal(0)


## A small mesh drawn large used to leave holes: its points were counted at its own size.
func test_a_roof_scaled_up_has_no_holes() -> void:
	var field := _flat(64)
	var job := HorizonField.Job.new()
	job.solid = _box(Vector3(4, 0.4, 4))
	job.box = AABB(Vector3(-2, -0.2, -2), Vector3(4, 0.4, 4))
	job.spots = [Transform3D(Basis.from_scale(Vector3.ONE * 10.0), Vector3(0, 4, 0))]
	field.add(job)
	var holes := 0
	for z in range(-18, 18):
		for x in range(-18, 18):
			holes += int(field.at(x + 0.5, z + 0.5).y < 3.0)
	assert_int(holes).is_equal(0)


func test_mips_keep_the_highest_top_and_the_lowest_base() -> void:
	var field := HorizonField.new(4, 1.0, func(x: float, z: float) -> float: return x + z)
	field.data[3] = 2.0
	var levels := field.mips()
	assert_int(levels.size()).is_equal(3)
	assert_float(levels[2][0]).is_equal(3.0)
	assert_float(levels[1][3]).is_equal(2.0)
	field.pack()
	assert_int(field.packed.size()).is_equal(3)
	assert_int(field.packed[0].size()).is_equal(4 * 4 * 8)


## The trees of the game have no name on their meshes: only the shader tells leaves from bark.
func test_the_scan_knows_leaves_by_their_shader_and_leaves_out_what_moves() -> void:
	var root: Node3D = auto_free(Node3D.new())
	add_child(root)
	var mesh := ArrayMesh.new()
	for shader_name: String in ["storybook_bark", "storybook_leaves"]:
		var arrays := BoxMesh.new().get_mesh_arrays()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var paint := ShaderMaterial.new()
		paint.shader = load(SHADERS + shader_name + ".gdshader")
		mesh.surface_set_material(mesh.get_surface_count() - 1, paint)
	var tree := MeshInstance3D.new()
	tree.mesh = mesh
	tree.scale = Vector3.ONE * 5.0
	root.add_child(tree)
	var far_level := tree.duplicate() as MeshInstance3D
	far_level.visibility_range_begin = 50.0
	root.add_child(far_level)
	var hidden := Node3D.new()
	hidden.hide()
	hidden.add_child(tree.duplicate())
	root.add_child(hidden)
	var sails := Node3D.new()
	sails.name = "Sails"
	sails.add_child(tree.duplicate())
	root.add_child(sails)
	var walker := CharacterBody3D.new()
	walker.add_child(tree.duplicate())
	root.add_child(walker)
	var none: Array[Node] = []
	var scan := Scan.new(root, none, none)
	while not scan.work(1000000):
		pass
	assert_int(Scan.leaf_mask(tree, mesh)).is_equal(2)
	assert_int(scan.occluders).is_equal(1)
	assert_int(scan.shaders.size()).is_equal(2)
	scan.jobs[0].unfold()
	assert_int(scan.jobs[0].leaves.size()).is_equal(36)
	assert_int(scan.jobs[0].solid.size()).is_equal(36)
	# Indoors the land hides its own things: those still count.
	var indoors: Array[Node] = [hidden]
	scan = Scan.new(root, none, indoors)
	while not scan.work(1000000):
		pass
	assert_int(scan.occluders).is_equal(2)


func test_the_terrain_patch_can_be_taken_away_again() -> void:
	var out := HorizonShadowCode.patched(TERRAIN)
	assert_str(out).contains("LIGHT_IS_DIRECTIONAL ? min(ATTENUATION, hs_value) : ATTENUATION")
	assert_str(HorizonShadowCode.patched(out)).is_equal(out)
	assert_str(HorizonShadowCode.unpatched(out)).is_equal(TERRAIN)
	assert_str(HorizonShadowCode.patched("void fragment() {}")).is_equal("void fragment() {}")


## GroundMemory copies fragment() up to END_OF_BLEND into a compute shader: no map there. What it
## writes in between must survive when the shadows go.
func test_the_terrain_patch_lives_with_the_ground_memory() -> void:
	var out := HorizonShadowCode.patched(TERRAIN)
	var body := out.substr(out.find("void fragment() {"))
	assert_int(body.find(GroundMemoryCode.END_OF_BLEND)).is_less(body.find("hs_lit_ground("))
	assert_int(body.find(GroundMemoryCode.END_OF_BLEND)).is_greater(-1)
	var later := out.replace("\tpaint();", "\tremembered();")
	assert_str(HorizonShadowCode.unpatched(later)).is_equal(
		TERRAIN.replace("\tpaint();", "\tremembered();")
	)


## Guards the lines the patch of the terrain replaces.
func test_the_light_of_the_lands_still_has_the_patched_line() -> void:
	assert_str(TerrainQuality.STORYBOOK_LIGHT).contains(HorizonShadowCode.LIT_LINE)
	var quality := FileAccess.get_file_as_string("res://src/levels/terrain_quality.gd")
	assert_str(quality).contains(HorizonShadowCode.LATE_LINE)


func test_every_surface_of_the_land_is_dressed_and_undressed(
	file: String,
	kind: String,
	_test_parameters := [
		["storybook_leaves", "leaves"],
		["storybook_bark", "bark"],
		["storybook_grass", "grass"],
		["storybook_stone", "stone"],
		["storybook_cliff", "cliff"],
		["storybook_soil", "soil"],
		["kit_surface", "house"],
	]
) -> void:
	var code := (load(SHADERS + file + ".gdshader") as Shader).code
	assert_str(HorizonShadowCode.kind_of(code)["name"]).is_equal(kind)
	var out := HorizonShadowCode.dressed(code)
	assert_str(out).contains(HorizonShadowCode.INCLUDE)
	assert_int(out.count("float hs_seen =")).is_equal(1)
	assert_int(out.count("hs_value = hs_lit")).is_equal(1)
	assert_str(HorizonShadowCode.dressed(out)).is_equal(out)
	assert_str(HorizonShadowCode.unpatched(out)).is_equal(code)


func test_unknown_shaders_are_left_alone() -> void:
	for file: String in ["storybook_water", "storybook_sky", "wren_skin", "interior_glow"]:
		var code := (load(SHADERS + file + ".gdshader") as Shader).code
		assert_str(HorizonShadowCode.dressed(code)).is_equal(code)


func test_the_sun_is_a_disc() -> void:
	var low := Vector3(cos(0.2), sin(0.2), 0.0)
	var edges := HorizonShadowMap.edges_of(low, 0.007)
	assert_float(edges[0]).is_equal_approx(1.0, 0.0001)
	assert_float(edges[2]).is_equal_approx(tan(0.2), 0.0001)
	assert_float(edges[3]).is_equal_approx(tan(0.207), 0.0001)
	assert_float(edges[4]).is_equal_approx(tan(0.193), 0.0001)
	# Neither straight overhead nor on the horizon is there anything to divide by zero.
	for number in HorizonShadowMap.edges_of(Vector3.UP, 0.007):
		assert_bool(is_finite(number)).is_true()
	assert_float(HorizonShadowMap.edges_of(Vector3.RIGHT, 0.007)[4]).is_equal(0.0)


func test_an_update_takes_the_same_time_at_any_frame_rate() -> void:
	var map: HorizonShadowMap = auto_free(HorizonShadowMap.new())
	assert_int(map.rows_in(1.0 / 60.0)).is_equal(32)
	assert_int(map.rows_in(1.0 / 30.0)).is_equal(64)
	assert_int(map.rows_in(5.0)).is_equal(map.size)


## Godot enables processing at ready: with no map that would be an error every frame.
func test_the_switch_stays_idle_in_the_tree() -> void:
	var shadows: HorizonShadows = auto_free(HorizonShadows.new())
	add_child(shadows)
	assert_bool(shadows.is_processing()).is_false()


func test_the_switch_is_off_by_default() -> void:
	var shadows: HorizonShadows = auto_free(HorizonShadows.new())
	assert_bool(shadows.is_enabled()).is_false()
	assert_bool(shadows.is_processing()).is_false()
	var world := "res://src/levels/hollow_plains/hollow_plains_world.gd"
	var line := "add_child(HorizonShadows.new(false))"
	assert_str(FileAccess.get_file_as_string(world)).contains(line)
