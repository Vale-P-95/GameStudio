extends GdUnitTestSuite
## The chart of the harbour: notes and destination kept on file, places where the land has them,
## page and ground agreeing, the sign of the destination held inside the picture.

const FILE := "user://test_chart_notes.json"
const CHART := "res://src/levels/narrows_porto/data/harbour_chart.json"
const ZONES := "res://src/levels/narrows_porto/data/zone_grigio.json"


func after_test() -> void:
	DirAccess.remove_absolute(FILE)


func test_notes_and_destination_survive_on_file() -> void:
	var notes := ChartNotes.new()
	notes.open(FILE)
	notes.add(Vector3(1.0, 2.0, 3.0), &"chest", '  Rope by the "wreck"  ')
	notes.set_destination(Vector3(4.0, 5.0, 6.0), "UI.CHART.INN", false)
	var again := ChartNotes.new()
	again.open(FILE)
	assert_int(again.notes.size()).is_equal(1)
	assert_str(again.notes[0]["text"]).is_equal('Rope by the "wreck"')
	assert_str(String(again.notes[0]["sign"])).is_equal("chest")
	assert_vector(again.destination["at"]).is_equal(Vector3(4.0, 5.0, 6.0))
	again.remove(0)
	again.clear_destination()
	notes.open(FILE)
	assert_array(notes.notes).is_empty()
	assert_dict(notes.destination).is_empty()


func test_a_broken_file_gives_an_empty_chart() -> void:
	for text: String in ["{ half", "[]", '{"notes": [{"at": [1]}, 7], "destination": {"at": "x"}}']:
		var file := FileAccess.open(FILE, FileAccess.WRITE)
		file.store_string(text)
		file.close()
		var notes := ChartNotes.new()
		notes.open(FILE)
		assert_array(notes.notes).is_empty()
		assert_dict(notes.destination).is_empty()


func test_a_place_is_reached_on_its_own_floor_only() -> void:
	var notes := ChartNotes.new()
	notes.set_destination(Vector3(0.0, 23.0, 0.0), "UI.CHART.INN", false)
	assert_bool(notes.is_reached(Vector3(1.0, 0.8, 0.0), 3.5, 3.0)).is_false()
	assert_bool(notes.is_reached(Vector3(1.0, 23.0, 0.0), 3.5, 3.0)).is_true()
	notes.set_destination(Vector3(0.0, 23.0, 0.0), "UI.CHART.POINT", true)
	assert_bool(notes.is_reached(Vector3(1.0, 0.8, 0.0), 3.5, 3.0)).is_true()


func test_every_place_of_the_chart_is_on_it_and_named() -> void:
	var chart: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CHART))
	var land: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ZONES))
	var places := ChartScreen.places_of(chart["places"], land["luoghi"])
	assert_int(places.size()).is_equal((chart["places"] as Array).size())
	var rect := Rect2(chart["rect"][0], chart["rect"][1], chart["rect"][2], chart["rect"][3])
	for place in places:
		assert_bool(rect.has_point(MapProjection.flat(place["at"]))).is_true()
		assert_str(tr(place["name"])).is_not_equal(place["name"])


func test_page_and_ground_agree_at_every_zoom() -> void:
	var view := auto_free(ChartView.new()) as ChartView
	view.notes = ChartNotes.new()
	view.land = Rect2(-62.0, -72.0, 160.0, 90.0)
	view.size = Vector2(1152.0, 648.0)
	view.covered = 296.0
	for zoom: float in [view.farthest(), 1.45, 4.0]:
		view.zoom = zoom
		view.centre_on(Vector2(14.8, -8.4))
		var at := view.to_land(view.to_page(Vector2(14.8, -8.4)))
		assert_vector(at).is_equal_approx(Vector2(14.8, -8.4), Vector2.ONE * 0.01)
		assert_float(view.to_page(view.land.position).x).is_less_equal(0.5)


func test_the_sign_stays_inside_the_picture() -> void:
	var picture := Vector2(1152.0, 648.0)
	var seen := WaypointSign.hold(Vector2(500.0, 300.0), false, picture)
	assert_vector(seen["way"]).is_equal(Vector2.ZERO)
	for spot: Vector2 in [Vector2(9000.0, 20.0), Vector2(-50.0, 9000.0), Vector2(576.0, 324.0)]:
		for behind: bool in [false, true]:
			var held := WaypointSign.hold(spot, behind, picture)
			assert_bool(Rect2(Vector2.ZERO, picture).has_point(held["at"])).is_true()
	# Behind her and to the right on the mirrored picture: the way is to the left.
	assert_float(WaypointSign.hold(Vector2(900.0, 324.0), true, picture)["way"].x).is_less(0.0)
