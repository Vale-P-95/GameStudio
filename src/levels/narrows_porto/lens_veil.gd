class_name LensVeil
extends Node
## Lets Wren be seen through the fish hung to dry: what hangs between her and the lens fades softly
## and comes back. At rest it draws nothing more than before.

const FISH := "res://assets/art/environments/narrows_porto/stoccafisso.tres"
## Seconds to fade away or to come back.
const TIME := 0.25
## What hangs right at her back does not count (m).
const SHORT := 0.3
## Heights of her body looked for from the lens (m).
const LOOKED_AT: Array[float] = [0.9, 1.5]

var share := 0.0
## Boxes that hold the fish, in the world.
var hung: Array[AABB] = []

var _player: Player
var _fish: ShaderMaterial
var _faded: ShaderMaterial


func setup(player: Player, level: Node) -> void:
	_player = player
	_fish = load(FISH)
	if _faded == null:
		_faded = _fish.next_pass
	for node in level.find_children("Rastrelliera*", "MeshInstance3D", true, false):
		var rack := node as MeshInstance3D
		hung.append(rack.global_transform * rack.get_aabb())
	_show(0.0)


func _exit_tree() -> void:
	# The material is shared and stays loaded: it goes back as it was.
	if _fish != null:
		_show(0.0)
		_fish.next_pass = _faded


func _process(delta: float) -> void:
	var lens := get_viewport().get_camera_3d()
	if lens == null or not is_instance_valid(_player):
		return
	var feet := _player.get_global_transform_interpolated().origin
	var goal := 1.0 if hides(hung, lens.global_position, feet) else 0.0
	var next := move_toward(share, goal, delta / TIME)
	if next <= 0.0 and share <= 0.0:
		return
	for drawn: ShaderMaterial in [_fish, _faded]:
		drawn.set_shader_parameter(&"veil_lens", lens.global_position)
		drawn.set_shader_parameter(&"veil_feet", feet)
	_show(next)


## Whether one of the boxes stands between the lens and her. Pure.
static func hides(boxes: Array[AABB], lens: Vector3, feet: Vector3) -> bool:
	for up in LOOKED_AT:
		var body := feet + Vector3.UP * up
		var end := body.move_toward(lens, SHORT)
		for box in boxes:
			if box.has_point(lens) or box.intersects_segment(lens, end) != null:
				return true
	return false


func _show(value: float) -> void:
	share = value
	_fish.next_pass = _faded if value > 0.0 else null
	for drawn: ShaderMaterial in [_fish, _faded]:
		drawn.set_shader_parameter(&"veil_share", smoothstep(0.0, 1.0, value))
