## Ploughed fields: uneven outline and ridges that follow the ground (PloughedField).
extends GdUnitTestSuite

const FIELD := {"id": "field_t", "c": [40, -20], "size": [60, 40], "yaw": 30}


func _slope(x: float, _z: float) -> float:
	return x * 0.1


func test_the_ridges_follow_the_slope() -> void:
	var field: PloughedField = auto_free(PloughedField.new())
	field.setup(FIELD, _slope)
	var highest := FieldRows.LIFT + FieldRows.RIDGE + 0.12
	var strip := field.get_child(0) as MeshInstance3D
	var points: PackedVector3Array = strip.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	assert_int(points.size()).is_greater(3000)
	for i in range(0, points.size(), 97):
		var at := field.transform * strip.transform * points[i]
		assert_float(at.y - _slope(at.x, at.z)).is_between(-FieldRows.SUNK - 0.01, highest)


func test_the_outline_is_not_a_rectangle() -> void:
	var field: PloughedField = auto_free(PloughedField.new())
	field.setup(FIELD, _slope)
	assert_float(field.edge_distance(40.0, -20.0)).is_less(-10.0)
	assert_float(field.edge_distance(100.0, -20.0)).is_greater(5.0)
	var reach := {}
	for z in range(-14, 15, 7):
		var spot := Vector2(30.0, z).rotated(-deg_to_rad(30.0)) + Vector2(40.0, -20.0)
		reach[snappedf(field.edge_distance(spot.x, spot.y), 0.1)] = true
	assert_int(reach.size()).is_greater(2)


func test_the_ridges_face_the_sky() -> void:
	var field: PloughedField = auto_free(PloughedField.new())
	field.setup(FIELD, _slope)
	for strip: MeshInstance3D in field.get_children():
		var normals: PackedVector3Array = strip.mesh.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
		for i in range(0, normals.size(), 97):
			assert_float(normals[i].y).is_greater(0.3)
