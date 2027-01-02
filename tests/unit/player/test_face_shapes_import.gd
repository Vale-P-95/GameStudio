extends GdUnitTestSuite
## The expressions of the face nobody moves stay out of the game, and nothing else changes.

const Trim := preload("res://src/gameplay/player/face_shapes_import.gd")
const BODY := "res://assets/art/3d/characters/wren/definitivo/wren_intero.glb"


func _face(shapes: Array[StringName]) -> ArrayMesh:
	var box := BoxMesh.new().get_mesh_arrays()
	var mesh := ArrayMesh.new()
	var moved: Array[Array] = []
	for i in shapes.size():
		mesh.add_blend_shape(shapes[i])
		var shape: Array = []
		shape.resize(Mesh.ARRAY_TANGENT + 1)
		var points: PackedVector3Array = box[Mesh.ARRAY_VERTEX]
		for j in points.size():
			points[j] += Vector3.UP * (i + 1)
		shape[Mesh.ARRAY_VERTEX] = points
		shape[Mesh.ARRAY_NORMAL] = box[Mesh.ARRAY_NORMAL]
		shape[Mesh.ARRAY_TANGENT] = box[Mesh.ARRAY_TANGENT]
		moved.append(shape)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, box, moved)
	return mesh


func test_only_the_expressions_in_use_and_the_shapes_of_the_body_stay() -> void:
	var whole := _face(
		[&"browInnerUp", &"eyeBlinkLeft", &"jawOpen", &"cor_elbow", &"eyeBlinkRight"]
	)
	var left := Trim.without_unused(whole)
	assert_int(left.get_blend_shape_count()).is_equal(3)
	for i in 3:
		assert_str(left.get_blend_shape_name(i)).is_equal(
			["eyeBlinkLeft", "cor_elbow", "eyeBlinkRight"][i]
		)
		var before: Array = whole.surface_get_blend_shape_arrays(0)[[1, 3, 4][i]]
		var after: Array = left.surface_get_blend_shape_arrays(0)[i]
		assert_array(after[Mesh.ARRAY_VERTEX]).is_equal(before[Mesh.ARRAY_VERTEX])
	assert_array(left.surface_get_arrays(0)).is_equal(whole.surface_get_arrays(0))


func test_a_mesh_with_nothing_to_take_away_is_given_back_as_it_is() -> void:
	var plain := _face([&"eyeBlinkLeft", &"cor_knee"])
	assert_object(Trim.without_unused(plain)).is_same(plain)
	assert_object(Trim.without_unused(null)).is_null()


func test_the_body_of_wren_comes_in_with_the_eyes_and_without_the_rest() -> void:
	var body: Node = auto_free((load(BODY) as PackedScene).instantiate())
	var blinking := 0
	for piece: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for i in piece.get_blend_shape_count():
			assert_bool(Trim.is_unused(piece.mesh.get_blend_shape_name(i))).is_false()
		if piece.find_blend_shape_by_name("eyeBlinkLeft") >= 0:
			blinking += 1
	assert_int(blinking).is_greater(0)
