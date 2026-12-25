## The banks of red earth held by roots of the plate cedar-deep-1-rocce-terreni. They lie where a
## slope climbs beside running water or a trodden way: the current eats its foot, feet wear it bare,
## and the roots of the cedars above come into sight. They follow the ground and stand out of it by
## less than 40 cm, so they have no collision and change no height.
class_name RedBanks
extends Node3D

const SHADER := preload("res://assets/art/shaders/red_bank.gdshader")
const MODELS: Array[String] = ["cd_bank_a", "cd_bank_b", "cd_bank_c"]
## Slope (rise over run) and length up the slope (m) the models are built for, half their width.
const MODEL_SLOPE := 0.70
const MODEL_LENGTH := 2.8
const HALF_WIDTH := 1.9
## Slopes that wear to bare earth: less steep keeps its turf, steeper is rock (CliffDressing).
const SLOPE_FROM := 0.46
const SLOPE_TO := 0.74
## Steps of the search along a line and distances of the foot of a bank from its middle (m).
const ALONG := 2.0
const FEET_OF_PATH: Array[float] = [2.2, 3.0, 4.0, 5.2]
const FEET_OF_RIVER: Array[float] = [2.6, 3.4, 4.4, 5.6]
## Two banks in a row leave this much between their middles (m), and grown ground is this uneven.
const SPACING := 4.6
## The turf gives way in stretches of about this size (m), where the noise is over WORN.
const STRETCH := 38.0
const WORN := 0.06
const UNEVEN := 0.32
const FROM_PATHS := 2.0
const FROM_OBJECTS := 3.4
const VISIBLE_TO := 130.0
const CELL := 48.0
## Ground layers that the shader lays on the earth, the turf and the roots.
const LAYERS: Dictionary[String, String] = {"earth": "red_earth", "turf": "humus", "bark": "cedar"}

var _layout: StillmereLayout
var _height_at: Callable
var _skip: Array = []
var _objects := PackedVector2Array()
var _paths: Array[PackedVector2Array] = []
var _wear := FastNoiseLite.new()


## The places of the banks, foot of the model first. `skip`: areas [x0, x1, z0, z1] with walls of
## their own. Always the same for the same land.
func find(layout: StillmereLayout, height_at: Callable, skip: Array) -> Array[Transform3D]:
	_layout = layout
	_height_at = height_at
	_skip = skip
	_wear.seed = 4242
	_wear.frequency = 1.0 / STRETCH
	for item: Dictionary in layout.data.get("objects", []):
		_objects.append(Vector2(float(item["x"]), float(item["z"])))
	var lines: Array = [[_points(layout.data["river"]["pts"]), FEET_OF_RIVER]]
	var paths := layout.paths()
	for key: String in paths:
		var points := _points(paths[key]["pts"])
		_paths.append(points)
		if paths[key]["kind"] != "rope":
			lines.append([points, FEET_OF_PATH])
	var found: Array[Transform3D] = []
	for line: Array in lines:
		_along(line[0], line[1], found)
	return found


## Lays the models. `land` names the painted ground (GroundPlates) that covers them, `patches` are
## the colours of the land (GroundPatches).
func build(spots: Array[Transform3D], land: String, patches: Dictionary) -> void:
	var paint := ShaderMaterial.new()
	paint.shader = SHADER
	for part: String in LAYERS:
		paint.set_shader_parameter(
			part + "_paint", load(GroundPlates.path(land, LAYERS[part], "albedo"))
		)
	var metres := GroundPlates.metres(land)
	paint.set_shader_parameter("earth_metres", float(metres[LAYERS["earth"]]))
	paint.set_shader_parameter("turf_metres", float(metres[LAYERS["turf"]]))
	GroundPatches.apply(paint, patches)
	var groups: Dictionary[String, Array] = {}
	for i in spots.size():
		var at := spots[i].origin
		var key := (
			"%s_%d_%d" % [MODELS[i % MODELS.size()], floori(at.x / CELL), floori(at.z / CELL)]
		)
		if not groups.has(key):
			groups[key] = []
		groups[key].append(spots[i])
	for key in groups:
		var origin: Vector3 = groups[key][0].origin
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = CliffDressing.mesh_of(key.left(MODELS[0].length()))
		if many.mesh == null:
			continue
		many.instance_count = groups[key].size()
		for i in many.instance_count:
			many.set_instance_transform(i, groups[key][i].translated(-origin))
		var part := MultiMeshInstance3D.new()
		part.name = key
		part.position = origin
		part.multimesh = many
		part.material_override = paint
		part.visibility_range_end = VISIBLE_TO
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(part)


## Paints bare red earth round and under each bank, so that the model grows out of it.
static func paint(ground: LandGround, spots: Array[Transform3D], layer: int) -> void:
	for spot in spots:
		var up := -Vector2(spot.basis.z.x, spot.basis.z.z).normalized()
		var foot := Vector2(spot.origin.x, spot.origin.z)
		var side := up.orthogonal() * HALF_WIDTH * 0.7
		var middle := foot + up * MODEL_LENGTH * 0.36
		var line := [[middle.x - side.x, middle.y - side.y], [middle.x + side.x, middle.y + side.y]]
		ground.paint_line(line, 0.9, 1.3, layer, 1.0, 1.4)


func _along(points: PackedVector2Array, feet: Array[float], found: Array[Transform3D]) -> void:
	for i in points.size() - 1:
		var way := points[i + 1] - points[i]
		var steps := maxi(1, int(way.length() / ALONG))
		for step in steps:
			var middle := points[i] + way * (float(step) / steps)
			for hand: float in [-1.0, 1.0]:
				var out := way.normalized().orthogonal() * hand
				for reach in feet:
					if _try(middle + out * reach, out, found):
						break


## Adds a bank with its foot at `foot` when the ground there suits one.
func _try(foot: Vector2, out: Vector2, found: Array[Transform3D]) -> bool:
	if _is_walled(foot) or _wear.get_noise_2dv(foot) < WORN:
		return false
	var rise := _rise(foot + out * 1.2)
	var slope := rise.length()
	if slope < SLOPE_FROM or slope > SLOPE_TO or rise.dot(out) < slope * 0.7:
		return false
	var up := rise / slope
	for other in found:
		if Vector2(other.origin.x, other.origin.z).distance_to(foot) < SPACING:
			return false
	var middle := foot + up * MODEL_LENGTH * 0.42
	var low := _ground(foot)
	var climb := (_ground(foot + up * 2.3) - low) / 2.3
	if climb < SLOPE_FROM * 0.9 or not _is_clear(middle):
		return false
	# The ground under the model must be near enough to a plane, or a side would hang in the air.
	for across: float in [-HALF_WIDTH, 0.0, HALF_WIDTH]:
		for along: float in [0.0, 1.2, 2.3]:
			var real := _ground(foot + up * along + up.orthogonal() * across)
			if absf(real - low - climb * along) > UNEVEN:
				return false
	var turn := Basis(Vector3.UP, atan2(-up.x, -up.y))
	var tip := Basis(Vector3.RIGHT, atan(climb) - atan(MODEL_SLOPE))
	var size := 0.80 + 0.30 * absf(sin(foot.x * 1.7 + foot.y * 2.3))
	found.append(Transform3D((turn * tip).scaled(Vector3.ONE * size), Vector3(foot.x, low, foot.y)))
	return true


func _is_walled(foot: Vector2) -> bool:
	for area: Array in _skip:
		if foot.x > area[0] and foot.x < area[1] and foot.y > area[2] and foot.y < area[3]:
			return true
	return false


## True when no object and no path is near.
func _is_clear(middle: Vector2) -> bool:
	for object in _objects:
		if object.distance_to(middle) < FROM_OBJECTS:
			return false
	for path in _paths:
		for i in path.size() - 1:
			var near := Geometry2D.get_closest_point_to_segment(middle, path[i], path[i + 1])
			if near.distance_to(middle) < FROM_PATHS:
				return false
	return true


func _rise(at: Vector2) -> Vector2:
	var b := 1.5
	return (
		Vector2(
			_ground(at + Vector2(b, 0.0)) - _ground(at - Vector2(b, 0.0)),
			_ground(at + Vector2(0.0, b)) - _ground(at - Vector2(0.0, b))
		)
		/ (b * 2.0)
	)


## Height of the ground; far under it past the edge of the land, where nothing can stand.
func _ground(at: Vector2) -> float:
	var level := float(_height_at.call(at.x, at.y))
	return level if is_finite(level) else -1000.0


static func _points(pairs: Array) -> PackedVector2Array:
	var points := PackedVector2Array()
	for pair: Array in pairs:
		points.append(Vector2(float(pair[0]), float(pair[1])))
	return points
