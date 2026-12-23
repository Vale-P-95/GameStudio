## What the collision meshes of the building kit leave out (kit_extras.json): the ladders, and
## the posts, barrels and rails Wren would otherwise walk through, and the ceilings of the
## houses she walks into, which the camera would otherwise pass.
class_name KitExtras
extends RefCounted

const PATH := "res://src/levels/kit/kit_extras.json"
## Section of the solid the rungs of a ladder make (m).
const RUNG_SIZE := Vector2(0.55, 0.08)

static var _data: Dictionary = {}


## Adds the missing shapes of `piece` to `body` and its ladders next to them; `size` is the
## scale the piece is placed at.
static func add(body: CollisionObject3D, piece: String, size := Vector3.ONE) -> void:
	var entry: Dictionary = data().get(piece, {})
	for pair: Array in entry.get("boxes", []):
		var from := to_godot(pair[0]) * size
		var to := to_godot(pair[1]) * size
		_add_box(body, (to - from).abs(), Transform3D(Basis.IDENTITY, (from + to) * 0.5))
	for spec: Dictionary in entry.get("ladders", []):
		_add_ladder(body, spec, size)


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _data


## A point of the kit (x, y to the back, z up) as a point of the model in Godot.
static func to_godot(point: Array) -> Vector3:
	return Vector3(float(point[0]), float(point[2]), -float(point[1]))


static func _add_box(body: CollisionObject3D, size: Vector3, at: Transform3D) -> void:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.transform = at
	body.add_child(shape)


static func _add_ladder(body: CollisionObject3D, spec: Dictionary, size: Vector3) -> void:
	var foot := to_godot(spec["foot"]) * size
	var head := to_godot(spec["head"]) * size
	var deck := float(spec["deck"]) * size.y
	var exit: Array = spec["exit"]
	var run := head - foot
	# The rungs are solid: Wren takes hold of them, never walks through.
	var side := Vector3.UP.cross(Vector3(run.x, 0.0, run.z)).normalized()
	var up := run.normalized()
	_add_box(
		body,
		Vector3(RUNG_SIZE.x, run.length(), RUNG_SIZE.y),
		Transform3D(Basis(side, up, side.cross(up)), (foot + head) * 0.5)
	)
	var ladder := KitLadder.new()
	ladder.name = "Ladder"
	ladder.add_to_group(KitLadder.GROUP)
	body.add_child(ladder, true)
	var top := foot.lerp(head, clampf(inverse_lerp(foot.y, head.y, deck), 0.0, 1.0))
	var stand := to_godot([exit[0], exit[1], spec["deck"]]) * size
	# The nodes above may still be moving into place: world points are read when needed.
	ladder.set_meta(&"local", [foot, top, -Vector3(run.x, 0.0, run.z).normalized(), stand])
	ladder.tree_entered.connect(_place.bind(ladder), CONNECT_DEFERRED)
	if ladder.is_inside_tree():
		_place(ladder)


static func _place(ladder: KitLadder) -> void:
	if not ladder.is_inside_tree():
		return
	var local: Array = ladder.get_meta(&"local")
	var world := (ladder.get_parent() as Node3D).global_transform
	ladder.foot = world * (local[0] as Vector3)
	ladder.top = world * (local[1] as Vector3)
	ladder.normal = (world.basis * (local[2] as Vector3)).normalized()
	ladder.exit = world * (local[3] as Vector3)
