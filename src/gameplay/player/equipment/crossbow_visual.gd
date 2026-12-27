## The crossbow in Wren's hands: the string held back by the nut and the bolt on the rail while
## it is loaded, the string slack after the shot and wound back during the reload.
##
## The model (build_regional_weapons.py) grows along +Y with its rail on +Z; its shape key "Draw"
## is the string on the nut.
class_name CrossbowVisual
extends Node3D

const DRAW_SHAPE := &"Draw"
## Foot of the bolt: on the nut, in the groove of the rail.
const REST := Vector3(0.0, 0.138, 0.054)
## Bolts are modelled along -Z.
const ALONG_RAIL := Basis(Vector3.RIGHT, PI / 2.0)

@export var bolt_scene: PackedScene

## How far the string is wound back: 1 is on the nut.
var draw := 1.0:
	set(value):
		draw = clampf(value, 0.0, 1.0)
		_apply()

var _mesh: MeshInstance3D
var _bolt: Node3D
var _was_fired := false
var _supplied := true


func _ready() -> void:
	for node in find_children("*", "MeshInstance3D", true, false):
		if (node as MeshInstance3D).find_blend_shape_by_name(DRAW_SHAPE) >= 0:
			_mesh = node
	if bolt_scene != null and _mesh != null:
		_bolt = bolt_scene.instantiate()
		_bolt.transform = Transform3D(ALONG_RAIL, REST)
		_mesh.add_child(_bolt)
	_apply()


## Follows the shooter: a new shot (`fired` turning true) lets the string go, then it is wound
## back in `reload_time` seconds. Without shots left (`supplied` false) the rail stays empty.
func follow(fired: bool, supplied: bool, reload_time: float, delta: float) -> void:
	_supplied = supplied
	if fired and not _was_fired:
		draw = 0.0
	else:
		draw = move_toward(draw, 1.0, delta / maxf(reload_time, 0.01))
	_was_fired = fired


## True while a bolt lies on the rail.
func is_loaded() -> bool:
	return _bolt != null and _bolt.visible


func _apply() -> void:
	if _mesh != null:
		_mesh.set_blend_shape_value(_mesh.find_blend_shape_by_name(DRAW_SHAPE), draw)
	if _bolt != null:
		_bolt.visible = _supplied and draw >= 1.0
