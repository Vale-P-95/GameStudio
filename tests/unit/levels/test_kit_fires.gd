extends GdUnitTestSuite
## KitFires: the braziers, ovens and torches of the kit burn with the fire of the game.

## The cell of the kit atlas that shines (see tools/blender/fire_beds/strip_painted_fire.py).
const LIT := Rect2(0.490, 0.365, 0.020, 0.020)


func test_every_fire_is_complete() -> void:
	for piece: String in KitFires.data():
		for spec: Dictionary in KitFires.data()[piece]:
			assert_int((spec["at"] as Array).size()).is_equal(3)
			assert_bool(KitFires.BEDS.has(spec["bed"])).is_true()
			var fire: HearthFire = auto_free(KitFires.create(spec))
			assert_float(fire.size.x).is_between(0.1, 1.6)
			assert_float(fire.seen_from).is_greater(0.0)


## A rebuild of the kit brings the orange cones back: strip_painted_fire.py takes them out again.
func test_no_model_keeps_painted_flames_where_its_fire_burns() -> void:
	for piece: String in KitFires.data():
		var mesh := KitLibrary.mesh(piece, 0)
		assert_object(mesh).override_failure_message("no model of %s" % piece).is_not_null()
		var left := 0
		for spec: Dictionary in KitFires.data()[piece]:
			left += _lit_triangles(mesh, spec)
		assert_int(left).override_failure_message("%s still has painted fire" % piece).is_equal(0)


func test_one_fire_for_each_spot_with_the_scale_of_the_piece() -> void:
	var parent: Node3D = auto_free(Node3D.new())
	add_child(parent)
	var spots: Array[Transform3D] = [
		Transform3D.IDENTITY, Transform3D(Basis.from_scale(Vector3.ONE * 2.0), Vector3(9, 0, 0))
	]
	KitFires.light_up(parent, "marsh_fire_bowl", spots)
	assert_int(parent.get_child_count()).is_equal(2)
	var foot := float(KitFires.data()["marsh_fire_bowl"][0]["at"][1])
	assert_float((parent.get_child(1) as Node3D).position.y).is_equal_approx(foot * 2.0, 0.001)
	KitFires.light_up(parent, "a piece without fire", spots)
	assert_int(parent.get_child_count()).is_equal(2)


## Where a piece burns by itself the layout adds neither a second fire nor a second lamp.
func test_the_layout_does_not_light_the_same_hearth_twice() -> void:
	var host: Node3D = auto_free(Node3D.new())
	add_child(host)
	KitFires.light_up(host, "floe_brazier", [Transform3D(Basis.IDENTITY, Vector3(1, 0, 2))])
	var flat := func(_x: float, _z: float) -> float: return 0.0
	var data := {
		"fires": [[1.0, 2.0, 0.5, 0.8], [30.0, 2.0, 0.5, 0.8]],
		"lamps": [[1.0, 2.0, 2.0, "#ff0000", 4.0, 22.0], [30.0, 2.0, 2.0, "#ffb060", 1.0, 6.0]],
	}
	var lights := VillageLights.build(host, data, flat)
	assert_int(lights._lamps.size()).is_equal(1)
	assert_int(lights.find_children("Fire*", "Node3D", false, false).size()).is_equal(1)
	var fire := host.get_child(0) as HearthFire
	assert_float(fire._light.omni_range).is_equal(22.0)


func _lit_triangles(mesh: Mesh, spec: Dictionary) -> int:
	var at := Vector3(spec["at"][0], spec["at"][1], spec["at"][2])
	var wide := float(spec["size"][0])
	var tall := float(spec["size"][1])
	var box := AABB(at - Vector3(wide * 0.5, 0.05, wide * 0.5), Vector3(wide, tall * 1.5, wide))
	var found := 0
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		if arrays[Mesh.ARRAY_TEX_UV] == null or arrays[Mesh.ARRAY_INDEX] == null:
			continue
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var places: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var corners: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for i in range(0, corners.size(), 3):
			if LIT.has_point(places[corners[i]]) and box.has_point(points[corners[i]]):
				found += 1
	return found
