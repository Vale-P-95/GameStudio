## Terrain sensors for Wren's traversal moves (piano del moveset, mosse 6, 7, 10).
##
## Pure queries on the physics space: no state, no nodes. Given where Wren stands
## and where she faces, it reports the obstacle ahead: how high its top is, how
## deep it is, and whether it carries a climbing mark (group "climbable").
class_name TraversalProbe
extends RefCounted

## Group of bodies marked for climbing (a golden thread in the art).
const CLIMBABLE_GROUP := &"climbable"
## Heights above the feet of the forward rays, low to high.
const RAY_HEIGHTS: Array[float] = [0.4, 1.0, 1.6]
## How far above the feet the top search starts.
const TOP_SEARCH_HEIGHT := 2.6
## How far past the wall face the top is sampled.
const TOP_INSET := 0.2
## Height above a top at which the way past it must be free.
const OVER_CLEARANCE := 0.3
## Gap under the body in [method fits], so ground that slopes does not count.
const FIT_LIFT := 0.2


## Result of [method scan]. [member found] is false when nothing is ahead.
class Obstacle:
	extends RefCounted
	var found := false
	## Point where the forward ray hit the wall face.
	var face_point := Vector3.ZERO
	## Wall normal, flattened, pointing back at Wren.
	var normal := Vector3.ZERO
	## Top surface point just past the face; valid when [member has_top].
	var top_point := Vector3.ZERO
	## False when the wall is taller than the search (a cliff or climb wall).
	var has_top := false
	## Height of the top above Wren's feet; INF when [member has_top] is false.
	var height := INF
	## True when the obstacle ends within the depth asked for (it can be vaulted).
	var thin := false
	var climbable := false
	var collider: Object


## Looks for an obstacle within [param reach] metres ahead of [param feet].
## [param max_depth] is the deepest top that still counts as thin.
static func scan(
	space: PhysicsDirectSpaceState3D,
	feet: Vector3,
	forward: Vector3,
	reach: float,
	max_depth: float,
	mask: int,
	exclude: Array[RID] = []
) -> Obstacle:
	var result := Obstacle.new()
	var dir := Vector3(forward.x, 0.0, forward.z).normalized()
	if dir.length_squared() < 0.5:
		return result
	var hit := {}
	for h in RAY_HEIGHTS:
		var from := feet + Vector3.UP * h
		hit = _ray(space, from, from + dir * reach, mask, exclude)
		if not hit.is_empty():
			break
	if hit.is_empty():
		return result
	result.found = true
	result.face_point = hit.position
	result.collider = hit.collider
	var normal: Vector3 = hit.normal
	result.normal = Vector3(normal.x, 0.0, normal.z).normalized()
	var node := hit.collider as Node
	result.climbable = node != null and node.is_in_group(CLIMBABLE_GROUP)

	var into := -result.normal if result.normal.length_squared() > 0.5 else dir
	var sample := Vector3(result.face_point.x, feet.y, result.face_point.z) + into * TOP_INSET
	var top := _ray(
		space, sample + Vector3.UP * TOP_SEARCH_HEIGHT, sample + Vector3.UP * 0.05, mask, exclude
	)
	# A ray starting inside the wall reports nothing useful: no top in reach.
	if top.is_empty() or top.position.y >= feet.y + TOP_SEARCH_HEIGHT - 0.01:
		return result
	result.has_top = true
	result.top_point = top.position
	result.height = top.position.y - feet.y

	var beyond := sample + into * max_depth
	beyond.y = result.top_point.y + OVER_CLEARANCE
	# Ground rising past the top would swallow the start of the ray down.
	if not is_clear_over(space, result.top_point, beyond, mask, exclude):
		return result
	var far := _ray(space, beyond, Vector3(beyond.x, feet.y - 0.5, beyond.z), mask, exclude)
	result.thin = far.is_empty() or far.position.y < result.top_point.y - 0.3
	return result


## True when nothing stands between just above [param top] and the point above
## [param to], at the height of [param to]. A ray down from [param to] then
## starts in the open, not under the ground or inside a solid.
static func is_clear_over(
	space: PhysicsDirectSpaceState3D, top: Vector3, to: Vector3, mask: int, exclude: Array[RID] = []
) -> bool:
	return _ray(space, Vector3(top.x, to.y, top.z), to, mask, exclude).is_empty()


## True when a capsule of [param radius] and [param height] standing at
## [param feet] does not overlap anything solid.
static func fits(
	space: PhysicsDirectSpaceState3D,
	feet: Vector3,
	radius: float,
	height: float,
	mask: int,
	exclude: Array[RID] = []
) -> bool:
	var capsule := CapsuleShape3D.new()
	capsule.radius = radius * 0.9
	capsule.height = height - FIT_LIFT
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = capsule
	query.transform = Transform3D(
		Basis.IDENTITY, feet + Vector3.UP * (FIT_LIFT + capsule.height * 0.5)
	)
	query.collision_mask = mask
	query.exclude = exclude
	return space.intersect_shape(query, 1).is_empty()


## True when a body of [param height] fits standing at [param feet]
## (nothing solid overhead), e.g. to stand up at the end of a slide.
static func has_headroom(
	space: PhysicsDirectSpaceState3D,
	feet: Vector3,
	height: float,
	mask: int,
	exclude: Array[RID] = []
) -> bool:
	var from := feet + Vector3.UP * 0.3
	return _ray(space, from, feet + Vector3.UP * height, mask, exclude).is_empty()


static func _ray(
	space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, mask: int, exclude: Array[RID]
) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from, to, mask, exclude)
	return space.intersect_ray(query)
