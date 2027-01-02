## The two wheels the rope of the raft runs over when the tide moves it, and the stone that hangs
## from each end: the raft goes up and down, the stones give and take, and the rope is always tight.
class_name TideWheels
extends RefCounted

## Radius of a wheel where the rope lies, and pieces of rope drawn around it.
const GROOVE := 0.235
const TURNS := 7

## Middle of each wheel, near and far stop of the raft.
var near: Vector3
var far: Vector3
## Where the two stones hang now: the eye each is tied by.
var stone_near: Vector3
var stone_far: Vector3

## The whole rope, stone to stone without the wheels (m).
var _length := 0.0


func _init(near_wheel: Vector3, far_wheel: Vector3) -> void:
	near = near_wheel
	far = far_wheel


## Cuts the rope so that with the raft on this `line` the stones hang `drop` (m) under the wheels.
func cut(line: PackedVector3Array, drop: float) -> void:
	_length = _span(line) + drop * 2.0


## How far under its wheel each stone hangs with the rope on `line` (m).
func drop_on(line: PackedVector3Array) -> float:
	return (_length - _span(line)) * 0.5


## The line of the rope from stone to stone: `line` is the part from the one post to the other.
func over(line: PackedVector3Array) -> PackedVector3Array:
	var drop := drop_on(line)
	var outward := signf(near.x - far.x)
	stone_near = near + Vector3(outward * GROOVE, -drop, 0.0)
	stone_far = far + Vector3(-outward * GROOVE, -drop, 0.0)
	var whole := PackedVector3Array([stone_near])
	whole.append_array(_around(near, line[1], outward))
	whole.append_array(line.slice(1, line.size() - 1))
	var end := _around(far, line[line.size() - 2], -outward)
	end.reverse()
	whole.append_array(end)
	whole.append(stone_far)
	return whole


## On the wheel, from the side of the stone up and over to where the rope leaves it for `to`.
func _around(wheel: Vector3, to: Vector3, outward: float) -> PackedVector3Array:
	var way := Vector2((to.x - wheel.x) * -outward, to.y - wheel.y)
	var leaves := way.angle() + acos(clampf(GROOVE / way.length(), 0.0, 1.0))
	var arc := PackedVector3Array()
	for i in TURNS + 1:
		var turn := lerpf(PI, leaves, float(i) / TURNS)
		arc.append(wheel + Vector3(cos(turn) * -outward, sin(turn), 0.0) * GROOVE)
	return arc


func _span(line: PackedVector3Array) -> float:
	var length := 0.0
	for i in range(1, line.size()):
		length += line[i].distance_to(line[i - 1])
	return length
