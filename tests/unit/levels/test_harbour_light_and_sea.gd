## The light and the sea of the new harbour: the true path of the sun, the beam through the arch and
## the map that carries the swell to the beach.
extends GdUnitTestSuite

const LATITUDE := 66.0
const MIDSUMMER := 23.4
const TUNNEL := Vector2(-8.5, -17.0)
const EDGES := Vector2(4.0, 16.0)
## Points of the map (x, z): open sea, the shallows before the beach, and the dry sand.
const OPEN_SEA := Vector2(-120.0, 10.0)
const SHALLOWS := Vector2(-9.0, 20.0)
const DRY_SAND := Vector2(10.0, 20.0)
## Water six metres off a wall, where the wave thrown back adds to the coming one: a wall that faces
## the open sea, the one behind the tower, and the lee of the land.
const FACING_THE_SEA := Vector2(-38.0, -50.0)
const BEHIND_THE_TOWER := Vector2(-1.0, -20.0)
const LEE_OF_THE_LAND := Vector2(66.0, -20.0)
const SEA_LEVEL := -0.3
const EDGES_MAP := "res://src/levels/narrows_porto/data/porto_sponde.bin"
## Points of the map of the edges: inside the quay, and open water with nothing around.
const IN_THE_QUAY := Vector2(14.0, -10.0)
const CLEAR_WATER := Vector2(-30.0, 25.0)


func _toward_sun(hour: float) -> Vector3:
	return DayNightCycle.sun_over(hour, LATITUDE, MIDSUMMER)["to_light"]


func test_midsummer_sun_climbs_in_the_south_and_sets_in_the_north_west() -> void:
	var middle := (DayNightCycle.SUNRISE + DayNightCycle.SUNSET) * 0.5
	var noon := _toward_sun(middle)
	assert_float(rad_to_deg(asin(noon.y))).is_equal_approx(90.0 - LATITUDE + MIDSUMMER, 0.1)
	assert_float(noon.z).is_greater(0.0)
	assert_float(noon.x).is_equal_approx(0.0, 0.001)
	var dawn := _toward_sun(DayNightCycle.SUNRISE + 0.1)
	var dusk := _toward_sun(DayNightCycle.SUNSET - 0.1)
	assert_bool(dawn.x > 0.0 and dawn.z < 0.0).is_true()
	assert_bool(dusk.x < 0.0 and dusk.z < 0.0).is_true()


func test_sun_never_jumps_and_goes_out_at_the_horizon() -> void:
	var before := _toward_sun(DayNightCycle.SUNRISE)
	for i in range(1, 131):
		var now := _toward_sun(DayNightCycle.SUNRISE + i * 0.1)
		assert_float(rad_to_deg(before.angle_to(now))).is_less(3.0)
		before = now
	var last := DayNightCycle.sun_over(DayNightCycle.SUNSET, LATITUDE, MIDSUMMER)
	assert_float(last["fade"]).is_equal_approx(0.0, 0.001)


func test_beam_shines_only_with_a_low_sun_in_line_with_the_tunnel() -> void:
	var slope := 10.0 / TUNNEL.length()
	var low := Vector3(TUNNEL.x, 0.8, TUNNEL.y).normalized()
	assert_float(ArchBeam.share_through(low, TUNNEL, slope, EDGES)).is_equal_approx(1.0, 0.001)
	var high := Vector3(TUNNEL.x, 20.0, TUNNEL.y).normalized()
	assert_float(ArchBeam.share_through(high, TUNNEL, slope, EDGES)).is_equal(0.0)
	var aside := Vector3(TUNNEL.y, 0.8, -TUNNEL.x).normalized()
	assert_float(ArchBeam.share_through(aside, TUNNEL, slope, EDGES)).is_equal(0.0)


func test_swell_comes_from_the_open_and_breaks_before_the_beach() -> void:
	var map := HarbourSea.read_map("res://src/levels/narrows_porto/data/porto_mare.bin")
	assert_object(map).is_not_null()
	var open := _cell(map, OPEN_SEA)
	var shallows := _cell(map, SHALLOWS)
	var sand := _cell(map, DRY_SAND)
	assert_float(open.r).is_less(shallows.r)
	assert_float(shallows.r).is_less(sand.r)
	assert_float(open.b).is_equal(0.0)
	assert_float(shallows.b).is_greater(0.3)
	assert_bool(open.a < shallows.a and shallows.a < SEA_LEVEL and sand.a > SEA_LEVEL).is_true()


func test_quay_shelters_the_water_behind_the_tower() -> void:
	var map := HarbourSea.read_map("res://src/levels/narrows_porto/data/porto_mare.bin")
	var facing := _cell(map, FACING_THE_SEA).g
	assert_float(_cell(map, BEHIND_THE_TOWER).g).is_less(facing)
	assert_float(_cell(map, LEE_OF_THE_LAND).g).is_less(facing * 0.5)


func _cell(map: Image, at: Vector2) -> Color:
	return map.get_pixelv(Vector2i((at - HarbourSea.CORNER).floor()))


func test_wren_finds_the_water_where_the_map_has_it() -> void:
	var sea: HarbourSea = auto_free(HarbourSea.new())
	sea.map = HarbourSea.read_map(sea.map_path)
	assert_bool(is_nan(sea.surface_at(Vector3(DRY_SAND.x, 0.0, DRY_SAND.y)))).is_true()
	var lowest := INF
	var highest := -INF
	for i in 24:
		sea.time = i * HarbourSwell.PERIOD / 24.0
		var top := sea.surface_at(Vector3(OPEN_SEA.x, -0.3, OPEN_SEA.y))
		lowest = minf(lowest, top)
		highest = maxf(highest, top)
	# The swell goes as much over the still sea as under it, and never beyond its own height.
	assert_float(highest).is_between(SEA_LEVEL + 0.08, SEA_LEVEL + sea.swell * 1.05)
	assert_float(lowest).is_between(SEA_LEVEL - sea.swell * 1.05, SEA_LEVEL - 0.08)


func test_the_swell_of_the_game_and_of_the_shader_say_the_same() -> void:
	var said := FileAccess.get_file_as_string("res://assets/art/shaders/harbour_waves.gdshaderinc")
	assert_str(said).contains("period = %.1f;" % HarbourSwell.PERIOD)
	assert_str(said).contains("vec2(%.2f, %.2f)" % [HarbourSwell.WAY.x, HarbourSwell.WAY.y])


func test_ripples_know_how_far_the_quay_is() -> void:
	var edges := HarbourSea.read_edges(EDGES_MAP)
	assert_object(edges).is_not_null()
	assert_float(_edge(edges, IN_THE_QUAY)).is_equal(0.0)
	assert_float(_edge(edges, CLEAR_WATER)).is_greater(4.0)
	# Walking away from the front of the quay the distance grows by as much as one walks.
	var step := HarbourSea.EDGE_SIDE / HarbourSea.EDGE_CELLS
	var at := IN_THE_QUAY
	while _edge(edges, at) == 0.0 and at.y < CLEAR_WATER.y:
		at.y += step
	assert_float(_edge(edges, at + Vector2(0.0, 2.0)) - _edge(edges, at)).is_equal_approx(2.0, 0.3)


func _edge(edges: Image, at: Vector2) -> float:
	var cell := (at - HarbourSea.EDGE_CORNER) / HarbourSea.EDGE_SIDE * HarbourSea.EDGE_CELLS
	return edges.get_pixelv(Vector2i(cell.floor())).r


func test_what_the_sea_carries_stays_on_the_waves() -> void:
	var sea: HarbourSea = auto_free(HarbourSea.new())
	add_child(sea)
	sea.build(ShaderMaterial.new(), 1)
	var barrel: Node3D = auto_free(Node3D.new())
	add_child(barrel)
	barrel.position = Vector3(OPEN_SEA.x, 9.0, OPEN_SEA.y)
	sea.carry(barrel, 0.3, 0.1)
	for i in 6:
		sea._process(0.9)
		var top := sea.level + sea.waves_at(OPEN_SEA, sea.time)
		assert_float(barrel.position.y).is_equal_approx(top + 0.1, 0.001)
		assert_float(barrel.basis.y.y).is_greater(0.9)


func test_short_waves_are_the_same_in_the_game_and_in_the_shader() -> void:
	var said := FileAccess.get_file_as_string("res://assets/art/shaders/harbour_sea.gdshader")
	var line := RegEx.create_from_string("CHOP\\[4\\][^;]+;").search(said).get_string()
	var waves := RegEx.create_from_string("vec3\\(([-\\d., ]+)\\)").search_all(line)
	assert_int(waves.size()).is_equal(HarbourSwell.CHOP.size())
	for i in waves.size():
		var of := waves[i].get_string(1).split_floats(",")
		assert_vector(Vector3(of[0], of[1], of[2])).is_equal_approx(
			HarbourSwell.CHOP[i], Vector3.ONE * 0.0001
		)


func test_a_thing_afloat_pushes_more_the_faster_it_goes() -> void:
	assert_float(HarbourSwell.push_of(0.0)).is_greater(0.0)
	assert_float(HarbourSwell.push_of(-0.2)).is_greater(HarbourSwell.push_of(0.1))
	assert_float(HarbourSwell.push_of(50.0)).is_less_equal(0.3)


func test_waves_run_up_the_beach_and_leave_the_rest_dry() -> void:
	var map := HarbourSea.read_map("res://src/levels/narrows_porto/data/porto_mare.bin")
	var corner := HarbourSea.CORNER
	# Where the still water ends the waves still get to, ten metres farther they do not.
	var swell := 0.22
	var row := roundi(10.0 - corner.y)
	var shore := 0
	for i in HarbourSea.SIDE:
		if map.get_pixel(i, row).a > -0.3:
			shore = i
			break
	assert_int(shore).is_greater(0)
	var near := map.get_pixel(shore + 1, row)
	assert_float(near.g * swell).is_greater(near.a + 0.3)
	var far := map.get_pixel(shore + 10, row)
	assert_float(far.g * swell).is_less(far.a + 0.3)


func test_the_shore_remembers_as_high_as_the_sea_looks_for_walls() -> void:
	var said := FileAccess.get_file_as_string("res://assets/art/shaders/harbour_shore.gdshaderinc")
	assert_str(said).contains("NEVER_WET = %.1f;" % HarbourSea.NEVER_WET)


func test_only_finished_pieces_by_the_water_get_the_wet_coat() -> void:
	var land: Node3D = auto_free(Node3D.new())
	add_child(land)
	var sea := HarbourSea.new()
	land.add_child(sea)
	sea.build(ShaderMaterial.new(), 1)
	var at_sea := _block(land, Vector3(OPEN_SEA.x, sea.level, OPEN_SEA.y))
	var in_the_air := _block(land, Vector3(OPEN_SEA.x, sea.level + 9.0, OPEN_SEA.y))
	var inland := _block(land, Vector3(DRY_SAND.x, sea.level, DRY_SAND.y))
	assert_int(sea.wet(land)).is_equal(1)
	assert_object(at_sea.material_overlay).is_not_null()
	assert_object(in_the_air.material_overlay).is_null()
	assert_object(inland.material_overlay).is_null()


func test_the_highest_jump_of_a_wave_is_the_one_of_the_shore_shader() -> void:
	var said := FileAccess.get_file_as_string("res://assets/art/shaders/harbour_shore.gdshaderinc")
	assert_str(said).contains("spray_up : hint_range(0.0, 3.0) = 1.1;")
	assert_str(said).contains("here.g * swell * (1.0 + wall * spray_up * 1.9)")
	assert_float(HarbourSea.LONGEST_JUMP).is_equal_approx(1.1 * 1.9, 0.0001)


func test_a_still_piece_over_the_waves_of_its_place_has_no_coat_but_a_lift_has() -> void:
	var land: Node3D = auto_free(Node3D.new())
	add_child(land)
	var sea := HarbourSea.new()
	land.add_child(sea)
	sea.build(ShaderMaterial.new(), 1)
	# Flat water: no wave gets half a metre up here.
	sea.swell = 0.01
	var over := Vector3(OPEN_SEA.x, sea.level + 1.0, OPEN_SEA.y)
	var still := _block(land, over)
	var lift := AnimatableBody3D.new()
	land.add_child(lift)
	var riding := _block(lift, over)
	assert_int(sea.wet(land)).is_equal(1)
	assert_object(still.material_overlay).is_null()
	assert_object(riding.material_overlay).is_not_null()


func _block(under: Node3D, at: Vector3) -> MeshInstance3D:
	var block := MeshInstance3D.new()
	block.mesh = BoxMesh.new()
	under.add_child(block)
	block.position = at
	return block


func test_legs_push_the_water_only_when_they_go_through_it() -> void:
	assert_float(HarbourSea.legs_push(0.5, 0.0)).is_equal(0.0)
	assert_float(HarbourSea.legs_push(0.02, 4.0)).is_equal(0.0)
	assert_float(HarbourSea.legs_push(0.5, 3.0)).is_greater(HarbourSea.legs_push(0.5, 1.0))


func test_bed_leaves_a_hole_only_where_a_corner_has_its_own_ground() -> void:
	var sea: HarbourSea = auto_free(HarbourSea.new())
	# Under the drain of the quay, where the bed used to show as a patch of dry sand.
	assert_bool(sea.is_own_ground(Rect2(16.5, 0.5, 1.0, 1.0))).is_true()
	# A cell that sticks out of the corner stays, or there would be a gap at its edge.
	assert_bool(sea.is_own_ground(Rect2(24.0, 0.5, 1.0, 1.0))).is_false()
	assert_bool(sea.is_own_ground(Rect2(16.5, 20.0, 1.0, 1.0))).is_false()
