## A spot where the interact action does something, with its prompt floating
## over it while Wren is close enough.
class_name Station
extends Area3D

signal used(player: Node3D)

const LAYER_PLAYER_BODY := 2

var _prompt := Label3D.new()


static func create(prompt: String, radius: float) -> Station:
	var station := Station.new()
	station.collision_layer = 0
	station.collision_mask = LAYER_PLAYER_BODY
	var shape := SphereShape3D.new()
	shape.radius = radius
	var collider := CollisionShape3D.new()
	collider.shape = shape
	station.add_child(collider)
	station._prompt.text = prompt
	station._prompt.position.y = 1.8
	station._prompt.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	station._prompt.pixel_size = 0.006
	station._prompt.visible = false
	station.add_child(station._prompt)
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


func _on_body(body: Node3D, inside: bool) -> void:
	if body.is_in_group(&"player"):
		_prompt.visible = inside
