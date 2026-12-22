## The planked walk of the marsh (concept 03-stillmere-ontani): worn boards of a few kinds laid
## across a winding line, each a little askew, on stakes that stand out of the water. The deck
## follows the ground and never sinks under the lake. Boards and stakes are batched in stretches
## so that far ones take the coarse models.
class_name Boardwalk
extends RefCounted

const BOARDS: PackedStringArray = [
	"tree_boards_a", "tree_boards_b", "tree_boards_c", "tree_boards_d"
]
const POST := "tree_alder_post_a"
const BOARD_LODS: Array[float] = [12.0, 34.0]
const POST_LODS: Array[float] = [16.0, 45.0]
## Distance between two boards, between two samples of the line and between two pairs of stakes (m).
const BOARD_STEP := 0.285
const LINE_STEP := 1.5
const POST_STEP := 2.6
## Length of a stretch (m), and how far it shows.
const STRETCH := 24.0
const BOARDS_TO := 260.0
const POSTS_TO := 140.0
## The deck: its thickness as collider and the height of the board tops over it (m).
const DECK := 0.25
## Stakes at the border of a board of the model (m from the middle).
const POST_AWAY := 0.98
## Samples on each side that smooth the height of the deck.
const EASE := 2


## Points of the winding line through `corners` (x, z), one every LINE_STEP metres.
static func line(corners: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	var last := corners.size() - 1
	for i in last:
		var a := corners[i]
		var b := corners[i + 1]
		var before := corners[maxi(i - 1, 0)]
		var after := corners[mini(i + 2, last)]
		var count := maxi(1, roundi(a.distance_to(b) / LINE_STEP))
		for k in count:
			out.append(a.cubic_interpolate(b, before, after, float(k) / count))
	out.append(corners[last])
	return out


## Heights of the deck along `points`: `lift` metres over the ground or the water, smoothed.
static func deck(
	points: PackedVector2Array, height_at: Callable, water: float, lift: float
) -> PackedVector3Array:
	var raw := PackedFloat32Array()
	for point in points:
		raw.append(maxf(float(height_at.call(point.x, point.y)), water) + lift)
	var out := PackedVector3Array()
	for i in points.size():
		var sum := 0.0
		var count := 0
		var peak := -INF
		for k in range(maxi(i - EASE, 0), mini(i + EASE, points.size() - 1) + 1):
			sum += raw[k]
			peak = maxf(peak, raw[k])
			count += 1
		# Smooth, but never so low that the ground comes through.
		out.append(Vector3(points[i].x, maxf(sum / count, peak - lift * 0.6), points[i].y))
	return out


## Adds to `parent` the boards, the stakes and one collider for each step of the deck.
static func build(parent: Node3D, points: PackedVector3Array, width: float) -> void:
	_add_colliders(parent, points, width)
	var curve := Curve3D.new()
	for point in points:
		curve.add_point(point)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(parent.name)
	var long := curve.get_baked_length()
	var grow := width / 1.8
	for part in ceili(long / STRETCH):
		var from := part * STRETCH
		var to := minf(from + STRETCH, long)
		var middle := curve.sample_baked((from + to) * 0.5)
		var boards := {}
		var at := from
		while at < to:
			var frame := _across(curve, at, long)
			var askew := Basis(Vector3.UP, rng.randfn(0.0, 0.035))
			askew *= Basis(Vector3.RIGHT, rng.randfn(0.0, 0.02))
			var slide := (
				frame.basis.x * rng.randfn(0.0, 0.035) + Vector3.UP * rng.randfn(0.0, 0.007)
			)
			var size := Vector3(grow, 1.0, 1.0)
			var kind := BOARDS[rng.randi() % BOARDS.size()]
			if rng.randf() < 0.5:
				askew *= Basis(Vector3.UP, PI)
			var spot := Transform3D(
				(frame.basis * askew).scaled_local(size), frame.origin + slide - middle
			)
			if not boards.has(kind):
				boards[kind] = []
			boards[kind].append(spot)
			at += BOARD_STEP
		for kind: String in boards:
			_batch(parent, kind, "boards", BOARD_LODS, boards[kind], middle, BOARDS_TO)
		var stakes := []
		var post := ceilf(from / POST_STEP) * POST_STEP
		while post < to:
			var frame := _across(curve, post, long)
			for side: float in [-1.0, 1.0]:
				var lean := Basis(Vector3.UP, rng.randf() * TAU)
				lean = Basis(Vector3.BACK, rng.randfn(0.0, 0.05)) * lean
				var tall := (
					Vector3(1.0, rng.randf_range(0.8, 1.3), 1.0) * rng.randf_range(0.9, 1.25)
				)
				var foot := frame.origin + frame.basis.x * side * POST_AWAY * grow
				stakes.append(Transform3D(lean.scaled_local(tall), foot - middle))
			post += POST_STEP
		if not stakes.is_empty():
			_batch(parent, POST, "alder", POST_LODS, stakes, middle, POSTS_TO)


## Frame at `at` metres: X across the walk, Z along it.
static func _across(curve: Curve3D, at: float, long: float) -> Transform3D:
	var here := curve.sample_baked(at)
	var ahead := curve.sample_baked(minf(at + 0.4, long)) - curve.sample_baked(maxf(at - 0.4, 0.0))
	var along := ahead.normalized()
	var across := Vector3.UP.cross(along).normalized()
	return Transform3D(Basis(across, along.cross(across), along), here)


static func _batch(
	parent: Node3D,
	model: String,
	atlas: String,
	ends: Array,
	spots: Array,
	middle: Vector3,
	reach: float
) -> void:
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.mesh = TreeLibrary.mesh(model, atlas, ends)
	many.instance_count = spots.size()
	for i in spots.size():
		many.set_instance_transform(i, spots[i])
	var node := MultiMeshInstance3D.new()
	node.name = "Look_%s" % model
	node.multimesh = many
	node.position = middle
	node.visibility_range_end = reach
	parent.add_child(node, true)


static func _add_colliders(parent: Node3D, points: PackedVector3Array, width: float) -> void:
	for i in points.size() - 1:
		var a := points[i]
		var b := points[i + 1]
		var body := StaticBody3D.new()
		# The footsteps read the name.
		body.name = "Plank%d" % i
		body.collision_layer = StillmereWorld.LAYER_WORLD
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		# A little longer than the step: no gap opens on the outside of a bend.
		box.size = Vector3(width, DECK, a.distance_to(b) + 0.12)
		shape.shape = box
		body.add_child(shape)
		body.transform = Transform3D(Basis.looking_at(b - a), (a + b) * 0.5)
		body.translate_object_local(Vector3.DOWN * DECK * 0.5)
		parent.add_child(body)
