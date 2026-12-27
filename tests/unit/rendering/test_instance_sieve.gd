## The parts of the instance sieve and of the cost lens that need no graphics card.
extends GdUnitTestSuite

const CostLens := preload("res://tools/godot/cost_lens/cost_lens.gd")
const DepthMap := preload("res://tools/godot/cost_lens/depth_map.gd")

const REACH := 1000.0


func test_a_depth_map_halves_rounding_up_to_one_value() -> void:
	assert_vector(FarDepth.side_at(Vector2i(960, 540), 1)).is_equal(Vector2i(480, 270))
	assert_vector(FarDepth.side_at(Vector2i(960, 540), 3)).is_equal(Vector2i(120, 68))
	assert_int(FarDepth.levels_for(Vector2i(2560, 1440))).is_equal(13)
	assert_int(FarDepth.levels_for(Vector2i(4096, 4096))).is_equal(13)
	assert_int(FarDepth.levels_for(Vector2i.ONE)).is_equal(1)


func test_the_constants_of_a_pile_follow_the_shader() -> void:
	var pile := InstanceSieve.Pile.new()
	pile.count = 70
	pile.by_cell = 2
	pile.levels = LevelMeshes.new()
	for i in 2:
		pile.levels.meshes.append(ArrayMesh.new())
	pile.levels.edges = PackedFloat32Array([0.0, 0.25])
	var model := AABB(Vector3(-1, 0, -2), Vector3(2, 5, 4))
	var bytes := InstanceSieve.constants_of(model, pile, 90.0, true, false)
	assert_int(bytes.size()).is_equal(InstanceSieve.PILE_BYTES)
	assert_float(bytes.decode_float(12)).is_equal(70.0)
	assert_float(bytes.decode_float(20)).is_equal(5.0)
	assert_float(bytes.decode_float(28)).is_equal(90.0)
	assert_float(bytes.decode_float(32)).is_equal(0.25)
	assert_float(bytes.decode_float(44)).is_equal(2.0)
	assert_int(bytes.decode_u32(64)).is_equal(16)
	assert_int(bytes.decode_u32(68)).is_equal(1)
	assert_int(bytes.decode_u32(72)).is_equal(0)
	assert_int(bytes.decode_u32(76)).is_equal(2)


func test_every_instance_knows_its_cell() -> void:
	var cells: Array = []
	for i in 2:
		var cell: MultiMeshInstance3D = auto_free(MultiMeshInstance3D.new())
		cell.multimesh = MultiMesh.new()
		cell.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		cell.multimesh.mesh = BoxMesh.new()
		cell.multimesh.instance_count = 1
		cell.multimesh.buffer = PackedFloat32Array([1, 0, 0, 7 + i, 0, 1, 0, 0, 0, 0, 1, 0])
		cells.append(cell)
	var things := InstanceSieve.things_of(cells)
	assert_int(things.size()).is_equal(2 * InstanceSieve.THING)
	assert_float(things[InstanceSieve.THING + 3]).is_equal(8.0)
	assert_float(things[InstanceSieve.THING + 20]).is_equal(1.0)


func test_farther_levels_are_added_only_past_the_last_one() -> void:
	var near := LevelMeshes.new()
	near.meshes.assign([ArrayMesh.new(), ArrayMesh.new()])
	near.edges = PackedFloat32Array([0.0, 0.1])
	var far := LevelMeshes.new()
	far.meshes.assign([ArrayMesh.new(), ArrayMesh.new()])
	far.edges = PackedFloat32Array([0.0, 0.3])
	near.extend(far)
	assert_array(near.meshes).has_size(3)
	assert_float(near.edges[2]).is_equal_approx(0.3, 0.0001)


func test_a_level_leaves_out_the_vertices_it_does_not_use() -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array(
		[Vector3.ZERO, Vector3.RIGHT, Vector3.UP, Vector3.BACK, Vector3.ONE]
	)
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array(
		[Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN, Vector2.ONE, Vector2(2, 2)]
	)
	var fewer := LevelMeshes._only_used(arrays, PackedInt32Array([4, 1, 3]))
	assert_array(fewer[Mesh.ARRAY_VERTEX]).is_equal(
		PackedVector3Array([Vector3.ONE, Vector3.RIGHT, Vector3.BACK])
	)
	assert_array(fewer[Mesh.ARRAY_TEX_UV]).is_equal(
		PackedVector2Array([Vector2(2, 2), Vector2.RIGHT, Vector2.ONE])
	)
	assert_array(fewer[Mesh.ARRAY_INDEX]).is_equal(PackedInt32Array([0, 1, 2]))


func test_a_model_with_packed_channels_can_be_taken_apart() -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array(
		[Vector3.ZERO, Vector3.RIGHT, Vector3.UP, Vector3.ONE]
	)
	arrays[Mesh.ARRAY_CUSTOM0] = PackedByteArray(range(16))
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 1, 3, 2])
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(
		Mesh.PRIMITIVE_TRIANGLES,
		arrays,
		[],
		{0.05: PackedInt32Array([1, 3, 2])},
		Mesh.ARRAY_CUSTOM_RGBA8_UNORM << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	)
	var levels := LevelMeshes.of(mesh)
	assert_object(levels).is_not_null()
	assert_int(levels.meshes.size()).is_equal(2)
	var far: Array = levels.meshes[1].surface_get_arrays(0)
	assert_array(far[Mesh.ARRAY_CUSTOM0]).is_equal(
		PackedByteArray([4, 5, 6, 7, 12, 13, 14, 15, 8, 9, 10, 11])
	)


func test_levels_kept_in_nodes_of_their_own_are_left_to_the_engine() -> void:
	var holder: Node3D = auto_free(Node3D.new())
	var near := MultiMeshInstance3D.new()
	near.visibility_range_end = 40.0
	var next := MultiMeshInstance3D.new()
	next.visibility_range_begin = 40.0
	next.visibility_range_end = 200.0
	var alone := MultiMeshInstance3D.new()
	alone.visibility_range_end = 40.0
	alone.position = Vector3(9, 0, 0)
	for node: Node in [near, next, alone]:
		holder.add_child(node)
	var late := InstanceSieve.late_ones(holder.get_children())
	assert_bool(InstanceSieve.gives_way(near, late)).is_true()
	assert_bool(InstanceSieve.gives_way(alone, late)).is_false()


func test_the_lens_picks_the_level_of_the_engine() -> void:
	var levels := [[0.0, 900], [0.02, 300], [0.06, 90]]
	assert_int(CostLens.level_at(levels, 1.0, 19.0, REACH)).is_equal(0)
	assert_int(CostLens.level_at(levels, 1.0, 20.5, REACH)).is_equal(1)
	assert_int(CostLens.level_at(levels, 1.0, 61.0, REACH)).is_equal(2)
	# Twice as large, twice as far.
	assert_int(CostLens.level_at(levels, 2.0, 30.0, REACH)).is_equal(0)


func test_a_box_is_hidden_only_when_all_of_it_is_behind() -> void:
	var projection := Projection.create_perspective(60.0, 1.0, 0.1, 100.0)
	var side := 16
	var wall := 0.5 - 0.5 * _clip_depth(projection, 10.0)
	var values := PackedFloat32Array()
	values.resize(side * side)
	# A wall ten metres away on the left half of the picture, nothing on the right.
	for y in side:
		for x in side:
			values[y * side + x] = wall if x < 8 else 0.0
	var map := DepthMap.new(values, Vector2i(side, side))
	var left := AABB(Vector3(-6.0, -0.5, -21.0), Vector3.ONE)
	var middle := AABB(Vector3(-0.5, -0.5, -21.0), Vector3.ONE)
	var before := AABB(Vector3(-2.0, -0.5, -6.0), Vector3.ONE)
	assert_bool(map.hides(left, Transform3D.IDENTITY, projection)).is_true()
	assert_bool(map.hides(middle, Transform3D.IDENTITY, projection)).is_false()
	assert_bool(map.hides(before, Transform3D.IDENTITY, projection)).is_false()


func test_names_lose_the_cell_and_the_level() -> void:
	assert_str(CostLens._bare("bamboo_3_-4_LOD2")).is_equal("bamboo")
	assert_str(CostLens._bare("stone_wall_1_2_shadow")).is_equal("stone_wall")


func _clip_depth(projection: Projection, away: float) -> float:
	var clip := projection * Vector4(0.0, 0.0, -away, 1.0)
	return clip.z / clip.w
