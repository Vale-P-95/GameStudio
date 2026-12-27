## The ways of a village: points joined by stretches that are free to walk. Finds the shortest
## road between two of them, so that a day can change without writing every walk by hand.
##
## In the JSON of the people: "ways": {"well": [x, z, height of the floor], ...}, and
## "links": [["well", "gate"], ...].
class_name VillageWays
extends RefCounted

var _graph := AStar2D.new()
var _ids: Dictionary[String, int] = {}
var _heights: Dictionary[Vector2, float] = {}


static func create(points: Dictionary, links: Array) -> VillageWays:
	var ways := VillageWays.new()
	for key: String in points:
		ways._ids[key] = ways._ids.size()
		var at: Array = points[key]
		var spot := Vector2(float(at[0]), float(at[1]))
		ways._graph.add_point(ways._ids[key], spot)
		if at.size() > 2:
			ways._heights[spot] = float(at[2])
	for link: Array in links:
		ways._graph.connect_points(ways._ids[link[0]], ways._ids[link[1]])
	return ways


func has(point: String) -> bool:
	return _ids.has(point)


## The points to walk through from `from` to `to`, both included; empty when no road joins them.
func between(from: String, to: String) -> Array[Vector2]:
	var road: Array[Vector2] = []
	road.assign(Array(_graph.get_point_path(_ids[from], _ids[to])))
	return road


## Height of the floor at one of the points; NAN when it is not written.
func height_of(point: Vector2) -> float:
	return _heights.get(point, NAN)
