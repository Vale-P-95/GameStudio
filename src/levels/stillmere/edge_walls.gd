## The terrain stops at its edge and nothing lies past it: unseen walls just inside keep Wren on
## the land.
class_name EdgeWalls
extends StaticBody3D

## How far inside the edge of the terrain the walls stand, how thick and how tall they are and
## how far under the zero of the land they start (m).
const INSET := 1.5
const THICKNESS := 4.0
const HEIGHT := 500.0
const DEPTH := 100.0


func _init(land_size: float = 0.0, layer: int = 0) -> void:
	name = "EdgeWalls"
	collision_layer = layer
	collision_mask = 0
	var side_shape := BoxShape3D.new()
	side_shape.size = Vector3(THICKNESS, HEIGHT, land_size)
	for side in 4:
		var turn := Basis(Vector3.UP, side * PI / 2.0)
		var out := turn * Vector3(land_size / 2.0 - INSET + THICKNESS / 2.0, 0.0, 0.0)
		var wall := CollisionShape3D.new()
		wall.shape = side_shape
		wall.transform = Transform3D(turn, out + Vector3.UP * (HEIGHT / 2.0 - DEPTH))
		add_child(wall)
