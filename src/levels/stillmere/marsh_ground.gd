## The ground of the marsh with a rule of its own: the big mossy boulders stand in a ring of dark
## mud, because the rain that runs off them keeps the foot wet and nothing grows in their shade.
class_name MarshGround
extends LandGround

## Rules of the dressing whose stones are ringed, and the smallest scale that is.
const RINGED := "mossy_rocks"
const RINGED_FROM := 1.5
## Half width of a boulder at scale 1, and how far the mud fades out beyond it (m).
const HALF_BOULDER := 0.78
const RING_SOFT := 1.1
const LAYER_MUD := 2


func build(host: Node3D) -> LandDressing:
	var dressing := super.build(host)
	if is_painted():
		for boulder in boulders_of(dressing):
			_ring(boulder)
		finish_paint()
	return dressing


## The big boulders as (x, z, scale), read from their colliders.
static func boulders_of(dressing: LandDressing) -> PackedVector3Array:
	var found := PackedVector3Array()
	for body in dressing.get_children():
		if not (body is StaticBody3D and String(body.name).begins_with(RINGED)):
			continue
		for shape: Node3D in body.get_children():
			var scale := shape.transform.basis.y.length()
			if scale >= RINGED_FROM:
				var at: Vector3 = body.position + shape.position
				found.append(Vector3(at.x, at.z, scale))
	return found


## Mud on the turf around a boulder; paths, stones and cracked mud keep their paint.
func _ring(boulder: Vector3) -> void:
	var middle := Vector2(boulder.x, boulder.y)
	var core := boulder.z * HALF_BOULDER
	var reach := core + RING_SOFT
	for x in range(ceili(middle.x - reach), floori(middle.x + reach) + 1):
		for z in range(ceili(middle.y - reach), floori(middle.y + reach) + 1):
			var at := Vector2(x, z)
			var spot := Vector3(x, 0.0, z)
			if not _terrain.data.has_regionp(spot) or not _terrain.data.get_control_auto(spot):
				continue
			var away := at.distance_to(middle) + wear.get_noise_2d(x, z) * 0.9
			var paint := 1.0 - smoothstep(core, reach, away)
			if paint > 0.05:
				paint_point(at, LAYER_MUD, paint)
