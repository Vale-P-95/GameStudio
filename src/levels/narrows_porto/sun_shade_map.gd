## Where the low sun does not reach, worked out beforehand: for each square of the ground and each
## stretch of the day, at which heights everything stands in the shade of the walls and of the
## cliff. Written by tools/pipelines/sun_shade/bake.py; read by SunShade.
class_name SunShadeMap
extends Resource

## How far from its path (radians) the sun may stand: it follows the grid of its shadows
## (SteadySun).
const SLACK := 0.002

## The corner of the first square (x, z) and the side of a square (m).
@export var corner := Vector2.ZERO
@export var side := 2.0
@export var columns := 0
@export var rows := 0
## The height of step 0 and the height of a step (m).
@export var ground := 0.0
@export var step := 0.5
@export var steps := 96
## Way to the sun at the start of each stretch, then at its end: two for each stretch.
@export var ways: PackedVector3Array = []
## What throws the shade, as seen from the land: it must always be there, and throw its shadow.
@export var walls: PackedStringArray = []
## The triangles of all the walls together: if they change, the map is to be made again.
@export var wall_triangles := 0
## A bit for each step, lit if all of it is in the shade: square by square, row by row, stretch by
## stretch. Packed with deflate.
@export var packed: PackedByteArray = []
## The things of the harbour known one by one, by thing_key(). The squares are wide, and a front
## just behind a wall never has its whole box in the shade: here its own triangles were looked at.
@export var things: PackedInt64Array = []
## A bit for each thing, lit if all of it is in the shade of the walls: stretch by stretch, in the
## order of `things`. Packed with deflate.
@export var packed_things: PackedByteArray = []

var _bits: PackedByteArray = []
var _thing_bits: PackedByteArray = []
var _places: Dictionary[int, int] = {}


func stretches() -> int:
	return ways.size() / 2


## The stretch in which the sun stands at `way`, or -1: with a light the map does not know, nothing
## is in the shade. It looks at the stretch `guess` first.
func stretch_at(way: Vector3, guess := -1) -> int:
	if guess >= 0 and _spans(guess, way):
		return guess
	for i in stretches():
		if _spans(i, way):
			return i
	return -1


func is_past_middle(way: Vector3, stretch: int) -> bool:
	return way.angle_to(ways[stretch * 2 + 1]) < way.angle_to(ways[stretch * 2])


func _spans(stretch: int, way: Vector3) -> bool:
	var start := ways[stretch * 2]
	var end := ways[stretch * 2 + 1]
	return way.angle_to(start) + way.angle_to(end) <= start.angle_to(end) + SLACK


## Whether all of `box` (in the space of the land) stays in the shade during `stretch`.
func covers(box: AABB, stretch: int) -> bool:
	if stretch < 0 or stretch >= stretches():
		return false
	if _bits.is_empty():
		_bits = packed.decompress(
			stretches() * rows * columns * steps / 8, FileAccess.COMPRESSION_DEFLATE
		)
	var low := (Vector2(box.position.x, box.position.z) - corner) / side
	var high := (Vector2(box.end.x, box.end.z) - corner) / side
	var bottom := (box.position.y - ground) / step
	var top := (box.end.y - ground) / step
	if low.x < 0.0 or low.y < 0.0 or high.x >= columns or high.y >= rows:
		return false
	if bottom < 0.0 or top >= steps:
		return false
	# The steps of the box, in the whole numbers of 8 bits they fall in.
	var wanted: PackedByteArray = []
	for i in range(int(bottom) / 8, int(top) / 8 + 1):
		var from := maxi(int(bottom) - i * 8, 0)
		var to := mini(int(top) - i * 8, 7)
		wanted.append((1 << (to + 1)) - (1 << from))
	var deep := steps / 8
	for row in range(int(low.y), int(high.y) + 1):
		for column in range(int(low.x), int(high.x) + 1):
			var at := ((stretch * rows + row) * columns + column) * deep + int(bottom) / 8
			for i in wanted.size():
				if _bits[at + i] & wanted[i] != wanted[i]:
					return false
	return true


## What a thing is known by: where it stands (`box`, in the space of the land) and how many
## triangles it has. Moved or changed it is another one, which the map does not know.
static func thing_key(box: AABB, triangles: int) -> int:
	var low := Vector3i((box.position * 100.0).round())
	var high := Vector3i((box.end * 100.0).round())
	return hash([low, high, triangles])


static func triangles_of(drawn: GeometryInstance3D) -> int:
	var many := drawn as MultiMeshInstance3D
	var mesh: Mesh = null
	if many != null and many.multimesh != null:
		mesh = many.multimesh.mesh
	elif drawn is MeshInstance3D:
		mesh = (drawn as MeshInstance3D).mesh
	if not mesh is ArrayMesh:
		return 0
	var shape := mesh as ArrayMesh
	var points := 0
	for i in shape.get_surface_count():
		var indexed := shape.surface_get_array_index_len(i)
		points += indexed if indexed > 0 else shape.surface_get_array_len(i)
	@warning_ignore("integer_division")
	return points / 3 * (many.multimesh.instance_count if many != null else 1)


## The place of a thing in `things`, or -1.
func place_of(key: int) -> int:
	if _places.is_empty():
		for i in things.size():
			_places[things[i]] = i
	return _places.get(key, -1)


## Whether the thing at `place` stays all in the shade during `stretch`.
func hides(place: int, stretch: int) -> bool:
	if place < 0 or stretch < 0 or stretch >= stretches():
		return false
	@warning_ignore("integer_division")
	var wide := (things.size() + 7) / 8
	if _thing_bits.is_empty():
		_thing_bits = packed_things.decompress(stretches() * wide, FileAccess.COMPRESSION_DEFLATE)
	return _thing_bits[stretch * wide + (place >> 3)] >> (place & 7) & 1 == 1
