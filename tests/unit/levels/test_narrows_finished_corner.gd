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


func _corners(level: NarrowsPorto) -> Array[Node]:
	return level.find_children("*", "FinishedCorner", false, false)


func test_the_corners_take_the_place_of_grey_pieces_that_stay_solid() -> void:
	var level := _level(false)
	var names := {}
	for piece: Dictionary in level.data["pezzi"]:
		names[piece["nome"]] = true
	for ladder: Dictionary in level.data["scale_a_pioli"]:
		names[ladder.get("nome", "")] = true
	for corner: FinishedCorner in _corners(level):
		for title in corner.replaces:
			assert_bool(names.has(title)).override_failure_message("no piece " + title).is_true()
	await get_tree().physics_frame
	var query := PhysicsPointQueryParameters3D.new()
	query.position = WALL
	var found := level.get_world_3d().direct_space_state.intersect_point(query)
	assert_array(found).is_not_empty()


func test_every_surface_of_the_corners_has_its_material() -> void:
	for corner: FinishedCorner in _corners(_level(false)):
		var drawn := corner.find_children("*", "MeshInstance3D", true, false)
		assert_array(drawn).is_not_empty()
		for mesh: MeshInstance3D in drawn:
			if mesh.name.begins_with(FinishedCorner.SHADOW):
				continue
			# Ropes and flames are made in code, and dressed there.
			if mesh.mesh is PrimitiveMesh or mesh.material_override != null:
				assert_object(mesh.get_active_material(0)).is_not_null()
				continue
			for i in mesh.mesh.get_surface_count():
				assert_object(mesh.get_surface_override_material(i)).is_not_null()


func test_the_paving_gives_back_light_only_by_day() -> void:
	var front := FinishedCorner.bounce(Vector3(0.0, 0.6, 0.8), 2.0, 0.35)
	var behind := FinishedCorner.bounce(Vector3(0.0, 0.6, -0.8), 2.0, 0.35)
	assert_float(behind).is_equal_approx(front * 0.35, 0.001)
	assert_float(FinishedCorner.bounce(Vector3(0.0, -0.3, 0.9), 2.0, 0.35)).is_equal(0.0)


func test_every_corner_throws_its_shadow_with_a_plain_shape() -> void:
	for corner: FinishedCorner in _corners(_level(false)):
		for title in corner.casters:
			assert_object(corner.find_child(title, true, false)).is_not_null()
		# The lanterns are small enough to throw their own.
		if not corner.flames.is_empty():
			continue
		var plain: MeshInstance3D = corner.find_child(FinishedCorner.SHADOW + "*", true, false)
		assert_object(plain).is_not_null()
		assert_int(plain.cast_shadow).is_equal(
			GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		)


func test_far_meshes_take_over_where_the_near_ones_end() -> void:
	var seen := 0
	for corner: FinishedCorner in _corners(_level(false)):
		for title in corner.far_from:
			var near: MeshInstance3D = corner.find_child(title, true, false)
			var far: MeshInstance3D = corner.find_child(FinishedCorner.FAR + title, true, false)
			assert_float(far.visibility_range_begin).is_less(near.visibility_range_end)
			assert_float(near.visibility_range_end_margin).is_equal(0.0)
			assert_float(near.visibility_range_end).is_greater(0.0)
			seen += 1
	assert_int(seen).is_greater(2)


## Left out of LevelBlend, a mesh would jump to its far one in a single frame.
func test_every_level_of_the_harbour_changes_over_a_moment() -> void:
	var level := _level(false)
	assert_object(level.get_node_or_null("LevelBlend")).is_not_null()
	var joined: Dictionary[Node, bool] = {}
	# Twigs and needles of the trees end before their level does: nothing takes their place.
	var ending: Dictionary[Node, bool] = {}
	for switch in LevelBlend.switches_of(
		level.find_children("*", "GeometryInstance3D", true, false)
	):
		for node in switch.near:
			(ending if switch.far.is_empty() else joined)[node] = true
	for corner: FinishedCorner in _corners(level):
		for title in corner.far_from:
			(
				assert_bool(joined.has(corner.find_child(title, true, false)))
				. override_failure_message("%s: %s cambia di colpo" % [corner.name, title])
				. is_true()
			)
	for plants: ShorePlants in level.find_children("*", "ShorePlants", true, false):
		for drawn: MeshInstance3D in plants.find_children("*", "MeshInstance3D", false, false):
			if drawn.has_meta(ShorePlants.ENDS):
				continue
			var end := drawn.visibility_range_end
			if end > 0.0 and end < plants.until[-1]:
				var is_level := range(ShorePlants.LEVELS).any(
					func(i: int) -> bool:
						return is_equal_approx(TideCorner.level_range(i, plants.until).y, end)
				)
				assert_bool((joined if is_level else ending).has(drawn)).is_true()


func test_lanterns_burn_at_sunset_and_not_at_noon() -> void:
	assert_float(FinishedCorner.dusk(sin(deg_to_rad(47.0)))).is_equal(0.0)
	assert_float(FinishedCorner.dusk(sin(deg_to_rad(2.0)))).is_equal(1.0)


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


func test_every_lamp_has_a_large_place_for_its_shadow() -> void:
	var before := get_viewport().get_positional_shadow_atlas_quadrant_subdiv(3)
	var level := _level(false)
	var lamps := level.find_children("*", "OmniLight3D", true, false).filter(
		func(lamp: OmniLight3D) -> bool: return lamp.shadow_enabled
	)
	assert_array(lamps).is_not_empty()
	# Four parts of four squares each, and a lamp takes two squares: never more than eight in view.
	for title: String in level.data["luoghi"]:
		var eye := NarrowsPorto.point_of(level.data["luoghi"][title]["punto"]) + Vector3.UP * 1.6
		for turn in 24:
			var ahead := Vector3.FORWARD.rotated(Vector3.UP, TAU * turn / 24.0)
			var seen := lamps.filter(_may_be_seen.bind(eye, ahead))
			assert_int(seen.size()).override_failure_message(title).is_less_equal(8)
	for quarter in 4:
		(
			assert_int(level.get_viewport().get_positional_shadow_atlas_quadrant_subdiv(quarter))
			. is_equal(Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4)
		)
	level.get_parent().remove_child(level)
	assert_int(get_viewport().get_positional_shadow_atlas_quadrant_subdiv(3)).is_equal(before)


func test_no_lamp_draws_the_bed_of_the_sea() -> void:
	var bed: MeshInstance3D = _level(false).get_node("Sea/Bed")
	assert_int(bed.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)


## True if some of what `lamp` lights is in the picture from `eye`, and near enough for its shadow.
func _may_be_seen(lamp: OmniLight3D, eye: Vector3, ahead: Vector3) -> bool:
	var to := lamp.global_position - eye
	if to.length() > lamp.distance_fade_shadow + lamp.distance_fade_length:
		return false
	return to.length() < lamp.omni_range or to.dot(ahead) > to.length() * 0.5 - lamp.omni_range
