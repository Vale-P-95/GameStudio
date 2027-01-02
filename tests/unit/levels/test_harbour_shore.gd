## The shore of the new harbour: all it names exists, and nothing grows where one walks.
extends GdUnitTestSuite

const SCENE := "res://src/levels/narrows_porto/riva/harbour_shore.tscn"
const LAYOUT := "res://src/levels/narrows_porto/data/porto_grigio.json"
## Half the width that has to stay free on the main routes and on the others (m).
const MAIN_HALF := 1.0
const SIDE_HALF := 0.6
## A plant higher or lower than this from the route is on another terrace (m).
const SAME_FLOOR := 1.0
## The rooms of the inn and of the sail loft, inside the walls (x, z, width, depth).
const ROOMS := {
	"prato_locanda": Rect2(11.44, -63.56, 13.12, 8.12),
	"prato_veleria": Rect2(10.44, -41.56, 13.12, 5.12),
}

var _shore: HarbourShore
var _layout: Dictionary


func before() -> void:
	_shore = (load(SCENE) as PackedScene).instantiate()
	_layout = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))


func after() -> void:
	_shore.free()


func _plantings() -> Array[ShorePlants]:
	var found: Array[ShorePlants] = []
	for child in _shore.get_children():
		if child is ShorePlants:
			found.append(child)
	return found


func test_every_replaced_piece_is_in_the_layout() -> void:
	var titles := {}
	for piece: Dictionary in _layout["pezzi"]:
		titles[piece["nome"]] = true
	for title in _shore.replaces + _shore.gives_ground_to:
		assert_bool(titles.has(title)).override_failure_message(title).is_true()


func test_every_ground_is_in_the_model() -> void:
	var built := _shore.model.instantiate()
	for title in _shore.grounds:
		var ground := built.find_child(title, true, false)
		assert_object(ground).override_failure_message(title).is_not_null()
	built.free()


func test_no_meadow_lies_on_the_floor_of_a_house() -> void:
	var built := _shore.model.instantiate()
	for title: String in ROOMS:
		var room: Rect2 = ROOMS[title]
		var faces := (built.find_child(title, true, false) as MeshInstance3D).mesh.get_faces()
		assert_int(faces.size()).is_greater(0)
		var covered := 0
		for i in range(0, faces.size(), 3):
			var middle := (faces[i] + faces[i + 1] + faces[i + 2]) / 3.0
			if room.has_point(Vector2(middle.x, middle.z)):
				covered += 1
		assert_int(covered).override_failure_message(title).is_equal(0)
	built.free()


func test_everything_laid_has_all_its_levels() -> void:
	assert_int(_plantings().size()).is_equal(10)
	for group in _plantings():
		assert_int(group.planting.places.size()).is_equal(group.planting.kinds.size())
		var kinds := {}
		for kind in group.planting.kinds:
			kinds[kind] = true
		for kind: String in kinds:
			for level in ShorePlants.LEVELS:
				assert_object(group.mesh_of(kind, level)).is_not_null()


func test_nothing_grows_on_a_route() -> void:
	var on_the_way: PackedStringArray = []
	for title: String in _layout["percorsi"]:
		var route: Dictionary = _layout["percorsi"][title]
		var points: Array = route["punti"]
		var floor_y := float(points[0][1])
		if not is_equal_approx(floor_y, route["arrivo"]):
			continue  # a stair: it runs between walls
		var half := MAIN_HALF if route["principale"] else SIDE_HALF
		for i in points.size() - 1:
			var from := Vector2(points[i][0], points[i][2])
			var to := Vector2(points[i + 1][0], points[i + 1][2])
			for group in _plantings():
				for place in group.planting.places:
					var at := Vector2(place.origin.x, place.origin.z)
					var near := Geometry2D.get_closest_point_to_segment(at, from, to)
					var level := absf(place.origin.y - floor_y) < SAME_FLOOR
					if level and near.distance_to(at) < half:
						on_the_way.append("%s: %s" % [title, place.origin])
	assert_str("\n".join(on_the_way)).is_empty()


func test_only_rocks_within_reach_are_solid() -> void:
	var zones: Array[Rect2] = [Rect2(0.0, 0.0, 10.0, 5.0)]
	assert_bool(HarbourShore.can_be_reached(Vector3(3.0, 20.0, 2.0), zones)).is_true()
	assert_bool(HarbourShore.can_be_reached(Vector3(3.0, 0.0, 6.0), zones)).is_false()


func test_the_light_shadows_of_the_low_plants_can_be_made_whole_again() -> void:
	var shore := (load(SCENE) as PackedScene).instantiate()
	var plants := shore.get_node("Plants") as ShorePlants
	# Alone in the tree: the plants are laid when it is ready.
	shore.remove_child(plants)
	shore.free()
	add_child(auto_free(plants))
	assert_bool(plants.lightened).is_true()
	assert_int(_casting(plants)).is_greater(0)
	var light := _casting(plants)
	plants.lightened = false
	# Every plant throws its own shadow again, the far ones too.
	assert_int(_casting(plants)).is_greater(light)
	plants.lightened = true
	assert_int(_casting(plants)).is_equal(light)
	plants.middle_lightened = false
	assert_int(_casting(plants)).is_greater(light)
	plants.middle_lightened = true
	assert_int(_casting(plants)).is_equal(light)


func test_the_needles_of_the_pines_are_cut_sharp_only_with_fsr_2() -> void:
	var shore := (load(SCENE) as PackedScene).instantiate()
	var pines := shore.get_node("Pines") as ShorePlants
	shore.remove_child(pines)
	shore.free()
	var screen := get_viewport()
	var before := screen.scaling_3d_mode
	screen.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	add_child(auto_free(pines))
	await get_tree().process_frame
	assert_array(_shaders(pines)).contains([ShorePlants.FADED_NEEDLES])
	assert_array(_shaders(pines)).not_contains([ShorePlants.SHARP_NEEDLES])
	screen.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2
	await get_tree().process_frame
	assert_array(_shaders(pines)).contains([ShorePlants.SHARP_NEEDLES, ShorePlants.STILL_NEEDLES])
	assert_array(_shaders(pines)).not_contains([ShorePlants.FADED_NEEDLES])
	screen.scaling_3d_mode = before
	await get_tree().process_frame


func _shaders(plants: ShorePlants) -> Array:
	var worn := []
	for drawn: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
		for i in drawn.mesh.get_surface_count():
			var material := drawn.mesh.surface_get_material(i) as ShaderMaterial
			if material != null and material.shader not in worn:
				worn.append(material.shader)
	return worn


## The plants that both show and throw their own shadow.
func _casting(plants: ShorePlants) -> int:
	# The thorns that stop her are a child too: only what is drawn counts.
	return plants.find_children("*", "MeshInstance3D", false, false).reduce(
		func(count: int, drawn: MeshInstance3D) -> int:
			return count + int(drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON),
		0
	)
