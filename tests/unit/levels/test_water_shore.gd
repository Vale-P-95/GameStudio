## The lake stays on its shore: the swell dies out over the shallows, for the eye and for the boats.
extends GdUnitTestSuite

const LAND := 100.0
const LEVEL := 0.0


## A beach that dips one metre in ten towards +X.
func _beach(x: float, _z: float) -> float:
	return -x * 0.1


func _lake() -> WaterMotion:
	var motion: WaterMotion = auto_free(WaterMotion.new())
	motion._bed = WaterMotion.bed_map(_beach, LEVEL, LAND)
	motion._bed_size = LAND
	return motion


func test_the_bed_map_is_dry_on_land_and_full_over_deep_water() -> void:
	var map := WaterMotion.bed_map(_beach, LEVEL, LAND)
	var row := WaterMotion.BED_TEXELS / 2
	assert_float(map.get_pixel(10, row).r).is_equal(0.0)
	assert_float(map.get_pixel(WaterMotion.BED_TEXELS - 1, row).r).is_equal(1.0)


func test_the_swell_grows_with_the_depth() -> void:
	var lake := _lake()
	assert_float(lake.calm_at(Vector2(-20.0, 0.0))).is_equal(0.0)
	assert_float(lake.calm_at(Vector2(0.5, 0.0))).is_equal_approx(0.0, 0.02)
	var half := lake.calm_at(Vector2(5.0, 0.0))
	assert_float(half).is_between(0.1, 0.9)
	assert_float(lake.calm_at(Vector2(20.0, 0.0))).is_equal(1.0)


func test_a_lake_without_a_map_keeps_its_swell() -> void:
	var motion: WaterMotion = auto_free(WaterMotion.new())
	assert_float(motion.calm_at(Vector2.ZERO)).is_equal(1.0)


func test_the_moving_grid_has_tangents_for_the_ripples() -> void:
	var arrays := WaterMotion.graded_grid(100.0, 10).surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	assert_object(arrays[Mesh.ARRAY_TANGENT]).is_not_null()
	assert_int((arrays[Mesh.ARRAY_TANGENT] as PackedFloat32Array).size()).is_equal(
		points.size() * 4
	)


func test_only_the_water_with_a_mirror_copies_the_screen() -> void:
	var water := StorybookAtmosphere.make_water_material("lake")
	assert_str(water.shader.resource_path).ends_with("storybook_water.gdshader")
	StorybookAtmosphere.drop_mirror(water)
	assert_str(water.shader.resource_path).ends_with("storybook_water_plain.gdshader")


func test_only_the_boats_on_the_water_ride_the_waves() -> void:
	var lake := _lake()
	var boat: Node3D = auto_free(Node3D.new())
	add_child(boat)
	for at: Vector3 in [Vector3(30, 0.2, 0), Vector3(-5, 0.5, 0), Vector3(30, 4, 0)]:
		lake._add_part(boat, -1, Transform3D(Basis(), at), LEVEL)
	assert_int(lake._hulls.size()).is_equal(1)
	# The far model and the shadow of the same boat move with it.
	lake._add_part(boat, 0, Transform3D(Basis(), Vector3(30, 0.2, 0)), LEVEL)
	assert_int(lake._hulls.size()).is_equal(1)
	assert_int((lake._hulls.values()[0] as WaterMotion.Hull).parts.size()).is_equal(2)


func test_a_hull_rises_with_the_wave_under_it_and_lies_still_on_the_shore() -> void:
	var lake := _lake()
	lake.time = 3.0
	lake.swell = 2.0
	var out := Vector3(30.0, 0.0, 4.0)
	var lift := (lake.sway_at(out) * out).y
	assert_float(lift).is_equal_approx(lake.height_at(Vector2(30.0, 4.0)) * lake.follow, 0.001)
	assert_float(absf(lift)).is_greater(0.0)
	var beach := Vector3(-5.0, 0.0, 0.0)
	assert_vector(lake.sway_at(beach) * beach).is_equal_approx(beach, Vector3.ONE * 0.0001)


## The shader reads the bed map in metres: both sides must agree on what a full map means.
func test_the_shader_and_the_bed_map_share_the_same_depth() -> void:
	var code := FileAccess.get_file_as_string(
		"res://assets/art/shaders/storybook_water.gdshaderinc"
	)
	assert_str(code).contains("const float BED_DEEP = %.1f;" % WaterMotion.BED_DEEP)
