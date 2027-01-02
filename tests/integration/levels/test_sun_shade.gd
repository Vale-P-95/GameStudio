extends GdUnitTestSuite
## At dusk the sun does not draw again what the cliff already keeps in the dark (SunShade), and what
## the sun reaches still throws its shadow.

const LEVEL := preload("res://src/levels/narrows_porto/zone/narrows_zone.tscn")
const ShapePieces := preload("res://src/levels/narrows_porto/shape_pieces.gd")
## The evening of porto_luci.json.
const DUSK := 18.4
const NOON := 12.0
const FRONTS: Array[String] = [
	"Loggia/loggia_pesce/LoggiaFacciata",
	"HarbourShore/TideCorner/angolo_marea/muro",
]
## In front of the gate, under the cliff, and on top of it.
const GATE := Vector3(25.5, 3.4, -12.9)
const CLIFF := Vector3(-12.0, 21.5, -52.0)
const SETTLING := 12

var _level: NarrowsZone
var _shade: SunShade


func before() -> void:
	_level = LEVEL.instantiate()
	_level.with_player = false
	add_child(_level)
	_shade = _level.get_node("SunShade")
	for i in SETTLING:
		await get_tree().process_frame


func after() -> void:
	_level.free()


func _shine_at(hour: float) -> void:
	var path: Dictionary = (
		JSON
		. parse_string(FileAccess.get_file_as_string(_level.lighting_path))["day_cycle"]["sun_path"]
	)
	var way: Vector3 = DayNightCycle.sun_over(hour, path["latitude"], path["tilt"])["to_light"]
	_level.get_node("DayNightCycle").set_process(false)
	_level.sun.basis = Basis.looking_at(-way, Vector3.UP)
	_shade._process(0.0)


func _shaded() -> Array[Node]:
	return _level.find_children("*", "GeometryInstance3D", true, false).filter(
		func(drawn: GeometryInstance3D) -> bool:
			return drawn.layers & (SunShade.SHADED_LAYER | SunShade.SHADED_LOW_LAYER) != 0
	)


## If this fails, a wall or the cliff has changed: make the map again with
## tools/pipelines/sun_shade/bake.py.
func test_the_map_is_made_from_the_walls_that_stand() -> void:
	var triangles := 0
	for wall in _shade.map.walls:
		var drawn := _level.get_node_or_null(NodePath(wall)) as MeshInstance3D
		assert_object(drawn).override_failure_message("no wall " + wall).is_not_null()
		if drawn != null:
			@warning_ignore("integer_division")
			triangles += drawn.mesh.get_faces().size() / 3
	assert_int(triangles).is_equal(_shade.map.wall_triangles)
	assert_bool(_shade.is_processing()).is_true()


func test_the_path_of_the_sun_is_the_one_of_the_map() -> void:
	for hour: float in [6.1, 9.0, 12.0, 15.3, DUSK, 18.9]:
		_shine_at(hour)
		var way := _level.sun.global_basis.z
		assert_int(_shade.map.stretch_at(way)).is_greater_equal(0)


func test_at_dusk_the_sun_leaves_out_what_stands_behind_the_cliff() -> void:
	_shine_at(DUSK)
	var body := Vector3(1.0, 1.8, 1.0)
	assert_bool(_shade.is_shaded(AABB(GATE - body * Vector3(0.5, 0.0, 0.5), body))).is_true()
	assert_bool(_shade.is_shaded(AABB(CLIFF - body * Vector3(0.5, 0.0, 0.5), body))).is_false()
	assert_int(_shaded().size()).is_greater(1000)
	# A wall is left out only when it stands in the shade of other walls.
	var drawn := 0
	for wall in _shade.map.walls:
		var it := _level.get_node(NodePath(wall)) as MeshInstance3D
		var place := _shade.place_of(it, it.global_transform * it.get_aabb())
		var is_drawn := it.layers & _level.sun.shadow_caster_mask != 0
		assert_bool(is_drawn).is_equal(not _shade.is_hidden(place))
		drawn += int(is_drawn)
	assert_int(drawn).is_greater(0)


## Just behind a wall the squares of the map are too wide: these are known one by one. If this
## fails, one of them has changed: make the map again with tools/pipelines/sun_shade/bake.py.
func test_at_dusk_the_fronts_behind_the_walls_are_left_out_too() -> void:
	_shine_at(DUSK)
	for title: String in FRONTS:
		var front := _level.get_node(title) as MeshInstance3D
		assert_bool(_shade.is_shaded(front.global_transform * front.get_aabb())).is_false()
		assert_int(front.layers & _level.sun.shadow_caster_mask).is_equal(0)
	_shine_at(NOON)
	for title: String in FRONTS:
		var front := _level.get_node(title) as MeshInstance3D
		assert_int(front.layers & _level.sun.shadow_caster_mask).is_not_equal(0)


## Only the sun leaves them out: lanterns and open sky draw what they drew.
func test_the_other_lights_still_draw_what_is_in_the_shade() -> void:
	_shine_at(DUSK)
	var open_sky := _level.get_node("OpenSky") as Light3D
	assert_int(_level.sun.shadow_caster_mask & SunShade.SHADED_LAYER).is_equal(0)
	assert_int(open_sky.shadow_caster_mask & SunShade.SHADED_LAYER).is_not_equal(0)
	assert_int(open_sky.shadow_caster_mask & SunShade.SHADED_LOW_LAYER).is_equal(0)
	for flame: Light3D in _level.get_node("Lanterne").find_children("*", "Light3D", true, false):
		assert_int(flame.shadow_caster_mask & SunShade.SHADED_LAYER).is_not_equal(0)
		assert_int(flame.shadow_caster_mask & SunShade.SHADED_LOW_LAYER).is_not_equal(0)


func test_with_a_sun_the_map_does_not_know_everything_throws_its_shadow() -> void:
	_shine_at(DUSK)
	_level.sun.basis = Basis.looking_at(Vector3(0.0, -1.0, 0.1).normalized(), Vector3.UP)
	_shade._process(0.0)
	assert_array(_shaded()).is_empty()


func test_the_rooms_throw_their_shadow_in_pieces_with_every_triangle() -> void:
	for room: LitRoom in _level.find_children("*", "LitRoom", false, false):
		for whole: MeshInstance3D in room.find_children("Ombra*", "MeshInstance3D", true, false):
			var faces := 0
			for piece: MeshInstance3D in whole.get_children():
				assert_str(piece.name).starts_with(ShapePieces.PIECE)
				faces += piece.mesh.get_faces().size()
			assert_int(faces).is_greater(0)
			assert_int(faces).is_equal(ShapePieces.whole_of(whole).get_faces().size())
			assert_object(whole.mesh).is_null()
