## Where Wren can stand and whether she can get there from a path of the land, asked to the
## physics without walking: a flood over a fine grid that climbs what she climbs, drops what she
## survives and takes the ladders. On the generous side: "no way" must be true.
extends RefCounted

enum Way { REACHED, CUT_OFF, UNKNOWN }

const CELL := 0.5
## Of an edge or of a jump down (m): the pull up of Wren and a fall that does not hurt.
const CLIMB := 2.2
const DROP := 6.0
## Cells from the foot of an edge to the first room over it.
const EDGE_STEPS := 3
## More floors than this one over the other in a column are not looked at.
const STOREYS := 6
const STEEP_DEGREES := 52.0
const UNDER_HIT := 0.05
## A little less than her body, lifted over steps and slopes, as hero_driver.gd does.
const SLIM := 0.06
const LIFT := 0.42
const SHORTER := 0.5
## Two spots are joined when both low rays are clear, or the high one: over a fence.
const LOW_RAYS: Array[float] = [0.9, 1.5]
const OVER := 2.3
## A cell this near to the line of a path belongs to it (m), if not on another storey.
const PATH_HALF := 1.0
const SAME_STOREY := 2.5
## Spots looked at before giving up without an answer.
const MOST_SPOTS := 30000
const LADDER_NEAR := 1.2
const LAYER_WORLD := 1

var _world: StillmereWorld
var _hero: Player
var _shape := CapsuleShape3D.new()
## Cell -> heights of the paths there, and the spots already known to be joined to one.
var _goals: Dictionary[Vector2i, PackedFloat32Array] = {}
var _path_spots: PackedVector3Array = []
var _known: Dictionary[Vector3i, bool] = {}
var _ladders: Array[KitLadder] = []


func _init(world: StillmereWorld) -> void:
	_world = world
	_hero = world.player as Player
	var body := _hero.body_shape.shape as CapsuleShape3D
	_shape.radius = body.radius - SLIM
	_shape.height = body.height - SHORTER
	for node in world.get_tree().get_nodes_in_group(KitLadder.GROUP):
		_ladders.append(node as KitLadder)


## Takes the paths of the land as the places she comes from. The boat is not walked.
func use_paths(left_out: Array[String]) -> void:
	for node in _world.get_node("Paths").get_children():
		var path := node as Path3D
		if path == null or left_out.has(path.get_meta("kind", "")):
			continue
		for i in range(1, path.curve.point_count):
			var from := path.curve.get_point_position(i - 1)
			var to := path.curve.get_point_position(i)
			var steps := maxi(ceili(from.distance_to(to) / CELL), 1)
			for step in steps + 1:
				add_goal(from.lerp(to, float(step) / steps))


## One more place that she surely gets to.
func add_goal(at: Vector3) -> void:
	_path_spots.append(at)
	var reach := ceili(PATH_HALF / CELL)
	var middle := _cell(at)
	for x in range(-reach, reach + 1):
		for z in range(-reach, reach + 1):
			var cell := middle + Vector2i(x, z)
			var heights: PackedFloat32Array = _goals.get(cell, PackedFloat32Array())
			if heights.is_empty() or absf(heights[-1] - at.y) > CELL:
				heights.append(at.y)
				_goals[cell] = heights


## Height of the ground between its points: `height_at` answers with that of the nearest corner,
## half a metre off on a steep slope. NAN outside the land.
static func ground_at(world: StillmereWorld, x: float, z: float) -> float:
	var left := floorf(x)
	var back := floorf(z)
	var far := lerpf(world.height_at(left, back), world.height_at(left + 1.0, back), x - left)
	var near := lerpf(
		world.height_at(left, back + 1.0), world.height_at(left + 1.0, back + 1.0), x - left
	)
	return lerpf(far, near, z - back)


## Heights of the floors at a spot between two heights, the highest first.
func floors(x: float, z: float, low: float, high: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var ground := ground_at(_world, x, z)
	var bottom := low if is_nan(ground) else maxf(low, ground)
	var top := high
	for i in STOREYS:
		if top <= bottom:
			break
		var hit := _ray(Vector3(x, top, z), Vector3(x, bottom, z))
		if hit.is_empty():
			break
		var at: float = (hit["position"] as Vector3).y
		var tilt := (hit["normal"] as Vector3).angle_to(Vector3.UP)
		if not _is_terrain(hit["collider"]) and rad_to_deg(tilt) <= STEEP_DEGREES:
			out.append(at)
		top = at - UNDER_HIT
	if not is_nan(ground) and ground >= low and ground <= high and not _is_steep(x, z):
		out.append(ground)
	return out


## True when her body has room with the feet at `feet`.
func has_room(feet: Vector3) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = _shape
	query.transform.origin = feet + Vector3.UP * (_shape.height * 0.5 + LIFT)
	query.collision_mask = _hero.collision_mask
	query.exclude = [_hero.get_rid()]
	return _space().intersect_shape(query, 1).is_empty()


## Places to stand from which a sphere touches her body, the easiest first.
func around(middle: Vector3, reach: float) -> PackedVector3Array:
	var out: Array[Vector3] = []
	for share: float in [0.55, 0.4, 0.7, 0.85, 0.25]:
		for i in 12:
			var out_of := Vector2.RIGHT.rotated(TAU * (i + share) / 12.0) * reach * share
			var x := middle.x + out_of.x
			var z := middle.z + out_of.y
			for height in floors(x, z, middle.y - reach - 1.4, middle.y + reach):
				var feet := Vector3(x, height, z)
				if touches(feet, middle, reach) and has_room(feet):
					out.append(feet)
	return PackedVector3Array(out)


## True when the body of Wren at `feet` is well inside a sphere.
func touches(feet: Vector3, middle: Vector3, reach: float) -> bool:
	var chest := feet
	chest.y = clampf(middle.y, feet.y + _shape.radius, feet.y + _shape.height)
	return chest.distance_to(middle) < reach + _shape.radius * 0.5


## Is there a way from a path to `spot`? The search goes backwards, from the spot.
func way_to(spot: Vector3) -> Way:
	var goal := _nearest_path(spot)
	var first := _key(spot)
	var come_from: Dictionary[Vector3i, Vector3i] = {first: first}
	# Spots by whole metres still to go: a cheap queue that takes the nearest first.
	var waiting: Dictionary[int, Array] = {_gap(spot, goal): [spot]}
	while not waiting.is_empty():
		var nearest: int = waiting.keys().min()
		var row := waiting[nearest]
		var here: Vector3 = row.pop_back()
		if row.is_empty():
			waiting.erase(nearest)
		if _is_joined(here):
			_remember(_key(here), come_from)
			return Way.REACHED
		if come_from.size() > MOST_SPOTS:
			return Way.UNKNOWN
		for next in _before(here):
			var key := _key(next)
			if come_from.has(key):
				continue
			come_from[key] = _key(here)
			(waiting.get_or_add(_gap(next, goal), []) as Array).append(next)
	return Way.CUT_OFF


## The spots from which she gets to `here` in one step.
func _before(here: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	for side: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		var found := false
		for step in range(1, EDGE_STEPS + 1):
			var x := snappedf(here.x, CELL) + side.x * CELL * step
			var z := snappedf(here.z, CELL) + side.y * CELL * step
			for height in floors(x, z, here.y - CLIMB, here.y + DROP):
				var from := Vector3(x, height, z)
				# Further than one step only to climb or drop: the rim takes the room between.
				if step > 1 and absf(height - here.y) < LIFT:
					continue
				if has_room(from) and _is_open(from, here):
					out.append(from)
					found = true
			if found:
				break
	for ladder in _ladders:
		if not is_instance_valid(ladder):
			continue
		var foot := ladder.hold_at(ladder.foot.y)
		if ladder.exit.distance_to(here) < LADDER_NEAR:
			out.append_array(_standing_at(foot))
		elif Vector2(foot.x - here.x, foot.z - here.z).length() < LADDER_NEAR:
			if absf(foot.y - here.y) < CLIMB:
				out.append_array(_standing_at(ladder.exit))
	return out


func _standing_at(at: Vector3) -> PackedVector3Array:
	var out := PackedVector3Array()
	for height in floors(at.x, at.z, at.y - CLIMB, at.y + CLIMB):
		out.append(Vector3(at.x, height, at.z))
	return out


func _is_open(a: Vector3, b: Vector3) -> bool:
	var top := maxf(a.y, b.y)
	var low := LOW_RAYS.all(func(lift: float) -> bool: return _is_clear(a, b, top + lift))
	return low or _is_clear(a, b, top + OVER)


## Both ways: a shell of triangles may stop a ray from one side only.
func _is_clear(a: Vector3, b: Vector3, height: float) -> bool:
	var from := Vector3(a.x, height, a.z)
	var to := Vector3(b.x, height, b.z)
	return _ray(from, to).is_empty() and _ray(to, from).is_empty()


func _is_joined(at: Vector3) -> bool:
	if _known.has(_key(at)):
		return true
	for height: float in _goals.get(_cell(at), PackedFloat32Array()):
		if absf(height - at.y) < SAME_STOREY:
			return true
	return false


func _remember(key: Vector3i, come_from: Dictionary[Vector3i, Vector3i]) -> void:
	while not _known.has(key):
		_known[key] = true
		key = come_from[key]


func _nearest_path(at: Vector3) -> Vector3:
	var best := at
	var gap := INF
	for spot in _path_spots:
		var far := at.distance_squared_to(spot)
		if far < gap:
			gap = far
			best = spot
	return best


func _is_steep(x: float, z: float) -> bool:
	var slope := Vector2(
		ground_at(_world, x + CELL, z) - ground_at(_world, x - CELL, z),
		ground_at(_world, x, z + CELL) - ground_at(_world, x, z - CELL)
	)
	return rad_to_deg(atan(slope.length() / (CELL * 2.0))) > STEEP_DEGREES


func _is_terrain(body: Object) -> bool:
	return body == null or body == _world.terrain or _world.terrain.is_ancestor_of(body as Node)


func _ray(from: Vector3, to: Vector3) -> Dictionary:
	return _space().intersect_ray(PhysicsRayQueryParameters3D.create(from, to, LAYER_WORLD))


func _space() -> PhysicsDirectSpaceState3D:
	return _world.get_world_3d().direct_space_state


static func _gap(at: Vector3, goal: Vector3) -> int:
	return int(at.distance_to(goal))


static func _cell(at: Vector3) -> Vector2i:
	return Vector2i(roundi(at.x / CELL), roundi(at.z / CELL))


static func _key(at: Vector3) -> Vector3i:
	return Vector3i(roundi(at.x / CELL), roundi(at.y / CELL), roundi(at.z / CELL))
