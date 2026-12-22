## Tells whether Wren stands in a closed place (a house, a hall), so the camera can come
## close and stay under the ceiling instead of cutting through roof and walls.
class_name CameraShelter
extends RefCounted

## Height over the feet the upward ray starts and ends at (m).
const ROOF_FROM := 1.0
const ROOF_TO := 4.6
## Height and length of the four rays that look for walls (m).
const WALL_HEIGHT := 1.4
const WALL_REACH := 4.5
## Walls needed around a roof: one side of a room may be open onto a door.
const WALLS_NEEDED := 3


## World height of the ceiling over [param feet], INF when Wren is out of doors: there must
## be something overhead and walls on at least three sides.
static func ceiling_over(
	space: PhysicsDirectSpaceState3D, feet: Vector3, mask: int, exclude: Array[RID] = []
) -> float:
	var roof := _ray(
		space, feet + Vector3.UP * ROOF_FROM, feet + Vector3.UP * ROOF_TO, mask, exclude
	)
	if roof.is_empty():
		return INF
	var walls := 0
	var from := feet + Vector3.UP * WALL_HEIGHT
	for way: Vector3 in [Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		if not _ray(space, from, from + way * WALL_REACH, mask, exclude).is_empty():
			walls += 1
	return (roof["position"] as Vector3).y if walls >= WALLS_NEEDED else INF


static func _ray(
	space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, mask: int, exclude: Array[RID]
) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from, to, mask, exclude)
	return space.intersect_ray(query)
