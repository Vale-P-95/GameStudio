## One place to pick something up (D-057): a material or a kit item. It has no
## height of its own in the data; whoever builds it stands it on the ground.
## The look is a placeholder cluster until the modelled plants arrive.
class_name GatherPoint
extends Area3D

const REACH := 2.0
const COLOURS := {
	&"herbs": Color("#5E8C4A"),
	&"rush": Color("#8A9A52"),
	&"reed": Color("#B9A766"),
	&"clay": Color("#A8603F"),
	&"river_stone": Color("#8C8F8A"),
	&"ash_wood": Color("#B7A184"),
	&"oak_wood": Color("#7C5B3A"),
	&"beeswax": Color("#D6A62E"),
	&"heron_feather": Color("#C9CFD6"),
	&"offering": Color("#3F6B35"),
}
const STALKS: Array[StringName] = [&"herbs", &"rush", &"reed", &"heron_feather"]
const LOGS: Array[StringName] = [&"ash_wood", &"oak_wood", &"offering"]

var item_id: StringName
var count: int = 1
var taken: bool = false


static func create(id: StringName, amount: int, player_layer: int) -> GatherPoint:
	var point := GatherPoint.new()
	point.item_id = id
	point.count = amount
	point.collision_layer = 0
	point.collision_mask = player_layer
	var shape := SphereShape3D.new()
	shape.radius = REACH
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = 0.8
	point.add_child(collider)
	point._build_look()
	return point


## Picked up: gone until the next rest.
func set_taken(value: bool) -> void:
	taken = value
	visible = not value


func _build_look() -> void:
	var material := StandardMaterial3D.new()
	material.albedo_color = COLOURS.get(item_id, Color("#8A7B62"))
	material.roughness = 1.0
	for i in 5:
		var piece := MeshInstance3D.new()
		var angle := TAU * i / 5.0
		var at := Vector3(cos(angle), 0.0, sin(angle)) * (0.12 + 0.05 * i)
		if STALKS.has(item_id):
			var stalk := CylinderMesh.new()
			stalk.top_radius = 0.005
			stalk.bottom_radius = 0.03
			stalk.height = 0.45 + 0.07 * i
			piece.mesh = stalk
			at.y = stalk.height * 0.5
			piece.rotation = Vector3(sin(angle) * 0.25, 0.0, -cos(angle) * 0.25)
		elif LOGS.has(item_id):
			var stick := CylinderMesh.new()
			stick.top_radius = 0.05
			stick.bottom_radius = 0.06
			stick.height = 0.6
			piece.mesh = stick
			at.y = 0.06 + 0.04 * (i % 2)
			piece.rotation = Vector3(PI * 0.5, angle, 0.0)
		else:
			var stone := SphereMesh.new()
			stone.radius = 0.09 + 0.012 * i
			stone.height = stone.radius * 1.3
			piece.mesh = stone
			at.y = stone.radius * 0.5
		piece.position = at
		piece.material_override = material
		add_child(piece)
