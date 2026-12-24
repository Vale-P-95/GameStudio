## A rotten board of a loft: it takes Wren's weight for a moment, then gives way and drops her to
## the floor below. It is back once she has left and the dust has settled.
class_name RottenBoard
extends Node3D

## Seconds between the first step and the break.
const HOLD := 0.45
## Seconds before a fallen board is back.
const BACK_AFTER := 14.0
const SIZE := Vector3(0.62, 0.08, 1.12)
const PIECE := "rotten_board"

var broken := false

var _mesh := MeshInstance3D.new()
var _shape := CollisionShape3D.new()
var _feel := Area3D.new()
var _weighed := false


## Adds one board for every entry of `boards` ({x, y, z, yaw}; y is the top of the loft floor).
static func build(host: Node3D, boards: Array, player_layer: int) -> Array[RottenBoard]:
	var made: Array[RottenBoard] = []
	for entry: Dictionary in boards:
		var board := RottenBoard.new()
		board.name = "RottenBoard_%d" % made.size()
		board.position = Vector3(float(entry["x"]), float(entry["y"]), float(entry["z"]))
		board.rotation.y = deg_to_rad(float(entry["yaw"]))
		board._feel.collision_mask = player_layer
		host.add_child(board)
		made.append(board)
	return made


func _init() -> void:
	_mesh.mesh = KitLibrary.mesh(PIECE, 0)
	add_child(_mesh)
	var body := StaticBody3D.new()
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	body.set_meta(&"floor", PIECE)
	add_child(body)
	var box := BoxShape3D.new()
	box.size = SIZE
	_shape.shape = box
	_shape.position.y = -SIZE.y * 0.5
	body.add_child(_shape)
	_feel.collision_layer = 0
	var over := BoxShape3D.new()
	over.size = Vector3(SIZE.x, 0.3, SIZE.z)
	var reach := CollisionShape3D.new()
	reach.shape = over
	reach.position.y = 0.15
	_feel.add_child(reach)
	add_child(_feel)
	_feel.body_entered.connect(_on_step)


func _on_step(_body: Node3D) -> void:
	if broken or _weighed:
		return
	_weighed = true
	var sag := create_tween()
	sag.tween_property(_mesh, "position:y", -0.05, HOLD)
	sag.tween_callback(give_way)


## The board falls: nothing holds there until it is back.
func give_way() -> void:
	if broken:
		return
	broken = true
	_shape.set_deferred("disabled", true)
	var drop := create_tween().set_parallel()
	drop.tween_property(_mesh, "position:y", -2.3, 0.5).set_ease(Tween.EASE_IN).set_trans(
		Tween.TRANS_QUAD
	)
	drop.tween_property(_mesh, "rotation:z", 0.5, 0.5)
	drop.chain().tween_interval(BACK_AFTER)
	drop.chain().tween_callback(restore)


## Puts the board back; waits while something stands where it was.
func restore() -> void:
	if _feel.is_inside_tree() and not _feel.get_overlapping_bodies().is_empty():
		get_tree().create_timer(1.0).timeout.connect(restore)
		return
	broken = false
	_weighed = false
	_mesh.position.y = 0.0
	_mesh.rotation.z = 0.0
	_shape.set_deferred("disabled", false)
