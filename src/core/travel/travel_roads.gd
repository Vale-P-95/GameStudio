## The roads of one land cut into short stretches, built from the `paths` of its layout.
## Animal trails, water lanes, ropes, slides and stairs are not roads.
class_name TravelRoads
extends RefCounted

const ROAD_KINDS: PackedStringArray = [
	"road", "trail", "loop", "return", "boardwalk", "street", "shortcut"
]
## Side of the squares of the lookup grid (m).
const GRID := 16.0
## Spacing of the points a stretch is made of (m).
const STEP := 1.0

## Stretch id -> its points on the ground plane.
var stretches: Dictionary[String, PackedVector2Array] = {}

var _grid: Dictionary[Vector2i, Array] = {}


## Builds the map from `paths` ({name: {kind, pts}}), cut every `length` metres.
static func build(paths: Dictionary, length: float) -> TravelRoads:
	var map := TravelRoads.new()
	for key: String in paths:
		var info: Dictionary = paths[key]
		if not ROAD_KINDS.has(String(info.get("kind", ""))):
			continue
		map._add_path(key, info["pts"], length)
	return map


## Id of the stretch nearest to `at`, within `reach` metres, or "" off the road.
func nearest(at: Vector2, reach: float) -> String:
	var best := ""
	var best_distance := reach * reach
	var cell := Vector2i((at / GRID).floor())
	for dx in range(-1, 2):
		for dy in range(-1, 2):
			for entry: Array in _grid.get(cell + Vector2i(dx, dy), []):
				var distance := at.distance_squared_to(entry[0])
				if distance <= best_distance:
					best_distance = distance
					best = entry[1]
	return best


## Middle point of a stretch.
func middle(id: String) -> Vector2:
	var points := stretches[id]
	return points[points.size() / 2]


func _add_path(key: String, pts: Array, length: float) -> void:
	var here := Vector2(float(pts[0][0]), float(pts[0][1]))
	var walked := 0.0
	_add_point("%s:0" % key, here)
	for i in range(1, pts.size()):
		var to := Vector2(float(pts[i][0]), float(pts[i][1]))
		var count := maxi(ceili(here.distance_to(to) / STEP), 1)
		var from := here
		for k in range(1, count + 1):
			var next := from.lerp(to, float(k) / count)
			walked += here.distance_to(next)
			here = next
			_add_point("%s:%d" % [key, floori(walked / length)], here)


func _add_point(id: String, at: Vector2) -> void:
	if not stretches.has(id):
		stretches[id] = PackedVector2Array()
	stretches[id].append(at)
	var cell := Vector2i((at / GRID).floor())
	if not _grid.has(cell):
		_grid[cell] = []
	_grid[cell].append([at, id])
