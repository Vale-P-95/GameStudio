## Does a thing stand on something? The distance between its lowest drawn point and the nearest
## surface under it: positive it hangs in the air, negative the ground covers all of it.
extends RefCounted

const UseWalk := preload("res://tools/godot/playtester/use_walk.gd")

## More than this is seen as floating (m).
const FLOATS := 0.3
## A surface up to this far over the foot of a thing still holds it: a slope, a table (m).
const SUNK := 1.0
const FAR_DOWN := 30.0
## Where under the box of the thing the surface is asked, as shares of its half sides.
const FEET: Array[Vector2] = [
	Vector2.ZERO, Vector2(0.7, 0.7), Vector2(-0.7, 0.7), Vector2(0.7, -0.7), Vector2(-0.7, -0.7)
]
## Bigger drawn things than this are not furniture that something may lie on (m).
const FURNITURE := 8.0
## Of a thing under the ground at least this much has to stick out (m).
const SHOWS := 0.03

var _world: StillmereWorld
var _drawn: Array[MeshInstance3D] = []


func _init(world: StillmereWorld) -> void:
	_world = world
	for node in world.find_children("*", "MeshInstance3D", true, false):
		_drawn.append(node as MeshInstance3D)


## The distance for a thing made of meshes.
func gap_of(root: Node3D) -> float:
	var box := _box_of(root)
	if box.size == Vector3.ZERO:
		return 0.0
	var middle := box.get_center()
	var ground := UseWalk.ground_at(_world, middle.x, middle.z)
	if not is_nan(ground) and box.end.y < ground + SHOWS and _is_covered(middle, box.end.y):
		return minf(box.end.y - ground, -FLOATS - SHOWS)
	var half := Vector2(box.size.x, box.size.z) * 0.5
	var gap := INF
	for foot in FEET:
		var at := Vector3(middle.x + foot.x * half.x, box.position.y, middle.z + foot.y * half.y)
		gap = minf(gap, at.y - _surface(at, _bodies_of(root)))
	if gap > FLOATS and _lies_on_drawn(box, root):
		return 0.0
	return maxf(gap, 0.0)


## The distance for somebody who stands: the feet are at the origin of the figure.
func gap_of_feet(figure: Node3D) -> float:
	if figure == null or not figure.is_visible_in_tree():
		return 0.0
	var at := figure.global_position
	return at.y - _surface(at, _bodies_of(figure))


## Height of the highest surface from a little over `at` down: ground, water or anything solid.
func _surface(at: Vector3, own: Array[RID]) -> float:
	var best := -INF
	var ground := UseWalk.ground_at(_world, at.x, at.z)
	if not is_nan(ground):
		best = ground
	if _world.layout.has_water():
		best = maxf(best, _world.layout.water_level())
	var ray := PhysicsRayQueryParameters3D.create(
		at + Vector3.UP * SUNK, at + Vector3.DOWN * FAR_DOWN, StillmereWorld.LAYER_WORLD, own
	)
	var hit := _world.get_world_3d().direct_space_state.intersect_ray(ray)
	return best if hit.is_empty() else maxf(best, (hit["position"] as Vector3).y)


## In a cave or a cellar the ground is over everything: covered only if nothing hollows it.
func _is_covered(middle: Vector3, top: float) -> bool:
	var from := Vector3(middle.x, top, middle.z)
	var ray := PhysicsRayQueryParameters3D.create(
		from, from + Vector3.DOWN * SUNK, StillmereWorld.LAYER_WORLD
	)
	return _world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


func _box_of(root: Node3D) -> AABB:
	var out := AABB()
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var piece := node as MeshInstance3D
		# The ink outline is a second mesh hung to the first.
		if piece.mesh == null or piece.get_parent() is MeshInstance3D:
			continue
		if not piece.is_visible_in_tree():
			continue
		var box := piece.global_transform * piece.mesh.get_aabb()
		out = box if out.size == Vector3.ZERO else out.merge(box)
	return out


static func _bodies_of(root: Node) -> Array[RID]:
	var out: Array[RID] = []
	for node in root.find_children("*", "CollisionObject3D", true, false):
		out.append((node as CollisionObject3D).get_rid())
	return out


## Something drawn without a collider may hold it: a table, a shelf, a log.
func _lies_on_drawn(box: AABB, root: Node) -> bool:
	var under := AABB(box.position + Vector3.DOWN * FLOATS, Vector3(box.size.x, FLOATS, box.size.z))
	for piece in _drawn:
		if not is_instance_valid(piece) or root.is_ancestor_of(piece) or piece.mesh == null:
			continue
		var other := piece.global_transform * piece.mesh.get_aabb()
		if other.get_longest_axis_size() < FURNITURE and other.intersects(under):
			return true
	return false
