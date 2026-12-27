extends GdUnitTestSuite

const SHADER := "res://assets/art/shaders/gradual.gdshaderinc"
const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "eight_vales", "narrows", "floe", "scrivenhold", "hollow_plains"
]
## GRADUAL_WIDTH of the shader: a change is over this much after the distance where it starts.
const WIDTH := 0.06


## Data of the vertices of a surface: [arrives, leaves] in metres.
func _spans(mesh: Mesh, surface: int) -> PackedVector2Array:
	var bytes: PackedByteArray = mesh.surface_get_arrays(surface)[Mesh.ARRAY_CUSTOM3]
	var spans := PackedVector2Array()
	for v in bytes.size() / 4:
		spans.append(Vector2(bytes.decode_half(v * 4), bytes.decode_half(v * 4 + 2)))
	return spans


## Vertices still on their way when the engine swaps the levels of a surface: each would jump.
func _jumps(mesh: Mesh, surface: int) -> int:
	var spans := _spans(mesh, surface)
	var data := RenderingServer.mesh_get_surface(mesh.get_rid(), surface)
	var before: PackedInt32Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_INDEX]
	var jumps := 0
	for level: Dictionary in data.get("lods", []):
		var swap := float(level["edge_length"]) / LodMesh.PIXEL_AT_ONE_METRE
		var after := LevelMeshes.read_index(data, level["index_data"])
		var kept: Dictionary[int, bool] = {}
		for v in after:
			kept[v] = true
			# It can only be new after this swap when it has not started to grow.
			if spans[v].x > 0.0 and spans[v].x < swap and spans[v].x * (1.0 + WIDTH) > swap:
				jumps += 1
		for v in before:
			if not kept.has(v) and (spans[v].y == 0.0 or spans[v].y * (1.0 + WIDTH) > swap):
				jumps += 1
		before = after
	return jumps


func test_nothing_moves_when_the_engine_swaps_the_levels_of_a_patch() -> void:
	for kind: String in ["thistle", "tall", "fern", "poppy", "tussock"]:
		for finest in 2:
			var mesh := GrassMeshes.patch_for_scatter(kind, finest)
			assert_int(_jumps(mesh, 0)).override_failure_message(kind).is_equal(0)


func test_nothing_moves_when_the_engine_swaps_the_levels_of_any_bush_or_tree() -> void:
	var seen: Dictionary[String, bool] = {}
	for land in LANDS:
		var path := "res://src/levels/%s/data/%s_dressing.json" % [land, land]
		for rule: Dictionary in LandDressing.load_rules(path).get("rules", []):
			if not rule.has("bush"):
				continue
			var bush: Dictionary = rule["bush"]
			var models: Array = bush["model"] if bush["model"] is Array else [bush["model"]]
			for model: String in models:
				if seen.has(model):
					continue
				seen[model] = true
				var ends: Array = (bush["lod_ends"] as Array).slice(0, 2)
				var mesh := TreeLibrary.mesh(model, String(bush["atlas"]), ends)
				var said := "%s: %s" % [land, model]
				assert_object(mesh).override_failure_message(said).is_not_null()
				for i in mesh.get_surface_count() if mesh != null else 0:
					assert_int(_jumps(mesh, i)).override_failure_message(said).is_equal(0)
	assert_int(seen.size()).is_greater(40)


func test_a_plant_that_changes_little_by_little_is_no_heavier_to_read() -> void:
	# Bytes of a vertex before the change: place, normal and tangent, colour, place in the picture.
	var before := 12.0 + 8.0 + 4.0 + 8.0
	var meshes := {
		"alder": TreeLibrary.mesh("tree_alder_a", "alder", [30.0, 85.0]),
		"thistle": GrassMeshes.patch_for_scatter("thistle"),
		"meadow": GrassMeshes.patch_with_levels("meadow"),
	}
	for kind: String in meshes:
		var mesh: Mesh = meshes[kind]
		for i in mesh.get_surface_count():
			var data := RenderingServer.mesh_get_surface(mesh.get_rid(), i)
			var bytes: int = data["vertex_data"].size() + data["attribute_data"].size()
			var each := bytes / float(data["vertex_count"])
			assert_float(each).override_failure_message(kind).is_less_equal(before)


func test_a_lone_tree_carries_two_levels_only_while_it_changes() -> void:
	var ends := [60.0, 140.0]
	var cell := TreeLibrary.mesh("tree_alder_a", "alder", ends)
	var tree := TreeLibrary.mesh("tree_alder_a", "alder", ends, 0, TreeLibrary.Use.ALONE)
	assert_int(tree.get_surface_count()).is_equal(cell.get_surface_count())
	for i in tree.get_surface_count():
		var data := RenderingServer.mesh_get_surface(tree.get_rid(), i)
		var sizes := []
		for level: Dictionary in data["lods"]:
			sizes.append(LevelMeshes.read_index(data, level["index_data"]).size())
		# Level 0, 0 and 1, 1, 1 and 2, 2.
		assert_int(sizes.size()).is_equal(5)
		assert_int(sizes[1]).is_equal(sizes[0] + sizes[2])
		assert_int(sizes[3]).is_equal(sizes[2] + sizes[4])
		assert_float(data["lods"][0]["edge_length"]).is_less(0.001)


func test_a_model_with_its_far_version_inside_draws_it_from_afar() -> void:
	var near := SphereMesh.new()
	var far := SphereMesh.new()
	far.radial_segments = 8
	far.rings = 4
	var both := LodMesh.with_far(near, far, 90.0)
	var lods: Array = RenderingServer.mesh_get_surface(both.get_rid(), 0)["lods"]
	assert_int(lods.size()).is_equal(1)
	assert_float(float(lods[0]["edge_length"])).is_equal_approx(
		90.0 * LodMesh.PIXEL_AT_ONE_METRE, 0.0001
	)
	assert_int(both.surface_get_array_index_len(0)).is_equal(near.get_faces().size())
	# The heavier one is never put inside the lighter one.
	assert_object(LodMesh.with_far(far, near, 90.0)).is_same(far)


func test_a_far_block_has_the_same_leaves_as_the_cells_it_replaces() -> void:
	# The last level alone, and inside the mesh that has them all.
	var block := TreeLibrary.mesh("tree_alder_a", "alder", [200.0], 2)
	var cell := TreeLibrary.mesh("tree_alder_a", "alder", [30.0, 85.0])
	for i in block.get_surface_count():
		var arrays := block.surface_get_arrays(i)
		var data := RenderingServer.mesh_get_surface(cell.get_rid(), i)
		var last: Dictionary = data["lods"][-1]
		var far := cell.surface_get_arrays(i)
		far[Mesh.ARRAY_INDEX] = LevelMeshes.read_index(data, last["index_data"])
		var both := GradualLevels.area(arrays)
		# The list of the block holds its thinner level too: only the first is of the model.
		var own: Dictionary = RenderingServer.mesh_get_surface(block.get_rid(), i)["lods"][-1]
		arrays[Mesh.ARRAY_INDEX] = LevelMeshes.read_index(
			RenderingServer.mesh_get_surface(block.get_rid(), i), own["index_data"]
		)
		both -= GradualLevels.area(arrays)
		assert_float(both).is_equal_approx(GradualLevels.area(far), both * 0.01)


func test_a_far_block_waits_until_its_trees_have_changed() -> void:
	var block: MultiMeshInstance3D = auto_free(MultiMeshInstance3D.new())
	block.set_meta(DrawDistance.CHANGED, Vector2(100.0, 40.0))
	assert_float(DrawDistance.begin_of(block)).is_greater_equal(140.0)


func test_the_far_levels_of_a_plant_cover_what_the_first_one_does() -> void:
	assert_float(GradualLevels.cover(10.0, 8.0)).is_equal_approx(1.25, 0.001)
	assert_float(GradualLevels.cover(10.0, 1.0)).is_equal(GradualLevels.MOST_COVER)
	assert_float(GradualLevels.cover(8.0, 10.0)).is_equal(1.0)


func test_a_blade_thins_out_across_and_its_tip_stays() -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	# A blade 2 cm wide and 1 m tall, with its tip.
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array(
		[
			Vector3(-0.01, 0, 0),
			Vector3(0.01, 0, 0),
			Vector3(-0.01, 0.5, 0),
			Vector3(0.01, 0.5, 0),
			Vector3(0, 1, 0)
		]
	)
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 1, 3, 2, 2, 3, 4])
	GradualLevels.dress(arrays, Vector2(10.0, 20.0), 1.0, 1.0, false)
	var ways: PackedByteArray = arrays[Mesh.ARRAY_CUSTOM2]
	assert_float(ways.decode_half(0)).is_equal_approx(0.01, 0.0001)
	assert_float(ways.decode_half(2)).is_equal_approx(0.0, 0.0001)
	assert_float(ways.decode_half(3 * 8)).is_equal_approx(-0.01, 0.0001)
	assert_float(ways.decode_half(4 * 8)).is_equal(0.0)


func test_the_blades_that_stay_are_the_same_at_every_level() -> void:
	for i in GrassMeshes.THINNER.size() - 1:
		var next: int = GrassMeshes.THINNER[i + 1][1]
		assert_int(next % int(GrassMeshes.THINNER[i][1])).is_equal(0)


func test_the_shader_widens_the_blades_as_the_patches_ask() -> void:
	var found := (
		RegEx
		. create_from_string(
			(
				"1\\.0 \\+ ([\\d.]+) \\* smoothstep\\(([\\d.]+), ([\\d.]+), away\\)"
				+ " \\+ ([\\d.]+) \\* smoothstep\\(([\\d.]+), ([\\d.]+), away\\)"
			)
		)
		. search(FileAccess.get_file_as_string(SHADER))
	)
	var width := 1.0
	for i in 2:
		var step: Array = GrassMeshes.THINNER[i]
		width += found.get_string(i * 3 + 1).to_float()
		assert_float(width).is_equal_approx(step[2], 0.001)
		var from := found.get_string(i * 3 + 2).to_float()
		var to := found.get_string(i * 3 + 3).to_float()
		assert_float(from).is_equal_approx(step[0] * GradualLevels.FROM, 0.2)
		assert_float(to).is_between(from, step[0] * GradualLevels.LATER)


func test_the_plants_of_the_kit_are_known_by_their_name() -> void:
	for piece: String in ["feather_grass_a", "red_bush", "mountain_bamboo_a", "floe_tuft_gold"]:
		assert_bool(GradualLevels.is_plant(piece)).override_failure_message(piece).is_true()
	for piece: String in ["fence_a", "wall_retain_250_b", "mountain_stairs", "floe_lichen_crag"]:
		assert_bool(GradualLevels.is_plant(piece)).override_failure_message(piece).is_false()


func test_two_levels_of_a_kit_plant_stay_on_together_while_any_plant_changes() -> void:
	var kinds := ObjectPlacer.load_kinds(
		"res://src/levels/hollow_plains/data/hollow_plains_objects.json"
	)
	var placer: ObjectPlacer = auto_free(ObjectPlacer.new())
	var items := []
	for x: float in [0.5, 3.0, 7.5]:
		items.append({"k": "feather_grass_a", "x": x, "z": 2.0, "yaw": 0.0})
	placer.build(items, kinds, func(_x: float, _z: float) -> float: return 0.0)
	var steps: Array = kinds["feather_grass_a"]["steps"]
	var near := placer.get_node("feather_grass_a_0_0") as MultiMeshInstance3D
	var middle := placer.get_node("feather_grass_a_0_0_LOD1") as MultiMeshInstance3D
	assert_float(near.visibility_range_end).is_greater(steps[0] * GradualLevels.LATER + 3.0)
	assert_float(middle.visibility_range_begin).is_less(steps[0] * GradualLevels.FROM - 3.0)


func test_every_fruit_stays_in_the_last_level_as_large_as_it_is() -> void:
	var steps := [16.0, 45.0]
	var near := _fruits(GradualLevels.kit_mesh("orchard_fruit", 1, steps, Color.WHITE, [1, 2]))
	var far := _fruits(GradualLevels.kit_mesh("orchard_fruit", 2, steps, Color.WHITE, [1, 2]))
	assert_int(near.size()).is_greater(100)
	assert_int(far.size()).is_equal(near.size())
	for i in far.size():
		assert_float(far[i]).is_equal_approx(near[i], near[i] * 0.12)


func test_a_level_made_again_has_no_sepia_line_the_model_does_not_have() -> void:
	for piece in ["orchard_fruit", "sage_bush", "mountain_irises"]:
		for level in [1, 2]:
			var made := GradualLevels.kit_mesh(piece, level, [16.0, 45.0], Color.WHITE, [1, 2])
			for i in made.get_surface_count():
				assert_object(made.surface_get_material(i).next_pass).is_null()


func test_the_wide_cell_hides_the_small_ones_it_takes_over_from() -> void:
	var kinds := ObjectPlacer.load_kinds(
		"res://src/levels/hollow_plains/data/hollow_plains_objects.json"
	)
	var placer: ObjectPlacer = auto_free(ObjectPlacer.new())
	var items := []
	for x: float in [1.0, 12.0]:
		items.append({"k": "feather_grass_a", "x": x, "z": 2.0, "yaw": 0.0})
	placer.build(items, kinds, func(_x: float, _z: float) -> float: return 0.0)
	var wide := placer.get_node("feather_grass_a_far_0_0") as MultiMeshInstance3D
	assert_int(wide.multimesh.instance_count).is_equal(2)
	for small: String in ["feather_grass_a_0_0_LOD2", "feather_grass_a_1_0_LOD2"]:
		var node := placer.get_node(small) as MultiMeshInstance3D
		assert_object(node.get_node(node.visibility_parent)).is_same(wide)


func test_the_reach_follows_the_size_of_a_pixel() -> void:
	# The reference: 65 degrees, 1080 lines.
	var lens := 1.0 / (tan(deg_to_rad(32.5)) * 16.0 / 9.0)
	assert_float(DrawDistance.reach_of(lens, 1920.0, 1.0)).is_equal_approx(1.0, 0.01)
	assert_float(DrawDistance.reach_of(lens, 2560.0, 1.0)).is_equal_approx(1.333, 0.01)


## Houses and rocks wear the same shaders as the plants of the kit: they must not pay for levels
## they do not have, in every pass and at every vertex.
func test_only_the_plants_wear_the_shaders_that_change_level() -> void:
	var plain := KitLibrary.mesh("feather_grass_a", 0)
	var grown := GradualLevels.kit_mesh("feather_grass_a", 0, [16.0, 45.0])
	for i in grown.get_surface_count():
		var code := (grown.surface_get_material(i) as ShaderMaterial).shader.code
		if code.contains(GradualLevels.HOOK):
			assert_str(code).starts_with(GradualLevels.DEFINE)
			assert_int(code.count(GradualLevels.DEFINE)).is_equal(1)
		var before := plain.surface_get_material(i) as ShaderMaterial
		if before != null:
			assert_str(before.shader.code).not_contains(GradualLevels.DEFINE)
	for shader: String in ["kit_surface", "kit_leaves", "land_line", "storybook_linen", "floe_ice"]:
		var hooked := load("res://assets/art/shaders/%s.gdshader" % shader) as Shader
		assert_str(hooked.code.get_slice("gradual(", 0)).ends_with(
			"#ifdef PLANT_LEVELS\n\tVERTEX = "
		)


## A piece keeps its line, and the line of a plant is over before its leaves change.
func test_a_plant_keeps_the_line_and_the_values_of_its_paint() -> void:
	var paint := ShaderMaterial.new()
	paint.shader = load(KitSurface.SHADER)
	paint.set_shader_parameter("grime", 0.4)
	paint.next_pass = LandDressing.ink_material()
	var living := GradualLevels._living(paint) as ShaderMaterial
	assert_float(living.get_shader_parameter("grime")).is_equal(0.4)
	assert_str((living.next_pass as ShaderMaterial).shader.code).starts_with(GradualLevels.DEFINE)
	assert_object(GradualLevels._living(living)).is_same(living)
	assert_str((paint.next_pass as ShaderMaterial).shader.code).not_contains(GradualLevels.DEFINE)


## The caches of the plants must not keep a land in memory once another one takes its place.
func test_a_land_that_is_left_takes_its_plants_with_it() -> void:
	var trees: Array[WeakRef] = [
		weakref(TreeLibrary.mesh("tree_oak_a", "oak")),
		weakref(TreeLibrary._level("tree_thrift_a", 1)),
	]
	# An assert on the mesh itself would keep it alive.
	for tree in trees:
		assert_bool(tree.get_ref() != null).is_true()
	LandMemory.release()
	for tree in trees:
		assert_bool(tree.get_ref() == null).is_true()
	assert_dict(GradualLevels._kit).is_empty()
	assert_dict(GradualLevels._blades).is_empty()


## Diagonal (m) of every fruit of a level: eight faces that share six corners, turned outwards.
func _fruits(level: Mesh) -> PackedFloat32Array:
	var sizes := PackedFloat32Array()
	for i in level.get_surface_count():
		var arrays := level.surface_get_arrays(i)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for part in ThinMesh.blades(arrays):
			var box := AABB(points[part[0]], Vector3.ZERO)
			var corners := {}
			for v in part:
				corners[v] = true
				box = box.expand(points[v])
			if corners.size() != 6 or part.size() != 24:
				continue
			sizes.append(box.size.length())
			var middle := box.get_center()
			for t in range(0, part.size(), 3):
				var a := points[part[t]] - middle
				var b := points[part[t + 1]] - middle
				var c := points[part[t + 2]] - middle
				assert_float((b - a).cross(c - a).dot(a + b + c)).is_less(0.0)
	sizes.sort()
	return sizes
