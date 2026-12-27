extends GdUnitTestSuite
## The lighter model of the heaviest buildings is cut from the rich one by relod.py: its stones and
## boards stay where they were, so the change of level does not redraw the wall.

const PIECES: Array[String] = [
	"coast_lee_shop",
	"coast_late_lane_gable",
	"forest_loggers_house",
	"hold_barge",
	"hold_canal_400_bridge"
]
## A tenth of a millimetre.
const STEP := Vector3.ONE * 0.0001


func test_the_lighter_model_is_made_of_points_of_the_rich_one() -> void:
	for piece in PIECES:
		var rich := _points(piece, 0)
		var light := _points(piece, 1)
		var strangers := 0
		for point: Vector3 in light:
			strangers += int(not rich.has(point))
		# The leaves left grow a little to cover for those that are gone, so their points do move.
		# A model built on its own shares next to nothing with the rich one.
		(
			assert_int(strangers)
			. override_failure_message(
				"%s: %d points of LOD1 are not in LOD0: run relod.py on it" % [piece, strangers]
			)
			. is_less(light.size() / 2)
		)


func test_the_lighter_model_is_much_lighter() -> void:
	for piece in PIECES:
		assert_int(_triangles(piece, 1)).is_less(_triangles(piece, 0) * 0.65)


func _points(piece: String, level: int) -> Dictionary:
	var points := {}
	var mesh := KitLibrary.mesh(piece, level)
	for surface in mesh.get_surface_count():
		var place: PackedVector3Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
		for point in place:
			points[point.snapped(STEP)] = true
	return points


func _triangles(piece: String, level: int) -> int:
	var count := 0
	var mesh := KitLibrary.mesh(piece, level)
	for surface in mesh.get_surface_count():
		count += (mesh.surface_get_arrays(surface)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return count
