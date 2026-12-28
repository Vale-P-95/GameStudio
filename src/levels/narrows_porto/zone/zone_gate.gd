## A gate that opens from one side only, the first time Wren comes to it, and stays open.
class_name ZoneGate
extends StaticBody3D

const LAYER_WORLD := 1
const LAYER_PLAYER_BODY := 2
const REACH := Vector3(3.0, 2.5, 5.0)

var is_open := false


## Raises it from an entry of "cancelli" in the layout, painted with `material`. Call once.
func build(spec: Dictionary, material: Material) -> void:
	name = spec["nome"]
	collision_layer = LAYER_WORLD
	var numbers: Array = spec["scatola"]
	var low := NarrowsPorto.point_of(numbers.slice(0, 3))
	var size := NarrowsPorto.point_of(numbers.slice(3, 6)) - low
	position = low + size * 0.5
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	add_child(shape)
	var planks := BoxMesh.new()
	planks.size = size
	planks.material = material
	var drawn := MeshInstance3D.new()
	drawn.mesh = planks
	add_child(drawn)
	var side := Area3D.new()
	side.collision_layer = 0
	side.collision_mask = LAYER_PLAYER_BODY
	side.monitorable = false
	side.position = Vector3(spec["apre"][0], 0.0, spec["apre"][1])
	var room := BoxShape3D.new()
	room.size = REACH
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
