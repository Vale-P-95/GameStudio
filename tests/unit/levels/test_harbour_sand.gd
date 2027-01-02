## The prints on the sand of the harbour: how wet sand and dry sand take a boot, what the water does
## to a print, and that the shader reads what the maps are given.
extends GdUnitTestSuite

const SHORE := "res://assets/art/environments/narrows_riva/riva_porto.glb"
const SURFACE := "res://src/levels/narrows_porto/sabbia.gdshader"
const INCLUDE := "res://src/levels/narrows_porto/sand_prints.gdshaderinc"


## A sea that stands still over everything lower than `top`.
class StillSea:
	extends HarbourSea
	var top := -0.3

	func _ready() -> void:
		set_process(false)
		set_physics_process(false)

	func surface_at(at: Vector3) -> float:
		return top if at.y < top else NAN


func _sand() -> HarbourSand:
	var sand: HarbourSand = auto_free(HarbourSand.new())
	sand.sea = auto_free(StillSea.new())
	sand.sea.level = -0.3
	return sand


func test_the_shader_reads_the_units_the_maps_are_written_in() -> void:
	var code := FileAccess.get_file_as_string(INCLUDE)
	assert_str(code).contains("PRINT_DEEPEST = %.2f;" % HarbourSand.DEEPEST)
	assert_str(code).contains("PRINT_STEEPEST = %.1f;" % HarbourSand.STEEPEST)
	var squares := Vector2(HarbourSand.NEAR.y, HarbourSand.WIDE.y) / FootprintField.TILE
	assert_str(code).contains("NEAR_SQUARES = %d;" % squares.x)
	assert_str(code).contains("WIDE_SQUARES = %d;" % squares.y)


func test_sand_without_prints_reads_no_map() -> void:
	var sand := _sand()
	var bare: Variant = sand.material.get_shader_parameter(&"near_trodden")
	assert_bool(bare == null or bare == Vector2i.ZERO).is_true()


func test_the_sand_gets_both_maps() -> void:
	var sand := _sand()
	for map: StringName in [&"near_map", &"wide_map"]:
		assert_object(sand.material.get_shader_parameter(map)).is_instanceof(Texture2DRD)


func test_a_boot_goes_deeper_in_dry_sand_than_in_wet() -> void:
	var sand := _sand()
	var dry := sand.tread(Vector3(0.0, 0.0, 0.0), Vector2.UP, true)
	var wet := sand.tread(Vector3(2.0, -0.25, 0.0), Vector2.UP, true)
	assert_float(dry.damp).is_equal(0.0)
	assert_float(wet.damp).is_equal(1.0)
	assert_float(dry.near.bytes.decode_float(32)).is_greater(wet.near.bytes.decode_float(32) * 2.0)


func test_sand_the_tide_has_left_takes_a_boot_as_wet_sand() -> void:
	var code := FileAccess.get_file_as_string(SURFACE)
	assert_str(code).contains("EBB_FADES = %.2f;" % HarbourSand.EBB_FADES)
	var sand := _sand()
	sand.sea.level = -1.467
	var bare := Vector3(0.0, -0.9, 0.0)
	assert_float(sand.damp_at(bare)).is_equal(0.0)
	sand.sea.stood = Vector2(-0.7, 0.07)
	assert_float(sand.damp_at(bare)).is_equal(1.0)
	assert_float(sand.damp_at(Vector3(0.0, 0.1, 0.0))).is_equal(0.0)
	assert_float(sand.damp_at(Vector3(0.0, -0.15, 0.0))).is_between(0.2, 0.8)


func test_the_waves_take_prints_at_every_height_of_the_tide() -> void:
	# The true bed and its waves: a print just over the still sea goes with the next crest, one
	# higher than any wave stays.
	var sea: HarbourSea = auto_free(HarbourSea.new())
	sea.map_path = "res://src/levels/narrows_porto/data/zone_mare.bin"
	add_child(sea)
	sea.set_process(false)
	sea.build(ShaderMaterial.new(), 1)
	for level: float in [-1.467, -0.3, 0.667]:
		sea.level = level
		var spot := Vector3(0.0, INF, 12.0)
		for step in 300:
			var at := Vector2(-step * 0.1, spot.z)
			var bed := sea.sea_at(at).a
			if absf(bed - level - 0.03) < absf(spot.y - level - 0.03):
				spot = Vector3(at.x, bed, at.y)
		var sand: HarbourSand = auto_free(HarbourSand.new())
		sand.sea = sea
		sand.tread(spot, Vector2.UP, true)
		sand.tread(Vector3(spot.x, level + 0.9, spot.z), Vector2.UP, false)
		for tick in 60:
			sea.time = tick * 0.1
			sand._wash()
		var said := "mare a %.2f, orma a %v: ne restano %d" % [level, spot, sand.prints_left()]
		assert_int(sand.prints_left()).override_failure_message(said).is_equal(1)


func test_water_over_a_print_takes_it_and_leaves_the_dry_ones() -> void:
	var sand := _sand()
	var low := sand.tread(Vector3(0.0, -0.25, 0.0), Vector2.UP, true)
	sand.tread(Vector3(0.0, 0.0, 1.0), Vector2.UP, false)
	sand._wash()
	assert_int(sand.prints_left()).is_equal(2)
	(sand.sea as StillSea).top = -0.2
	for tick in 3:
		sand._wash()
	assert_int(sand.prints_left()).is_equal(1)
	assert_bool(FootprintField.is_washed(low.near)).is_true()
	assert_bool(FootprintField.is_washed(low.wide)).is_true()


func test_the_beach_remembers_no_more_prints_than_it_should() -> void:
	var sand := _sand()
	for i in HarbourSand.KEPT + 10:
		sand.tread(Vector3(i * 0.7, 0.0, 0.0), Vector2.RIGHT, i % 2 == 0)
	assert_int(sand.prints_left()).is_less_equal(HarbourSand.KEPT)


func test_the_beach_ends_as_the_bed_goes_on() -> void:
	# The bed has no colours: far from the pools, no gravel. Anything else there draws a line (E-310).
	var shore: Node = auto_free(load(SHORE).instantiate())
	var beach := shore.find_child(HarbourShore.SAND, true, false) as MeshInstance3D
	var drawn := beach.mesh.surface_get_arrays(0)
	var places: PackedVector3Array = drawn[Mesh.ARRAY_VERTEX]
	var colours: PackedColorArray = drawn[Mesh.ARRAY_COLOR]
	var edge := 0
	var wrong := 0
	for i in places.size():
		var at := places[i]
		if at.x > -1.9 and at.x < 59.9 and at.z < 39.9:
			continue
		edge += 1
		if colours[i].r < 0.49 or colours[i].b > 0.01:
			wrong += 1
	assert_int(edge).is_greater(100)
	assert_int(wrong).is_equal(0)
