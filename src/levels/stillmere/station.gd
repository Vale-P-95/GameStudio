## A spot where the interact action does something, with its prompt floating
## over it while Wren is close enough.
class_name Station
extends Area3D

signal used(player: Node3D)

const LAYER_PLAYER_BODY := 2

## Height above the spot where the prompt hangs, in metres.
const HEIGHT := 2.6

var _slip := PromptSlip.new()
var _prompt := ""
var _tail := ""
var _inside := false


## `prompt` is the text to translate, not the translation: the slip follows a change of language.
## `prompt` and `tail` (added as it is) may hold `{key}`, filled with the interact key or button.
static func create(prompt: String, radius: float, tail := "") -> Station:
	var station := Station.new()
	station.collision_layer = 0
	station.collision_mask = LAYER_PLAYER_BODY
	var shape := SphereShape3D.new()
	shape.radius = radius
	var collider := CollisionShape3D.new()
	collider.shape = shape
	station.add_child(collider)
	# On the screen, not in the world: always legible and never inside a wall.
	var layer := CanvasLayer.new()
	layer.name = "Screen"
	layer.layer = 5
	station.add_child(layer)
	station._prompt = prompt
	station._tail = tail
	station._write()
	station._slip.visible = false
	layer.add_child(station._slip)
	station.visibility_changed.connect(station._place)
	station.body_entered.connect(station._on_body.bind(true))
	station.body_exited.connect(station._on_body.bind(false))
	return station


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("interact"):
		return
	for body in get_overlapping_bodies():
		if body.is_in_group(&"player"):
			get_viewport().set_input_as_handled()
			used.emit(body as Node3D)
			return


func _process(_delta: float) -> void:
	if _inside:
		_place()


## The line on the prompt slip.
func prompt_text() -> String:
	return _slip.label.text


## True while the prompt is on screen.
func prompt_shown() -> bool:
	return _slip.visible


func _write() -> void:
	var line := (tr(_prompt) + _tail).format({"key": HintData.key_label(&"interact")})
	if _slip.label.text != line:
		_slip.write(line)


func _on_body(body: Node3D, inside: bool) -> void:
	if body.is_in_group(&"player"):
		_inside = inside
		_place()


## Hangs the slip over the spot as the camera sees it.
func _place() -> void:
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	var spot := global_position + Vector3.UP * HEIGHT if is_inside_tree() else Vector3.ZERO
	var seen := camera == null or not camera.is_position_behind(spot)
	_write()
	_slip.visible = _inside and is_visible_in_tree() and seen
	if _slip.visible and camera != null:
		_slip.position = camera.unproject_position(spot) - _slip.size * 0.5
