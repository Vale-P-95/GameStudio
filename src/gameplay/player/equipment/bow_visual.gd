## The bow in Wren's hand: bends the limbs, pulls the string and holds the arrow
## on it. The model (`tools/blender/shortbow.py`) lies along -Z and shoots
## toward +Y; its shape key "Draw" is the full draw.
class_name BowVisual
extends Node3D

const DRAW_SHAPE := &"Draw"
## The string at the middle of the bow, strung and fully drawn.
const STRING_AT_REST := Vector3(0.0, -0.157, -0.03)
const STRING_DRAWN := Vector3(0.0, -0.602, -0.03)
## Where the arrow crosses the grip, on the shelf.
const SHELF := Vector3(0.026, 0.0, -0.044)
## Below this the arrow is not on the string.
const NOCKED_FROM := 0.02
## Per second, how fast a cancelled draw comes back.
const EASE_BACK := 4.0

@export var arrow_scene: PackedScene

var draw := 0.0:
	set(value):
		draw = clampf(value, 0.0, 1.0)
		_apply()

var _mesh: MeshInstance3D
var _arrow: Node3D
## Where the string was last, in global space, for when the bow is out of the tree.
var _last_string_point := Vector3.ZERO


func _ready() -> void:
	for node in find_children("*", "MeshInstance3D", true, false):
		if (node as MeshInstance3D).find_blend_shape_by_name(DRAW_SHAPE) >= 0:
			_mesh = node
	if arrow_scene != null and _mesh != null:
		_arrow = arrow_scene.instantiate()
		_mesh.add_child(_arrow)
	_apply()


## Follows the pull `wanted`; a shot (`loosed`) snaps the string back, a
## cancelled one eases it.
func follow(wanted: float, loosed: bool, delta: float) -> void:
	if loosed or wanted >= draw:
		draw = wanted
	else:
		draw = move_toward(draw, wanted, EASE_BACK * delta)


## The middle of the string as it is drawn now, in global space. A bow already
## put away (weapon changed while the hand lets go) keeps its last point.
func string_point() -> Vector3:
	if not is_inside_tree():
		return _last_string_point
	var on_bow := STRING_AT_REST.lerp(STRING_DRAWN, draw)
	_last_string_point = (_mesh.global_transform * on_bow if _mesh != null else global_position)
	return _last_string_point


## True while an arrow lies on the string. For tests.
func has_arrow() -> bool:
	return _arrow != null and _arrow.visible


func _apply() -> void:
	if _mesh == null:
		return
	_mesh.set_blend_shape_value(_mesh.find_blend_shape_by_name(DRAW_SHAPE), draw)
	if _arrow == null:
		return
	_arrow.visible = draw > NOCKED_FROM
	var nock := STRING_AT_REST.lerp(STRING_DRAWN, draw)
	_arrow.transform = Transform3D(Basis.looking_at(SHELF - nock, Vector3.BACK), nock)
