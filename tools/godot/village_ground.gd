## Where a person can walk in a level: floors, steps and obstacles read from its colliders, and
## roads between two points. Used by the tools of the villages, never by the game.
extends RefCounted

## Side of a cell, highest step up or down between two of them (m).
const CELL := 0.25
const STEP := 0.32
## Radius and height of the free space around who walks.
const ROOM := Vector2(0.34, 1.55)
## The lowest of it does not count: thresholds, stones, planks.
const LOW := 0.38
const LAYER_WORLD := 1
const MOST_CELLS := 60000
const AROUND: Array[Vector2i] = [
	Vector2i(1, 0),
	Vector2i(0, 1),
	Vector2i(-1, 0),
	Vector2i(0, -1),
	Vector2i(1, 1),
	Vector2i(-1, 1),
	Vector2i(-1, -1),
	Vector2i(1, -1),
]

## Bodies that do not count: the people themselves.
var ignored: Array[RID] = []

var _space: PhysicsDirectSpaceState3D
var _ray := PhysicsRayQueryParameters3D.new()
var _room := PhysicsShapeQueryParameters3D.new()
var _free: Dictionary[Vector3i, bool] = {}


func _init(world: World3D, without: Array[RID]) -> void:
	_space = world.direct_space_state
	ignored = without
	_ray.collision_mask = LAYER_WORLD
	_ray.exclude = without
	var capsule := CapsuleShape3D.new()
	capsule.radius = ROOM.x
	capsule.height = ROOM.y - LOW
	_room.shape = capsule
	_room.collision_mask = LAYER_WORLD
	_room.exclude = without


## Height of the floor under a point, looked for from `up` over it to `down` under it; NAN when
## there is none.
func floor_at(at: Vector3, up := 0.6, down := 1.2) -> float:
	_ray.from = at + Vector3.UP * up
	_ray.to = at + Vector3.DOWN * down
	var hit := _space.intersect_ray(_ray)
	return NAN if hit.is_empty() else (hit["position"] as Vector3).y


## Names of what stands in the way of a person whose feet are at `at`.
func blocked_by(at: Vector3) -> Array[String]:
	_room.transform.origin = at + Vector3.UP * (LOW + (ROOM.y - LOW) * 0.5)
	var names: Array[String] = []
	for hit: Dictionary in _space.intersect_shape(_room, 6):
		var body := hit["collider"] as Node
		names.append("%s/%s" % [body.get_parent().name, body.name])
	return names


## True when one walks straight from a to b on a floor without steps too high.
func is_open(a: Vector3, b: Vector3) -> bool:
	var count := ceili(Vector2(b.x - a.x, b.z - a.z).length() / 0.15)
	var last := a.y
	for i in range(1, count + 1):
		var at := a.lerp(b, float(i) / count)
		at.y = last
		var height := floor_at(at)
		if is_nan(height) or absf(height - last) > STEP:
			return false
		at.y = height
		if not blocked_by(at).is_empty():
			return false
		last = height
	return absf(last - b.y) < STEP


## The shortest road, corners only, both ends included; empty when there is none. The ends may
## touch things: people work close to them.
func road(from: Vector3, to: Vector3) -> PackedVector3Array:
	var start := _cell(from)
	var goal := _cell(to)
	var open: Array = [[0.0, start]]
	var cost: Dictionary[Vector3i, float] = {start: 0.0}
	var back: Dictionary[Vector3i, Vector3i] = {}
	var heights: Dictionary[Vector3i, float] = {start: from.y}
	var done: Dictionary[Vector3i, bool] = {}
	while not open.is_empty() and done.size() < MOST_CELLS:
		var here: Vector3i = _pop(open)[1]
		if done.has(here):
			continue
		done[here] = true
		if Vector2(here.x - goal.x, here.z - goal.z).length() < 1.6 and absi(here.y - goal.y) <= 2:
			return _corners(here, back, heights, from, to)
		for way in AROUND:
			var at := Vector3((here.x + way.x) * CELL, heights[here], (here.z + way.y) * CELL)
			var height := floor_at(at)
			if is_nan(height) or absf(height - at.y) > STEP:
				continue
			at.y = height
			var next := _cell(at)
			if done.has(next) or not _is_free(next, at, from, to):
				continue
			var total: float = cost[here] + Vector2(way).length() * CELL
			if total < cost.get(next, INF):
				cost[next] = total
				back[next] = here
				heights[next] = height
				_push(open, [total + Vector2(at.x - to.x, at.z - to.z).length(), next])
	return PackedVector3Array()


func _cell(at: Vector3) -> Vector3i:
	return Vector3i(roundi(at.x / CELL), roundi(at.y / 0.5), roundi(at.z / CELL))


## Near the ends of the road it is enough to stand a little closer to things.
func _is_free(cell: Vector3i, at: Vector3, from: Vector3, to: Vector3) -> bool:
	if minf(at.distance_to(from), at.distance_to(to)) < 0.8:
		return true
	if not _free.has(cell):
		_free[cell] = blocked_by(at).is_empty()
	return _free[cell]


func _corners(
	last: Vector3i,
	back: Dictionary[Vector3i, Vector3i],
	heights: Dictionary[Vector3i, float],
	from: Vector3,
	to: Vector3
) -> PackedVector3Array:
	var all := PackedVector3Array([to])
	var here := last
	while back.has(here):
		all.append(Vector3(here.x * CELL, heights[here], here.z * CELL))
		here = back[here]
	all.append(from)
	all.reverse()
	var kept := PackedVector3Array([all[0]])
	var at := 0
	while at < all.size() - 1:
		var next := at + 1
		for far in range(mini(all.size() - 1, at + 40), at + 1, -1):
			if is_open(all[at], all[far]):
				next = far
				break
		kept.append(all[next])
		at = next
	return kept


static func _push(heap: Array, entry: Array) -> void:
	heap.append(entry)
	var i := heap.size() - 1
	while i > 0 and heap[(i - 1) / 2][0] > heap[i][0]:
		var up := (i - 1) / 2
		var swap: Array = heap[up]
		heap[up] = heap[i]
		heap[i] = swap
		i = up


static func _pop(heap: Array) -> Array:
	var top: Array = heap[0]
	var last: Array = heap.pop_back()
	if heap.is_empty():
		return top
	heap[0] = last
	var i := 0
	while true:
		var low := i * 2 + 1
		if low >= heap.size():
			break
		if low + 1 < heap.size() and heap[low + 1][0] < heap[low][0]:
			low += 1
		if heap[i][0] <= heap[low][0]:
			break
		var swap: Array = heap[low]
		heap[low] = heap[i]
		heap[i] = swap
		i = low
	return top
