extends GdUnitTestSuite
## The modelled props of the Stillmere arenas (design/levels/stillmere/stillmere-level-design.md,
## 4.1-4.4b): every piece loads with its levels of detail, blocks where it must, and the springs
## of ink go to rest.

const SOLIDS: Array[String] = [
	"marsh_islet_a",
	"marsh_islet_b",
	"marsh_wreck_a",
	"marsh_wreck_b",
	"marsh_mooring_post",
	"marsh_trap_lever",
	"marsh_gravel_bar",
]


func _root() -> Node3D:
	return auto_free(Node3D.new())


func test_solid_pieces_have_every_level_of_detail_and_a_collision() -> void:
	for piece in SOLIDS:
		var body := SinkProps.add_piece(_root(), "Piece", piece, Vector3.ZERO)
		for level in 3:
			var part := body.get_node("LOD%d" % level) as MeshInstance3D
			assert_object(part.mesh).override_failure_message(piece).is_not_null()
		var shapes := body.find_children("*", "CollisionShape3D", true, false)
		assert_array(shapes).override_failure_message(piece).is_not_empty()


func test_islets_keep_their_place_and_take_the_radius_of_the_layout() -> void:
	var root := _root()
	SinkProps.add_islets(root, [{"id": "I1", "x": 5.0, "z": -7.0, "r": 18.0}], 0.5)
	var islet := root.get_node("I1") as StaticBody3D
	assert_vector(islet.position).is_equal(Vector3(5.0, 0.5, -7.0))
	assert_float((islet.get_node("LOD0") as Node3D).scale.x).is_equal_approx(2.0, 0.001)


func test_fever_reeds_fill_the_zone_the_same_way_every_time() -> void:
	var first := _root()
	var second := _root()
	SinkProps.add_fever_reeds(first, 12.0, 0.0, 7)
	SinkProps.add_fever_reeds(second, 12.0, 0.0, 7)
	assert_int(first.get_child_count()).is_greater(1)
	assert_int(first.get_child_count()).is_equal(second.get_child_count())
	for i in first.get_child_count():
		var here := (first.get_child(i) as Node3D).position
		assert_vector(here).is_equal((second.get_child(i) as Node3D).position)
		assert_float(Vector2(here.x, here.z).length()).is_less(13.0)


func test_a_spring_on_the_ground_has_a_rim_and_one_in_the_lake_has_none() -> void:
	var ground := _root()
	var lake := _root()
	var material := SinkProps.add_ink_spring(ground, 3.5, 0.05, true)
	SinkProps.add_ink_spring(lake, 6.0, 2.7, false)
	assert_object(material.shader).is_not_null()
	assert_bool(ground.has_node("InkRim")).is_true()
	assert_bool(lake.has_node("InkRim")).is_false()
	assert_float((lake.get_node("InkPool") as Node3D).position.y).is_equal_approx(2.7, 0.001)
