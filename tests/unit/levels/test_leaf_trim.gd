extends GdUnitTestSuite

const LeafTrim := preload("res://src/levels/narrows_porto/riva/leaf_trim.gd")
const LEAVES := "res://assets/art/environments/narrows_riva/foglie_rupe.tres"
## The box of ginestrone_a on the sheet.
const BOX := Rect2(256.0 / 2048.0, 0.5, 384.0 / 2048.0, 640.0 / 2048.0)


func test_half_a_triangle_stays_inside_half_a_square() -> void:
	var corners: PackedVector2Array = [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1)]
	var half: PackedVector2Array = [Vector2(0, 0), Vector2(0.5, 0), Vector2(0.5, 1), Vector2(0, 1)]
	assert_float(LeafTrim._share(corners, LeafTrim.clip(corners, half))).is_equal_approx(
		0.25, 0.001
	)
	half.reverse()
	assert_float(LeafTrim._share(corners, LeafTrim.clip(corners, half))).is_equal_approx(
		0.25, 0.001
	)


func test_the_far_levels_are_cut_too_and_start_at_the_same_distance() -> void:
	var cut := LeafTrim.trim(_card(BOX, {0.5: PackedInt32Array([0, 1, 2])}))
	var levels: Dictionary = LeafTrim._levels(cut, 0)
	assert_array(levels.keys()).has_size(1)
	assert_float(levels.keys()[0]).is_equal_approx(0.5, 0.0001)
	var far := cut.surface_get_arrays(0)
	far[Mesh.ARRAY_INDEX] = levels.values()[0]
	assert_float(_area(far)).is_between(0.05, 0.45)


func test_a_card_is_cut_inside_itself_and_faces_the_same_way() -> void:
	var card := _card(BOX)
	var cut := LeafTrim.trim(card)
	assert_object(cut).is_not_same(card)
	var before := card.surface_get_arrays(0)
	var after := cut.surface_get_arrays(0)
	assert_float(_area(after)).is_less(_area(before) * 0.6)
	assert_float(_area(after)).is_greater(_area(before) * 0.2)
	assert_float(signf(_facing(after))).is_equal(signf(_facing(before)))
	var places: PackedVector3Array = after[Mesh.ARRAY_VERTEX]
	var uvs: PackedVector2Array = after[Mesh.ARRAY_TEX_UV]
	for i in places.size():
		# The card is one metre wide and tall: a corner stays where its piece of the sheet was.
		var there := (uvs[i] - BOX.position) / BOX.size
		assert_float(places[i].x).is_equal_approx(there.x, 0.002)
		assert_float(places[i].y).is_equal_approx(there.y, 0.002)


func test_a_card_of_another_piece_stays_whole() -> void:
	var cut := LeafTrim.trim(_card(Rect2(0.0, 0.0, 0.25, 0.25)))
	assert_float(_area(cut.surface_get_arrays(0))).is_equal_approx(1.0, 0.001)


func _card(box: Rect2, levels: Dictionary = {}) -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	var low := box.position
	var high := box.end
	arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array(
		[Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(1, 1, 0), Vector3(0, 1, 0)]
	)
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array(
		[low, Vector2(high.x, low.y), high, Vector2(low.x, high.y)]
	)
	arrays[Mesh.ARRAY_NORMAL] = PackedVector3Array(
		[Vector3.BACK, Vector3.BACK, Vector3.BACK, Vector3.BACK]
	)
	arrays[Mesh.ARRAY_TANGENT] = PackedFloat32Array(
		[1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1]
	)
	arrays[Mesh.ARRAY_COLOR] = PackedColorArray(
		[Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE]
	)
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], levels)
	mesh.surface_set_material(0, load(LEAVES))
	return mesh


func _area(arrays: Array) -> float:
	return absf(_facing(arrays))


## The surface of the triangles, seen from the front.
func _facing(arrays: Array) -> float:
	var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var order: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var sum := 0.0
	for i in range(0, order.size(), 3):
		var a := places[order[i]]
		sum += (places[order[i + 1]] - a).cross(places[order[i + 2]] - a).z * 0.5
	return sum
