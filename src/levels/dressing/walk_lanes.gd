## The ground a walker needs: a lane along every path and the middle of every point of interest.
## Measured exactly, unlike the coarse cells that keep props away, so that a stone beside a road
## stays solid and only one that reaches into the lane does not.
class_name WalkLanes
extends RefCounted

## Half width of the lane along a path (m): Wren is 0.7 wide.
const HALF_LANE := 0.8

var _paths: Array[PackedVector2Array] = []
var _spots: PackedVector2Array = []


func _init(layout: StillmereLayout) -> void:
	for info: Dictionary in layout.paths().values():
		var line := PackedVector2Array()
		for point: Array in info["pts"]:
			line.append(Vector2(float(point[0]), float(point[1])))
		_paths.append(line)
	for entry: Dictionary in layout.pois():
		_spots.append(Vector2(float(entry["x"]), float(entry["z"])))


## True when a stone at `at` reaching `reach` metres leaves every lane and spot open.
func leaves_open(at: Vector2, reach: float) -> bool:
	var keep := reach + HALF_LANE
	for spot in _spots:
		if at.distance_to(spot) < keep:
			return false
	for line in _paths:
		for i in line.size() - 1:
			var near := Geometry2D.get_closest_point_to_segment(at, line[i], line[i + 1])
			if at.distance_to(near) < keep:
				return false
	return true
