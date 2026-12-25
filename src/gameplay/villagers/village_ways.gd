## The ways of a village: points joined by stretches that are free to walk. Finds the shortest
## road between two of them, so that a day can change without writing every walk by hand.
##
## In the JSON of the people: "ways": {"well": [x, z], ...}, "links": [["well", "gate"], ...].
class_name VillageWays
extends RefCounted

var _graph := AStar2D.new()
var _ids: Dictionary[String, int] = {}


static func create(points: Dictionary, links: Array) -> VillageWays:
	var ways := VillageWays.new()
	for key: String in points:
		ways._ids[key] = ways._ids.size()
		var at: Array = points[key]
		ways._graph.add_point(ways._ids[key], Vector2(float(at[0]), float(at[1])))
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
