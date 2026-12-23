## Unseen floors of a level, from the `decks` list of its layout: [width, [x, y, z], [x, y, z]...].
## The hero cannot step up, so where two pieces do not meet a deck makes the walk one surface.
class_name LevelDecks
extends RefCounted

const THICKNESS := 0.16


## Adds one body with a slab for every stretch of `decks` to `host`, and returns it.
static func build(host: Node3D, decks: Array) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "Decks"
	body.collision_layer = ObjectPlacer.LAYER_WORLD
	host.add_child(body)
	for deck: Array in decks:
		for i in range(1, deck.size() - 1):
			var from := Vector3(deck[i][0], deck[i][1], deck[i][2])
			var to := Vector3(deck[i + 1][0], deck[i + 1][1], deck[i + 1][2])
			body.add_child(_slab(float(deck[0]), from, to))
	return body


static func _slab(width: float, from: Vector3, to: Vector3) -> CollisionShape3D:
	var way := to - from
	var plank := BoxShape3D.new()
	plank.size = Vector3(width, THICKNESS, way.length())
	var part := CollisionShape3D.new()
	part.shape = plank
	var turn := Basis.looking_at(way.normalized())
	part.transform = Transform3D(turn, (from + to) * 0.5 - turn.y * THICKNESS * 0.5)
	return part
