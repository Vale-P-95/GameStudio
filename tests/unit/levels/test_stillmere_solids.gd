extends GdUnitTestSuite
## What stood in Stillmere without stopping Wren: the far keep and the hand-placed alders.


func test_the_towers_and_walls_of_the_keep_are_solid() -> void:
	var keep := (
		auto_free(KeepSilhouette.create(func(_x: float, _z: float) -> float: return 0.0)) as Node3D
	)
	var shapes := keep.get_node("Solid").get_children()
	assert_int(shapes.size()).is_equal(5)


func test_an_alder_marked_solid_has_a_stem() -> void:
	var entry := {"piece": "stillmere_alder_a", "x": 0.0, "y": 0.0, "z": 0.0, "yaw": 0.0, "sy": 1.0}
	entry["solid"] = true
	var tree := auto_free(StillmereLevels._build_alder(entry)) as Node3D
	assert_object(tree.get_node_or_null("Trunk")).is_not_null()
	entry["solid"] = false
	var bush := auto_free(StillmereLevels._build_alder(entry)) as Node3D
	assert_object(bush.get_node_or_null("Trunk")).is_null()
