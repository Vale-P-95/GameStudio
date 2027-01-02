## Something that shuts a way and can be cleared from one place only, the first time Wren comes
## there, and stays open: the bar of the slide, the fallen masthead and the hatch of the wreck.
class_name ZoneGate
extends StaticBody3D

signal opened

const LAYER_WORLD := 1
const LAYER_PLAYER_BODY := 2
const REACH := Vector3(3.0, 2.5, 5.0)
## Where the way is seen through: the room around the place that clears it is smaller there.
const GRATE_REACH := Vector3(1.6, 2.0, 1.6)
const BARS := 6
## A bar across planks that are shut from inside: how thick it is (m).
const BOLT := 0.2

var is_open := false

var _shut: Array[Node3D] = []
var _ajar: Array[Node3D] = []
## Boxes of the open leaves, two corners each: they stop her like the shut ones did.
var _leaves: Array = []
var _planks: Material


## Raises it from an entry of "cancelli" in the layout, painted with `material`. Call once.
func build(spec: Dictionary, material: Material) -> void:
	name = spec["nome"]
	_leaves = spec.get("ante_aperte", [])
	_planks = material
	collision_layer = LAYER_WORLD
	var size: Vector3
	var from: Vector3
	if spec.has("scatola"):
		var numbers: Array = spec["scatola"]
		var low := NarrowsPorto.point_of(numbers.slice(0, 3))
		size = NarrowsPorto.point_of(numbers.slice(3, 6)) - low
		position = low + size * 0.5
		from = position + Vector3(spec["apre"][0], 0.0, spec["apre"][1])
	else:
		size = NarrowsPorto.point_of(spec["misure"])
		position = NarrowsPorto.point_of(spec["centro"])
		rotation.y = deg_to_rad(spec["gradi"])
		from = NarrowsPorto.point_of(spec["apre"])
	_stop(size, Vector3.ZERO)
	var grate: bool = spec.get("grata", false)
	if grate:
		for i in BARS:
			var across := size.x * ((i + 0.5) / BARS - 0.5)
			_draw(Vector3(size.x * 0.4 / BARS, size.y, size.z), Vector3(across, 0.0, 0.0), material)
	else:
		_draw(size, Vector3.ZERO, material)
	if spec.has("stanga"):
		# On the side it opens from, as high above the ground as the plan says.
		var inside := signf(spec["apre"][0]) * (size.x + BOLT) * 0.5
		var tall: float = spec["stanga"] - size.y * 0.5
		_draw(Vector3(BOLT, BOLT, size.z * 1.05), Vector3(inside, tall, 0.0), material)
	var side := Area3D.new()
	side.collision_layer = 0
	side.collision_mask = LAYER_PLAYER_BODY
	side.monitorable = false
	side.position = transform.affine_inverse() * from
	var room := BoxShape3D.new()
	room.size = GRATE_REACH if grate else REACH
	var where := CollisionShape3D.new()
	where.shape = room
	side.add_child(where)
	side.body_entered.connect(func(_body: Node3D) -> void: open())
	add_child(side)


func open() -> void:
	if is_open:
		return
	is_open = true
	for child in get_children():
		child.queue_free()
	for leaf: Array in _leaves:
		var low := NarrowsPorto.point_of(leaf.slice(0, 3))
		var size := NarrowsPorto.point_of(leaf.slice(3, 6)) - low
		var at := transform.affine_inverse() * (low + size * 0.5)
		_stop(size.abs(), at)
		if _ajar.is_empty():
			_draw(size.abs(), at, _planks)
	for piece in _shut:
		piece.visible = false
	for piece in _ajar:
		piece.visible = true
	opened.emit()


## Finished pieces to show in place of its plain planks: `shut` until it opens, `ajar` from then on.
func wear(shut: Array[Node3D], ajar: Array[Node3D]) -> void:
	_shut = shut
	_ajar = ajar
	for piece in _ajar:
		piece.visible = false
	for planks: MeshInstance3D in find_children("*", "MeshInstance3D", false, false):
		planks.queue_free()


func _stop(size: Vector3, at: Vector3) -> void:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = at
	# It may open from inside a physics callback.
	if is_open:
		add_child.call_deferred(shape)
	else:
		add_child(shape)


func _draw(size: Vector3, at: Vector3, material: Material) -> void:
	var planks := BoxMesh.new()
	planks.size = size
	planks.material = material
	var drawn := MeshInstance3D.new()
	drawn.mesh = planks
	drawn.position = at
	add_child(drawn)
