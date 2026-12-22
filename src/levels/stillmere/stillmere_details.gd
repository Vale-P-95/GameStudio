## The things in Stillmere that answer the player: the village (I-13), the
## ink thread on the deer trail (I-26), the silence and the birds before the
## Warden (I-10, I-122), the common table (I-118) and the leprechaun's bench
## (I-114). Kept apart from StillmereWorld, which builds the land itself.
class_name StillmereDetails
extends Node3D

const TRACKING_PATH := "deer_trail"
const WARDEN_ARENA := "tarantasio"
## Spots by point of interest and offset from it, metres.
const TABLE_SPOT := ["S04f", Vector2(-5.0, -5.0)]
const COBBLER_SPOT := ["S02", Vector2(-4.0, 5.0)]
## How far ahead of Wren the birds get up.
const BIRDS_AHEAD := 22.0


## Builds the three for `layout`; `ground` is a Callable(x, z) -> height.
static func create(layout: StillmereLayout, ground: Callable) -> StillmereDetails:
	var node := StillmereDetails.new()
	node.name = "Details"
	var village := VillageChanges.new()
	village.setup(layout, ground)
	node.add_child(village)
	var route := PackedVector3Array()
	for at: Array in layout.paths().get(TRACKING_PATH, {}).get("pts", []):
		route.append(Vector3(float(at[0]), 0.0, float(at[1])))
	if not route.is_empty():
		var trail := InkTrail.new()
		trail.name = "InkTrail"
		var water := layout.water_level() if layout.has_water() else -INF
		trail.build(route, func(x: float, z: float) -> float: return maxf(ground.call(x, z), water))
		node.add_child(trail)
	var arena: Dictionary = layout.data["arenas"].get(WARDEN_ARENA, {})
	if not arena.is_empty():
		var approach := WardenApproach.new()
		approach.name = "WardenApproach"
		approach.centre = Vector2(arena["center"][0], arena["center"][1])
		approach.radii = Vector2(arena["rx"], arena["rz"])
		node.add_child(approach)
		var birds := BirdFlush.new()
		birds.name = "Birds"
		node.add_child(birds)
		approach.entered.connect(
			func(player: Node3D) -> void:
				var to_lake := Vector3(approach.centre.x, 0.0, approach.centre.y)
				to_lake -= player.global_position
				to_lake.y = 0.0
				var ahead := player.global_position + to_lake.normalized() * BIRDS_AHEAD
				birds.flush(ahead, Vector3(approach.centre.x, ahead.y, approach.centre.y))
		)
	node._place(CommonTable.new(), TABLE_SPOT, layout, ground)
	node._place(CobblerBench.new(), COBBLER_SPOT, layout, ground)
	return node


## Stillmere has no HUD of its own yet, so it brings the book if nobody else did.
func _ready() -> void:
	if get_tree().root.find_children("*", "BestiaryPanel", true, false).is_empty():
		var book := BestiaryPanel.new()
		book.name = "Bestiary"
		add_child(book)


func _place(child: Node3D, spot: Array, layout: StillmereLayout, ground: Callable) -> void:
	var at := layout.poi_position(spot[0])
	at.x += spot[1].x
	at.z += spot[1].y
	at.y = maxf(at.y, ground.call(at.x, at.z))
	child.position = at
	add_child(child)
