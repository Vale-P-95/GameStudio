## The depth of the leaves inside a crown, the patch of their shader and the switch.
extends GdUnitTestSuite

const LEAVES := "res://assets/art/shaders/storybook_leaves.gdshader"


## A ball of small level leaves, `radius` metres wide on each side of `middle`.
func _ball(radius: float, middle := Vector3.ZERO) -> Array:
	var points := PackedVector3Array()
	var index := PackedInt32Array()
	var step := radius / 8.0
	for x in range(-8, 9):
		for y in range(-8, 9):
			for z in range(-8, 9):
				var at := Vector3(x, y, z) * step
				if at.length() > radius:
					continue
				for corner: Vector3 in [Vector3.ZERO, Vector3.RIGHT, Vector3.BACK]:
					index.append(points.size())
					points.append(middle + at + corner * step)
	return [points, index]


func _crown(radius: float, middle := Vector3.ZERO) -> CanopyDepth:
	var ball := _ball(radius, middle)
	return CanopyDepth.of(ball[0], ball[1])


func test_the_side_toward_the_air_is_thin_and_the_other_deep() -> void:
	var seen := _crown(4.0).at(Vector3(3.8, 0, 0))
	assert_float(seen[0].x).is_less(0.3)
	assert_float(seen[1].x).is_greater(seen[0].x * 5.0)


func test_the_middle_of_a_ball_is_as_deep_on_every_side() -> void:
	var seen := _crown(4.0).at(Vector3(0.25, 0.0, 0.25))
	for axis in 3:
		assert_float(seen[0][axis]).is_equal_approx(seen[1][axis], seen[0][axis] * 0.15)
	assert_float(seen[0].y).is_equal_approx(seen[0].x, seen[0].x * 0.15)


## All the leaf area on a line is met: what is ahead and what is behind add up to the same.
func test_ahead_and_behind_add_up_along_a_line() -> void:
	var crown := _crown(4.0)
	var one: Array = crown.at(Vector3(0, 2.0, 0))
	var two: Array = crown.at(Vector3(0, -2.0, 0))
	assert_float(one[0].y + one[1].y).is_equal_approx(two[0].y + two[1].y, 0.05)


## A tree twice as large has leaves four times as wide in a crown four times as wide.
func test_size_and_place_do_not_change_the_depth() -> void:
	var small: Array = _crown(4.0).at(Vector3(1, 1, 0))
	var large: Array = _crown(8.0, Vector3(10, 5, 0)).at(Vector3(12, 7, 0))
	assert_vector(large[0]).is_equal_approx(small[0], Vector3.ONE * 0.05)


func test_a_clump_is_open_and_the_heart_is_not() -> void:
	var crown := _crown(4.0)
	assert_float(crown.at(Vector3(0, 3.9, 0))[2]).is_greater(crown.at(Vector3.ZERO)[2] + 0.1)


func test_the_cube_agrees_with_the_axes_and_has_no_step() -> void:
	var ahead := Vector3(1, 2, 3)
	var behind := Vector3(4, 5, 6)
	assert_float(CanopyDepth.toward(ahead, behind, Vector3.UP)).is_equal_approx(2.0, 0.001)
	assert_float(CanopyDepth.toward(ahead, behind, Vector3.LEFT)).is_equal_approx(4.0, 0.001)
	var before := Vector3(0.001, 1, 0).normalized()
	var after := Vector3(-0.001, 1, 0).normalized()
	assert_float(CanopyDepth.toward(ahead, behind, before)).is_equal_approx(
		CanopyDepth.toward(ahead, behind, after), 0.001
	)


func test_the_numbers_fit_in_eight_bytes() -> void:
	var ball := _ball(4.0)
	var packed := CanopyDepth.of(ball[0], ball[1]).pack(ball[0])
	assert_int(packed[0].size() + packed[1].size()).is_equal(ball[0].size() * 8)
	assert_int(packed[1][3]).is_equal(255)
	assert_float(CanopyDepth.encoded(100.0)).is_equal(1.0)


func test_an_empty_crown_is_open_air() -> void:
	var seen := CanopyDepth.of(PackedVector3Array(), PackedInt32Array()).at(Vector3.ONE)
	assert_vector(seen[0]).is_equal(Vector3.ZERO)
	assert_float(seen[2]).is_equal(1.0)


func test_the_shader_of_the_leaves_can_be_patched() -> void:
	var code := CanopyVolumeCode.patched((load(LEAVES) as Shader).code)
	assert_str(code).contains("cv_light = vec3(exp(").contains("CUSTOM1.rgb * 12.0")
	assert_str(code).not_contains(CanopyVolumeCode.SHADE)
	assert_str(code).not_contains("%")
	assert_str(CanopyVolumeCode.patched("shader_type spatial;\n")).is_empty()


## Nothing is left behind by the switch, and the lighter levels of a tree are kept.
func test_the_switch_gives_the_trees_their_mesh_back() -> void:
	var land: Node3D = auto_free(Node3D.new())
	var spec := {"model": "tree_oak_a", "atlas": "oak"}
	var tree := TreeLibrary.build(spec, Transform3D.IDENTITY)
	land.add_child(tree)
	var volume := CanopyVolume.new()
	volume.land = land
	volume.sun = auto_free(DirectionalLight3D.new())
	land.add_child(volume)
	add_child(land)
	var plain := tree.mesh
	assert_bool(volume.is_enabled()).is_false()
	assert_bool(volume.is_processing()).is_false()
	assert_bool(volume.set_enabled(true)).is_true()
	assert_object(tree.mesh).is_not_same(plain)
	var crown := CanopyVolume.crown_surface(plain)
	assert_int(crown).is_greater_equal(0)
	assert_int(CanopyVolume._levels_of(tree.mesh, crown).size()).is_equal(
		CanopyVolume._levels_of(plain, crown).size()
	)
	volume.set_enabled(false)
	assert_object(tree.mesh).is_same(plain)


func test_the_plains_keep_it_off() -> void:
	var land := FileAccess.get_file_as_string(
		"res://src/levels/hollow_plains/hollow_plains_world.gd"
	)
	assert_str(land).contains("add_child(CanopyVolume.new(false))")


func test_the_leaves_take_the_horizon_shadows_and_give_them_back() -> void:
	var leaves := CanopyVolumeCode.patched(CanopyVolume.LEAVES.code)
	var both := HorizonShadowCode.dressed(leaves)
	assert_str(both).contains(HorizonShadowCode.INCLUDE)
	assert_str(HorizonShadowCode.unpatched(both)).is_equal(leaves)


func test_the_horizon_scan_knows_the_leaves_in_their_new_paint() -> void:
	var paint := ShaderMaterial.new()
	paint.shader = Shader.new()
	paint.shader.code = CanopyVolumeCode.patched(CanopyVolume.LEAVES.code)
	var mesh := QuadMesh.new()
	mesh.material = paint
	var crown: MeshInstance3D = auto_free(MeshInstance3D.new())
	crown.mesh = mesh
	assert_int(preload("res://src/rendering/horizon_scan.gd").leaf_mask(crown, mesh)).is_equal(1)
