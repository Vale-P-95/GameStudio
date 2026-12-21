## The thin flats of the Sink (design/mechanics/incontri-e-bestiario.md, section 4):
## shallow mud where the Tarantasio runs aground. Put it on no layer, with the
## creature body layer (3) in its mask; any creature with `strand()` that
## enters gets stranded.
class_name ThinFlats
extends Area3D


func _ready() -> void:
	monitoring = true
	monitorable = false
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if body.has_method(&"strand"):
		body.call(&"strand")
