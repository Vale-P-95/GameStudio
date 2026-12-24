## The floor a body can walk from a spot: fills it step by step on a fine grid, with the capsule
## of Wren standing up. Needs no graphics card and no player: only the physics of the world.
extends RefCounted

## Heights tried for the body over the floor of a spot (m): it rides over a low step before its
## middle is on it. The last one is a little more than the highest step.
const LIFTS: Array[float] = [0.03, 0.15, 0.26, 0.37]
const SIDES: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.DOWN, Vector2i.UP]
## Two floors of the same place closer than this are the same one (m).
const SAME_FLOOR := 0.3
## A body is a little slimmer than its shape: touching a wall is not being in it (m).
const SLACK := 0.03
## Steeper floors are walls: the default of the engine, which Wren keeps (rad).
const STEEPEST := deg_to_rad(45.5)
## Up to here a slope looks like a way up; steeper it is a wall (rad).
const STAIRS := deg_to_rad(60.0)

## Every spot reached, the nearest first (world position of the feet).
var spots := PackedVector3Array()
## For each spot the number of the one it was reached from, -1 for the first.
var came := PackedInt32Array()
## The first slope refused because it is a little too steep: foot, and angle (0: none).
var slope_at := Vector3.ZERO
var slope_angle := 0.0

var _space: PhysicsDirectSpaceState3D
var _cell: float
var _ray := PhysicsRayQueryParameters3D.new()
var _body := PhysicsShapeQueryParameters3D.new()
var _tall: float
## Column of the grid -> heights already seen there.
var _seen: Dictionary[Vector2i, PackedFloat32Array] = {}


## `mask` is what stops the body, `skip` the bodies that do not count (the player).
func _init(
	space: PhysicsDirectSpaceState3D, mask: int, skip: Array[RID], radius: float, tall: float
) -> void:
	_space = space
	_tall = tall
	var capsule := CapsuleShape3D.new()
	capsule.radius = radius - SLACK
	capsule.height = tall - SLACK
	_body.shape = capsule
	_body.collision_mask = mask
	_body.exclude = skip
	_ray.collision_mask = mask
	_ray.exclude = skip


## Fills from `start` inside `area` (x and z). `step` is the highest step up, `drop` the deepest
## step down. Stops early at `enough` metres from the start (0: never). True if it got there.
func fill(
	start: Vector3, area: Rect2, cell: float, step: float, drop: float, enough := 0.0
) -> bool:
	_cell = cell
	var first := floor_under(start, step, drop)
	if is_nan(first):
		return false
	_take(Vector3(start.x, first, start.z), Vector2i.ZERO, -1)
	var columns: Array[Vector2i] = [Vector2i.ZERO]
	var next := 0
	while next < spots.size():
		var from := spots[next]
		for side in SIDES:
			var column := columns[next] + side
			var at := Vector3(start.x + column.x * cell, from.y, start.z + column.y * cell)
			if not area.has_point(Vector2(at.x, at.z)):
				continue
			at.y = floor_under(at, step, drop)
			if is_nan(at.y) or _known(column, at.y) or not fits(at):
				continue
			_take(at, column, next)
			columns.append(column)
			if enough > 0.0 and Vector2(at.x - start.x, at.z - start.z).length() > enough:
				return true
		next += 1
	return enough <= 0.0


## Height of the floor to stand on at `at`, NAN when there is none within `step` and `drop`.
func floor_under(at: Vector3, step: float, drop: float) -> float:
	_ray.from = at + Vector3.UP * (step + 0.02)
	_ray.to = at + Vector3.DOWN * drop
	var hit := _space.intersect_ray(_ray)
	if hit.is_empty():
		return NAN
	var angle := (hit["normal"] as Vector3).angle_to(Vector3.UP)
	if angle > STEEPEST:
		if slope_angle == 0.0 and angle < STAIRS:
			slope_at = hit["position"]
			slope_angle = angle
		return NAN
	return (hit["position"] as Vector3).y


## True when the body has room with its feet at `at`.
func fits(at: Vector3) -> bool:
	for lift in LIFTS:
		_body.transform.origin = at + Vector3.UP * (lift + _tall * 0.5)
		if _space.intersect_shape(_body, 1).is_empty():
			return true
	return false


## The thing `at` is inside of, or null. The colliders of the kits are shells of triangles that
## stop nobody who is already in them: only a look from above tells.
func around(at: Vector3) -> Node:
	_ray.from = at + Vector3.UP * (_tall - SLACK)
	_ray.to = at + Vector3.UP * LIFTS[-1]
	var hit := _space.intersect_ray(_ray)
	return hit["collider"] as Node if not hit.is_empty() else null


## What the body touches with its feet at `at`, lifted by the lowest of LIFTS.
func touched(at: Vector3) -> Node:
	_body.transform.origin = at + Vector3.UP * (LIFTS[1] + _tall * 0.5)
	var hits := _space.intersect_shape(_body, 1)
	return hits[0]["collider"] as Node if not hits.is_empty() else null


## The way from the first spot to the spot number `index`.
func way_to(index: int) -> PackedVector3Array:
	var way := PackedVector3Array()
	while index >= 0:
		way.append(spots[index])
		index = came[index]
	way.reverse()
	return way


## Largest stretch in one piece of the floor reached where a body as wide as `other` has room (m²).
func widest(other: RefCounted) -> float:
	var free: Dictionary[Vector2i, bool] = {}
	for spot in spots:
		if other.fits(spot):
			free[_column(spot)] = true
	var best := 0
	while not free.is_empty():
		var piece: Array[Vector2i] = [free.keys()[0]]
		free.erase(piece[0])
		var next := 0
		while next < piece.size():
			for side in SIDES:
				if free.erase(piece[next] + side):
					piece.append(piece[next] + side)
			next += 1
		best = maxi(best, piece.size())
	return best * _cell * _cell


func _column(spot: Vector3) -> Vector2i:
	return Vector2i(roundi((spot.x - spots[0].x) / _cell), roundi((spot.z - spots[0].z) / _cell))


func _known(column: Vector2i, height: float) -> bool:
	for other: float in _seen.get(column, PackedFloat32Array()):
		if absf(other - height) < SAME_FLOOR:
			return true
	return false


func _take(at: Vector3, column: Vector2i, from: int) -> void:
	var heights: PackedFloat32Array = _seen.get(column, PackedFloat32Array())
	heights.append(at.y)
	_seen[column] = heights
	spots.append(at)
	came.append(from)
