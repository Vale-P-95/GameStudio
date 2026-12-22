extends GdUnitTestSuite
## SlingSwing: the held sling bends along its SLING-* chain and carries a separate stone.

const SLING_HAND := "res://src/gameplay/player/equipment/sling_hand.tscn"
const HIP_MODEL := "res://assets/art/3d/weapons/hero/wpn_hero_sling.glb"
const POLES := ["punt_pole", "marsh_fork", "halberd"]
## Wren's fist closes around about 4.5 cm; past this the hand sinks into the shaft.
const FIST_LIMIT := 0.06


func _sling() -> SlingSwing:
	var sling: SlingSwing = auto_free((load(SLING_HAND) as PackedScene).instantiate())
	add_child(sling)
	return sling


## Typical diameter of the shaft within 3 cm of the grip (the median skips a
## cord or a hook that leaves the shaft there).
func _grip_width(model: Node) -> float:
	var distances: Array[float] = []
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.mesh.get_surface_count():
			var points: PackedVector3Array = mesh.mesh.surface_get_arrays(surface)[
				Mesh.ARRAY_VERTEX
			]
			for point in points:
				if absf(point.y) < 0.03:
					distances.append(Vector2(point.x, point.z).length())
	assert_array(distances).is_not_empty()
	distances.sort()
	return distances[floori(distances.size() * 0.5)] * 2.0


func test_held_sling_gets_springs_from_the_cords_to_the_pouch() -> void:
	var sling := _sling()
	assert_object(sling.simulator).is_not_null()
	assert_int(sling.simulator.setting_count).is_equal(1)
	assert_str(sling.simulator.get_root_bone_name(0)).is_equal("SLING-1")
	assert_str(sling.simulator.get_end_bone_name(0)).is_equal("SLING-4")


func test_stone_is_a_separate_node_that_can_be_hidden() -> void:
	var stone := _sling().stone()
	assert_object(stone).is_not_null()
	stone.visible = false
	assert_bool(stone.is_visible_in_tree()).is_false()


func test_held_sling_grip_fits_the_fist() -> void:
	assert_float(_grip_width(_sling())).is_between(0.03, FIST_LIMIT)


func test_pole_shafts_fit_the_fist() -> void:
	for id: String in POLES:
		var path := "res://assets/art/3d/weapons/hero/wpn_hero_%s.glb" % id
		var model: Node = auto_free((load(path) as PackedScene).instantiate())
		assert_float(_grip_width(model)).override_failure_message(id).is_less(FIST_LIMIT)


func test_hip_sling_hangs_down_from_the_belt_loop() -> void:
	var model: Node = auto_free((load(HIP_MODEL) as PackedScene).instantiate())
	var mesh: MeshInstance3D = model.find_children("*", "MeshInstance3D", true, false)[0]
	var box := mesh.mesh.get_aabb()
	assert_float(box.end.y).is_less(0.05)
	assert_float(box.position.y).is_between(-0.45, -0.25)


func test_missing_skeleton_leaves_the_sling_rigid() -> void:
	var sling: SlingSwing = auto_free(SlingSwing.new())
	add_child(sling)
	assert_object(sling.simulator).is_null()
