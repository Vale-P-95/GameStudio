## The finished corner of the harbour, and the way back from deep water.
extends GdUnitTestSuite

const SCENE := "res://src/levels/narrows_porto/narrows_porto.tscn"
## Walls the grey plan drew in the corner, now drawn by the model.
const WALL := Vector3(9.9, 5.0, -13.0)
## Out to sea, over the bed (x, z).
const OFFSHORE := Vector2(-21.0, 20.0)


func _level(with_player: bool) -> NarrowsPorto:
	var level: NarrowsPorto = load(SCENE).instantiate()
	level.with_player = with_player
	add_child(level)
	return auto_free(level)


func test_the_corner_takes_the_place_of_grey_pieces_that_stay_solid() -> void:
	var level := _level(false)
	var corner: FinishedCorner = level.get_node("Loggia")
	var names := {}
	for piece: Dictionary in level.data["pezzi"]:
		names[piece["nome"]] = true
	for title in corner.replaces:
		assert_bool(names.has(title)).override_failure_message("no piece " + title).is_true()
	await get_tree().physics_frame
	var query := PhysicsPointQueryParameters3D.new()
	query.position = WALL
	var found := level.get_world_3d().direct_space_state.intersect_point(query)
	assert_array(found).is_not_empty()


func test_every_surface_of_the_corner_has_its_material() -> void:
	var corner: FinishedCorner = _level(false).get_node("Loggia")
	var drawn := corner.find_children("*", "MeshInstance3D", true, false)
	assert_array(drawn).is_not_empty()
	for mesh: MeshInstance3D in drawn:
		for i in mesh.mesh.get_surface_count():
			assert_object(mesh.get_surface_override_material(i)).is_not_null()


func test_the_paving_gives_back_light_only_by_day() -> void:
	assert_float(FinishedCorner.bounce(Vector3.UP, 2.0)).is_equal(2.0)
	assert_float(FinishedCorner.bounce(Vector3(0.0, -0.3, 0.9), 2.0)).is_equal(0.0)


func test_deep_water_gives_wren_back_to_the_shore_and_never_lifts_her() -> void:
	var level := _level(true)
	await get_tree().physics_frame
	level.go_to("Spiaggia")
	for i in 60:
		await get_tree().physics_frame
	var shore := level.player.global_position
	for time in 5:
		level.player.global_position = Vector3(OFFSHORE.x, -1.52, OFFSHORE.y)
		await get_tree().physics_frame
		await get_tree().physics_frame
	assert_float(level.player.global_position.distance_to(shore)).is_less(0.3)
