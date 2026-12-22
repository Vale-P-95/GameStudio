## The Landing Stone (POI S04a): a mossy boulder set on end in the mud beside the planks, where
## the boats come in.
class_name LandingStone
extends StaticBody3D

const MODEL := "res://assets/art/3d/environments/rocks/rock_field_b_LOD0.glb"
const SIZE := Vector3(1.0, 2.7, 0.85)
const TURN := Vector3(4.0, 35.0, -6.0)
## From the point of the layout (m): the planks stay free.
const BESIDE := Vector3(0.0, -0.15, -1.75)
const LOOK := {"stone": "#6E746E", "deep": "#363E42", "lichen": "#66743A", "dust": "#4E4A30"}
const HEIGHT := 1.7
const RADIUS := 0.6


static func create(at: Vector3) -> LandingStone:
	var stone := LandingStone.new()
	stone.name = "DockStone"
	stone.collision_layer = StillmereWorld.LAYER_WORLD
	stone.position = at + BESIDE
	var model := (load(MODEL) as PackedScene).instantiate() as Node3D
	model.basis = Basis.from_euler(TURN * (PI / 180.0)).scaled_local(SIZE)
	stone.add_child(model)
	var paint := LandDressing.stone_material(LOOK)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		part.material_override = paint
	var shape := CylinderShape3D.new()
	shape.radius = RADIUS
	shape.height = HEIGHT
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.position.y = HEIGHT * 0.5
	stone.add_child(collider)
	return stone
