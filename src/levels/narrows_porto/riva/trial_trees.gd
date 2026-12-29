## Trees put beside the pines of the harbour to be judged, with trunks that stop who walks.
## They live in a scene of their own (narrows_porto_alberi.tscn): the harbour is not touched until
## one of them is chosen.
class_name TrialTrees
extends ShorePlants

## How thick the trunk of each kind is at the knee (m), for each metre of its scale.
@export var trunk_radius: Dictionary[String, float] = {}
@export var trunk_height := 2.6


func _ready() -> void:
	super()
	var body := StaticBody3D.new()
	body.name = "Trunks"
	body.collision_mask = 0
	add_child(body)
	for i in planting.kinds.size():
		var trunk := CylinderShape3D.new()
		var place := planting.places[i]
		trunk.radius = trunk_radius.get(planting.kinds[i], 0.3) * place.basis.get_scale().x
		trunk.height = trunk_height
		var solid := CollisionShape3D.new()
		solid.shape = trunk
		solid.position = place.origin + Vector3.UP * trunk_height * 0.5
		body.add_child(solid)
