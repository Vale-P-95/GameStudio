extends GdUnitTestSuite
## Round minimap and notebook map (I-15: only noted places are drawn):
## projection, discovery radius, filtering of known places, save.


func _landmark(id: StringName, at: Vector3, knowledge: MapKnowledge, sheet := &"") -> MapLandmark:
	var landmark := MapLandmark.new()
	landmark.id = id
	landmark.sheet = sheet
	landmark.knowledge = knowledge
	landmark.position = at
	add_child(landmark)
	landmark.set_physics_process(false)
	return auto_free(landmark) as MapLandmark


func test_minimap_projection_is_north_up_around_the_player() -> void:
	var centre := Vector3(10.0, 3.0, 10.0)
	var east := MapProjection.to_minimap(Vector3(14.0, 0.0, 10.0), centre, 2.0)
	var north := MapProjection.to_minimap(Vector3(10.0, 9.0, 6.0), centre, 2.0)
	assert_vector(east).is_equal_approx(Vector2(8.0, 0.0), Vector2.ONE * 0.001)
	assert_vector(north).is_equal_approx(Vector2(0.0, -8.0), Vector2.ONE * 0.001)


func test_heading_ignores_height_and_defaults_up() -> void:
	assert_vector(MapProjection.heading(Vector3(0.0, 1.0, 0.0))).is_equal(Vector2.UP)
	var dir := MapProjection.heading(Vector3(3.0, 5.0, 0.0))
	assert_vector(dir).is_equal_approx(Vector2.RIGHT, Vector2.ONE * 0.001)


func test_page_projection_fits_the_rect_inside_the_page() -> void:
	var rect := Rect2(Vector2(-10.0, -10.0), Vector2(20.0, 20.0))
	var page := Rect2(Vector2.ZERO, Vector2(200.0, 100.0))
	var centre := MapProjection.to_page(Vector3.ZERO, rect, page)
	var corner := MapProjection.to_page(Vector3(10.0, 0.0, 10.0), rect, page)
	assert_vector(centre).is_equal_approx(Vector2(100.0, 50.0), Vector2.ONE * 0.001)
	assert_vector(corner).is_equal_approx(Vector2(150.0, 100.0), Vector2.ONE * 0.001)


func test_fit_rect_keeps_a_minimum_span() -> void:
	var rect := MapProjection.fit_rect(PackedVector2Array([Vector2(5.0, 5.0)]), 2.0, 70.0)
	assert_vector(rect.size).is_equal(Vector2(70.0, 70.0))
	assert_vector(rect.get_center()).is_equal_approx(Vector2(5.0, 5.0), Vector2.ONE * 0.001)


func test_torn_outline_is_stable_for_a_seed() -> void:
	var a := MapProjection.torn_outline(Vector2.ZERO, 10.0, 42)
	var b := MapProjection.torn_outline(Vector2.ZERO, 10.0, 42)
	assert_bool(a == b).is_true()


func test_reach_is_horizontal_and_inclusive() -> void:
	assert_bool(MapKnowledge.in_reach(Vector3.ZERO, Vector3(9.0, 50.0, 0.0), 9.0)).is_true()
	assert_bool(MapKnowledge.in_reach(Vector3.ZERO, Vector3(6.5, 0.0, 6.5), 9.0)).is_false()


func test_notice_notes_only_places_within_their_radius() -> void:
	var knowledge := MapKnowledge.new()
	var near := _landmark(&"near", Vector3(5.0, 0.0, 0.0), knowledge)
	var far := _landmark(&"far", Vector3(30.0, 0.0, 0.0), knowledge)
	var noted := knowledge.notice(Vector3.ZERO, [near, far])
	assert_array(noted).contains_exactly([&"near"])
	assert_bool(knowledge.is_known(&"far")).is_false()
	assert_array(knowledge.notice(Vector3.ZERO, [near, far])).is_empty()


func test_note_signals_once() -> void:
	var knowledge := MapKnowledge.new()
	assert_bool(knowledge.note(&"pond")).is_true()
	assert_bool(knowledge.note(&"pond")).is_false()
	assert_bool(knowledge.note(&"")).is_false()
	assert_array(knowledge.known()).contains_exactly([&"pond"])


func test_minimap_draws_only_known_places_on_owned_sheets() -> void:
	var knowledge := MapKnowledge.new()
	var known := _landmark(&"known", Vector3.ZERO, knowledge)
	var unknown := _landmark(&"unknown", Vector3.ONE, knowledge)
	var sheeted := _landmark(&"sheeted", Vector3.ONE, knowledge, &"north")
	knowledge.note(&"known")
	knowledge.note(&"sheeted")
	var minimap := auto_free(Minimap.new()) as Minimap
	minimap.knowledge = knowledge
	minimap.landmarks = [known, unknown, sheeted]
	assert_array(minimap.shown_landmarks()).contains_exactly([known])
	knowledge.add_sheet(&"north")
	assert_array(minimap.shown_landmarks()).contains_exactly([known, sheeted])


func test_knowledge_survives_a_save() -> void:
	var knowledge := MapKnowledge.new()
	knowledge.note(&"shelter")
	knowledge.add_sheet(&"north")
	var loaded := MapKnowledge.new()
	loaded.load_state(knowledge.save_state())
	assert_bool(loaded.is_known(&"shelter")).is_true()
	assert_bool(loaded.has_sheet(&"north")).is_true()
	assert_bool(loaded.is_known(&"pond")).is_false()
