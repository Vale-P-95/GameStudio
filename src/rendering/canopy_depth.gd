## How much of its own crown every leaf has around it, worked out once from the model of a tree.
## The leaf area goes into a grid of small cells; running sums along the three axes then say how
## many leaves stand between a cell and the open air on each of its six sides. Any direction of
## the sun is read from those six numbers (see the cube in CanopyVolumeCode), so the shade inside
## a crown needs no map and no march, and is the same at every distance and level of detail.
class_name CanopyDepth
extends RefCounted

## Cells along the longest side of a crown: enough to tell one clump of leaves from the next.
const CELLS := 26
## Share of a leaf card that is leaf, and of the leaf area that stops a ray (random angles).
const LEAF_ON_CARD := 0.5
const STOPS := 0.5
## The deepest crown that fits the 8 bits of a vertex; the root keeps the outer leaves precise.
const DEEPEST := 12.0
## Cells looked at on each side to tell a clump from the groove beside it.
const NEAR_CELLS := 3

var _side := 1.0
var _from := Vector3.ZERO
var _size := Vector3i.ONE
var _leaves := PackedFloat32Array()
## Optical depth to the air on the three positive and the three negative sides of each cell.
var _ahead := PackedVector3Array()
var _behind := PackedVector3Array()
var _open := PackedFloat32Array()


## The grid of a crown made of these triangles.
static func of(points: PackedVector3Array, index: PackedInt32Array) -> CanopyDepth:
	var crown := CanopyDepth.new()
	if index.size() >= 3:
		crown._gather(points, index)
		crown._sum()
	return crown


## Two packed bytes-of-four per vertex: depth toward +x +y +z and how open the place is (0 in a
## groove, 1 on a clump), then depth toward -x -y -z and 1 (0 = a mesh without these numbers).
func pack(points: PackedVector3Array) -> Array[PackedByteArray]:
	var first := PackedByteArray()
	var second := PackedByteArray()
	first.resize(points.size() * 4)
	second.resize(points.size() * 4)
	for i in points.size():
		var seen := at(points[i])
		var ahead: Vector3 = seen[0]
		var behind: Vector3 = seen[1]
		for axis in 3:
			first[i * 4 + axis] = roundi(encoded(ahead[axis]) * 255.0)
			second[i * 4 + axis] = roundi(encoded(behind[axis]) * 255.0)
		first[i * 4 + 3] = roundi(clampf(seen[2], 0.0, 1.0) * 255.0)
		second[i * 4 + 3] = 255
	return [first, second]


static func encoded(depth: float) -> float:
	return sqrt(clampf(depth / DEEPEST, 0.0, 1.0))


## Depth toward a direction: the cube of six numbers weighed by the squares of its parts, which
## add up to 1. The shader does the same.
static func toward(ahead: Vector3, behind: Vector3, way: Vector3) -> float:
	var sum := 0.0
	for axis in 3:
		sum += way[axis] * way[axis] * (ahead[axis] if way[axis] >= 0.0 else behind[axis])
	return sum


## [depth ahead, depth behind, openness] at a place of the model, blended between cells.
func at(point: Vector3) -> Array:
	if _ahead.is_empty():
		return [Vector3.ZERO, Vector3.ZERO, 1.0]
	var place := ((point - _from) / _side - Vector3.ONE * 0.5).clamp(
		Vector3.ZERO, Vector3(_size) - Vector3.ONE * 1.001
	)
	var base := Vector3i(place)
	var part := place - Vector3(base)
	var ahead := Vector3.ZERO
	var behind := Vector3.ZERO
	var open := 0.0
	for corner in 8:
		var step := Vector3i(corner & 1, (corner >> 1) & 1, corner >> 2)
		var share := (
			(part.x if step.x == 1 else 1.0 - part.x)
			* (part.y if step.y == 1 else 1.0 - part.y)
			* (part.z if step.z == 1 else 1.0 - part.z)
		)
		if share <= 0.0:
			continue
		var cell := _cell(base + step)
		ahead += _ahead[cell] * share
		behind += _behind[cell] * share
		open += _open[cell] * share
	return [ahead, behind, open]


func _cell(at_cell: Vector3i) -> int:
	return at_cell.x + _size.x * (at_cell.y + _size.y * at_cell.z)


func _gather(points: PackedVector3Array, index: PackedInt32Array) -> void:
	var box := AABB(points[index[0]], Vector3.ZERO)
	for i in index:
		box = box.expand(points[i])
	_side = maxf(box.get_longest_axis_size() / CELLS, 0.01)
	# One empty cell all around: the air.
	_from = box.position - Vector3.ONE * _side * 1.5
	_size = Vector3i((box.size / _side).ceil()) + Vector3i.ONE * 3
	_leaves.resize(_size.x * _size.y * _size.z)
	for t in range(0, index.size() - 2, 3):
		var a := points[index[t]]
		var b := points[index[t + 1]]
		var c := points[index[t + 2]]
		var area := (b - a).cross(c - a).length() * 0.5
		var place := ((a + b + c) / 3.0 - _from) / _side - Vector3.ONE * 0.5
		var base := Vector3i(place)
		var part := place - Vector3(base)
		var depth := area * LEAF_ON_CARD * STOPS / (_side * _side)
		for corner in 8:
			var step := Vector3i(corner & 1, (corner >> 1) & 1, corner >> 2)
			_leaves[_cell(base + step)] += (
				depth
				* (part.x if step.x == 1 else 1.0 - part.x)
				* (part.y if step.y == 1 else 1.0 - part.y)
				* (part.z if step.z == 1 else 1.0 - part.z)
			)


func _sum() -> void:
	_ahead.resize(_leaves.size())
	_behind.resize(_leaves.size())
	_open.resize(_leaves.size())
	var strides := [1, _size.x, _size.x * _size.y]
	for axis in 3:
		var stride: int = strides[axis]
		var length := _size[axis]
		for first in _leaves.size():
			if (first / stride) % length != 0:
				continue
			var whole := PackedFloat32Array([0.0])
			for i in length:
				whole.append(whole[i] + _leaves[first + i * stride])
			for i in length:
				var cell := first + i * stride
				# Half of its own cell stands on each side of a leaf.
				var here := whole[i] + _leaves[cell] * 0.5
				_ahead[cell][axis] = whole[length] - here
				_behind[cell][axis] = here
				var near_ahead := whole[mini(i + 1 + NEAR_CELLS, length)] - here
				var near_behind := here - whole[maxi(i - NEAR_CELLS, 0)]
				_open[cell] += (exp(-near_ahead) + exp(-near_behind)) / 6.0
