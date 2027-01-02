## The salt pans finished (D-132): every grey piece they replace exists, the well takes
## the high water and keeps some of it, the clay eggs say how salty each pan is, and the way there
## stays above the highest tide (D-141, D-147). In the salt house the fire burns inside its hearth,
## and who walks in has room around it.
extends GdUnitTestSuite

const LEVEL := "res://src/levels/narrows_porto/zone/narrows_wider.tscn"
## Low and high water on a spring tide (D-141).
const LOW := -1.47
const HIGH := 0.67
## The path may be wet only where it leaves the beach, west of here (m).
const BEACH_ENDS := 52.5
## Free width between two pans, kerbs out (m).
const ROOM := 3.0
## Time for an egg to come up from the bottom, 0.5 m at 0.12 m/s, and then some (s).
const RISING := 6.0
const SALT := 3
## The room the salter needs to go around the hearth (m).
const AISLE := 0.9
## How much the finished house may stand out of the grey one that stops Wren (m).
const PROUD := 0.25

var _level: NarrowsWider
var _pans: SaltPans


func before() -> void:
	_level = load(LEVEL).instantiate()
	_level.with_player = false
	add_child(_level)
	_pans = _level.get_node("Saline")


func after() -> void:
	_level.free()


func _pieces(title: String) -> Array:
	return _level.data["pezzi"].filter(
		func(piece: Dictionary) -> bool: return piece["nome"] == title
	)


func test_they_take_the_place_of_grey_pieces_that_exist() -> void:
	for title in _pans.replaces:
		assert_array(_pieces(title)).override_failure_message("no piece " + title).is_not_empty()


func test_every_surface_has_its_material() -> void:
	for mesh: MeshInstance3D in _pans.find_children("*", "MeshInstance3D", true, false):
		if mesh.name.begins_with(FinishedCorner.SHADOW):
			continue
		for i in mesh.mesh.get_surface_count():
			assert_object(mesh.get_active_material(i)).is_not_null()


func test_the_well_fills_with_the_high_water_and_keeps_some() -> void:
	var still := _pans.sea.level
	var water: Node3D = _pans.find_child(SaltPans.WELL, true, false)
	var levels: Array[float] = []
	for tide: float in [LOW, HIGH]:
		_pans.sea.level = tide
		for frame in 2:
			await get_tree().process_frame
		levels.append(water.global_position.y)
	_pans.sea.level = still
	assert_float(levels[1]).is_equal_approx(HIGH, 0.001)
	assert_float(levels[0]).is_greater(LOW + 1.0)
	assert_float(levels[0]).is_less(levels[1])


func test_each_pan_floats_one_egg_more_than_the_one_before() -> void:
	for pan in _pans.pans.size():
		assert_int(_pans.afloat(pan)).is_equal(pan)
		assert_bool(_pans.is_ready(pan)).is_equal(pan == SALT)


func test_an_egg_comes_up_when_the_brine_gets_stronger() -> void:
	var weak: float = _pans.pans[0]["densita"]
	var egg := _pans.eggs_of(0)[0]
	var bottom := egg.global_position.y
	_pans.set_brine(0, 1.2)
	_pans._process(RISING)
	assert_bool(_pans.is_ready(0)).is_true()
	assert_float(egg.global_position.y).is_greater(bottom + 0.2)
	assert_float(egg.global_position.y).is_less(_pans.pans[0]["pelo"] + SaltPans.EGG)
	_pans.set_brine(0, weak)
	_pans._process(RISING)
	assert_float(egg.global_position.y).is_equal_approx(bottom, 0.01)


func test_the_way_there_stays_above_the_highest_tide() -> void:
	var tops := 0
	for piece: Dictionary in _pieces("sentiero a mare"):
		var at: Array = piece["vertici"]
		# The second half of the corners is the top of the piece.
		for i in range(at.size() / 2, at.size(), 3):
			if at[i] > BEACH_ENDS:
				tops += 1
				assert_float(at[i + 1]).is_greater(HIGH + 0.1)
	assert_int(tops).is_greater(0)


func test_two_can_pass_between_the_pans() -> void:
	var kerb := 0.25
	for i in _pans.pans.size():
		for j in range(i + 1, _pans.pans.size()):
			var a: Array = _pans.pans[i]["lati"]
			var b: Array = _pans.pans[j]["lati"]
			var across := maxf(maxf(b[0] - a[2], a[0] - b[2]), maxf(b[1] - a[3], a[1] - b[3]))
			assert_float(across - 2.0 * kerb).is_greater_equal(ROOM - 0.001)


func _box(title: String) -> AABB:
	var points := PackedVector3Array()
	for piece: Dictionary in _pieces(title):
		var at: Array = piece["vertici"]
		for i in range(0, at.size(), 3):
			points.append(Vector3(at[i], at[i + 1], at[i + 2]))
	var box := AABB(points[0], Vector3.ZERO)
	for point in points:
		box = box.expand(point)
	return box


func test_the_fire_burns_inside_the_hearth_and_under_the_pan() -> void:
	var hearth := _box("focolare della salamoia")
	var flames := _pans.fire.position + Vector3.UP * SaltPans.FLAMES.y * 0.5
	assert_bool(hearth.has_point(flames)).is_true()
	assert_float(_pans.fire.position.y + SaltPans.FLAMES.y).is_less(
		_box("padella del sale").position.y
	)


func test_the_smoke_leaves_by_the_chimney_and_the_steam_above_the_roof() -> void:
	var chimney := _box("camino")
	var smoke: SmokeColumn = _pans.get_node("Smoke")
	assert_float(smoke.position.y).is_equal_approx(chimney.end.y, 0.05)
	assert_bool(chimney.grow(0.1).has_point(smoke.position)).is_true()
	assert_float((_pans.get_node("Steam") as SmokeColumn).position.y).is_greater(
		_box("casa della salamoia tetto").end.y - 0.1
	)


func test_there_is_room_to_walk_around_the_hearth() -> void:
	var house := _box("casa della salamoia")
	var hearth := _box("focolare della salamoia")
	var wall := 0.55
	assert_float(hearth.position.z - house.position.z - wall).is_greater(AISLE)
	assert_float(house.end.z - wall - hearth.end.z).is_greater(AISLE)
	assert_float(house.end.x - wall - hearth.end.x).is_greater(AISLE)


## What is seen and what stops her are two models: they have to agree.
func test_the_finished_house_stands_where_the_grey_one_does() -> void:
	var grey := _box("casa della salamoia")
	var walls: MeshInstance3D = _pans.find_child("CasaMuri", true, false)
	var seen := walls.global_transform * walls.get_aabb()
	assert_float(absf(seen.position.x - grey.position.x)).is_less(PROUD)
	assert_float(absf(seen.end.x - grey.end.x)).is_less(PROUD)
	assert_float(absf(seen.position.z - grey.position.z)).is_less(PROUD)
	assert_float(absf(seen.end.z - grey.end.z)).is_less(PROUD)
