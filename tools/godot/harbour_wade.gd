## Wren's walk through the sea of the new harbour: from the dry sand into the water over her knees,
## along the shore through the breakers and out again. Used by harbour_water_bench.gd to measure and
## film it, and by the tests, that see it still goes through.
extends RefCounted

## Corners of the walk (x, z), from the dry sand and back to it.
const CORNERS: Array[Vector2] = [
	Vector2(-1.0, 9.0),
	Vector2(-14.0, 11.0),
	Vector2(-13.0, 17.0),
	Vector2(-8.0, 21.0),
	Vector2(-2.0, 21.0),
]
## A corner is taken within this distance (m).
const REACHED := 0.5

var wren: Player
var next := 1


func _init(who: Player) -> void:
	wren = who
	wren.read_device_input = false
	wren.global_position = Vector3(CORNERS[0].x, 0.15, CORNERS[0].y)
	wren.velocity = Vector3.ZERO
	wren.reset_physics_interpolation()
	turn()


func is_over() -> bool:
	return next >= CORNERS.size()


## One tick of the walk. The gait is the one she has when the stick is all the way forward.
func step() -> void:
	if is_over():
		wren.input.move = Vector2.ZERO
		return
	if _way().length() < REACHED:
		next += 1
	if not is_over():
		turn()
		wren.input.move = Vector2(0.0, -1.0)


func turn() -> void:
	wren.camera_rig.yaw = MovementMath.yaw_of(_way())


func _way() -> Vector3:
	var to := CORNERS[next] - Vector2(wren.global_position.x, wren.global_position.z)
	return Vector3(to.x, 0.0, to.y)
