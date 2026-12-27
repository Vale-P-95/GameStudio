extends GdUnitTestSuite

const OBJECTS := "res://src/levels/hollow_plains/data/hollow_plains_objects.json"


func _placer(objects: Array) -> ObjectPlacer:
	var placer: ObjectPlacer = auto_free(ObjectPlacer.new())
	placer.build(
		objects, ObjectPlacer.load_kinds(OBJECTS), func(_x: float, _z: float) -> float: return 3.0
	)
	return placer


func test_every_kit_piece_has_its_model() -> void:
	var kinds := ObjectPlacer.load_kinds(OBJECTS)
	for kind: String in kinds:
		if not kinds[kind].has("kit"):
			continue
		var piece := String(kinds[kind]["kit"])
		(
			assert_object(KitLibrary.mesh(piece, 0))
			. override_failure_message("no model for %s" % piece)
			. is_not_null()
		)
		if kinds[kind]["collide"] == "kit":
			assert_array(KitLibrary.shapes(piece)).is_not_empty()


func test_a_building_has_levels_shadow_body_and_doors() -> void:
	var placer := _placer([{"k": "inn", "x": 0, "z": 0, "yaw": 90, "zone": "t", "open": true}])
	var inn := placer.get_child(0) as KitBuilding
	assert_float(inn.position.y).is_equal(3.0)
	var near := inn.get_node("LOD0") as MeshInstance3D
	var far := inn.get_node("LOD2") as MeshInstance3D
	assert_float(near.visibility_range_end).is_less(far.visibility_range_end)
	assert_int(near.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	assert_object(inn.get_node("Shadow")).is_not_null()
	assert_int(inn.get_node("Body").get_child_count()).is_greater(0)
	assert_object(inn.get_node("inn_door")).is_not_null()


func test_a_heavy_building_can_set_its_own_detail_distances() -> void:
	var placer := _placer([{"k": "castle_keep", "x": 0, "z": 0, "yaw": 0, "zone": "t"}])
	var keep := placer.get_child(0) as KitBuilding
	assert_float((keep.get_node("LOD0") as MeshInstance3D).visibility_range_end).is_equal(19.0)
	assert_float((keep.get_node("LOD1") as MeshInstance3D).visibility_range_end).is_equal(60.0)


func test_an_open_door_turns_on_its_hinge() -> void:
	var door := {"yaw": 90.0, "open": -70.0}
	var closed := KitBuilding.door_basis(door, false)
	var open := KitBuilding.door_basis(door, true)
	assert_float(rad_to_deg(closed.x.angle_to(open.x))).is_equal_approx(70.0, 0.01)
	assert_float(open.y.y).is_equal_approx(1.0, 0.001)


func test_small_pieces_keep_every_level_at_the_same_spots() -> void:
	var wall := {"k": "drystone_a", "x": 1, "z": 1, "yaw": 0, "zone": "t"}
	var other := {"k": "drystone_a", "x": 4, "z": 1, "yaw": 0, "zone": "t"}
	var placer := _placer([wall, other])
	var counts := []
	var shadow_counts := []
	for child in placer.get_children():
		if child is not MultiMeshInstance3D:
			continue
		var group := child as MultiMeshInstance3D
		var count := group.multimesh.instance_count
		if group.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			shadow_counts.append(count)
		else:
			assert_int(group.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
			counts.append(count)
	assert_array(counts).is_equal([2, 2, 2])
	assert_array(shadow_counts).is_equal([2])


func test_a_retaining_wall_keeps_its_own_height() -> void:
	var item := {"k": "wall_low_end", "x": 1, "z": 1, "yaw": 0, "zone": "t", "y": 7.5, "up": 0.5}
	assert_float((_placer([item]).get_child(0) as Node3D).position.y).is_equal(8.0)


## At 22 m the lighter model made boards and beams melt before the eye.
func test_a_house_changes_model_farther_than_asked_and_in_order() -> void:
	var ends := KitBuilding.changes([26.0, 40.0])
	assert_float(ends[0]).is_equal_approx(26.0 * KitBuilding.LATER, 0.001)
	assert_float(ends[1]).is_greater(ends[0] * 1.3)
	assert_float(KitBuilding.changes([22.0, 90.0])[1]).is_equal(90.0)
