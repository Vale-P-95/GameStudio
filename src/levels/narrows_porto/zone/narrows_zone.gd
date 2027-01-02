## The harbour of The Narrows with the three new places around it, as a greybox to walk in: the sea
## cellar under the inn, the slate quarry with its pinewood, the reef with the wreck. The harbour is
## the scene next door, untouched: this one opens the ways into it and adds the rest from
## data/zone_grigio.json, written by tools/blender/narrows_porto/zone/zone.py.
class_name NarrowsZone
extends NarrowsPorto

const ZONES := "res://src/levels/narrows_porto/data/zone_grigio.json"

## Only bodies stop there: neither the camera nor her hands on a ledge ask this layer.
const BODY_LAYER := 1 << 2

## What of the plan the sacks that swing stand for.
const SACKS: Array[String] = ["sacco da colpire", "corda del sacco"]

const LANTERN_COLOR := Color(1.0, 0.72, 0.42)
const LANTERN_REACH := 11.0

## In the shaft of the hoist the rock keeps the camera near her: a wide view, from higher up, with
## her and the sling at the side of the picture.
@export var ride_view: CameraView
## Other narrow shafts where the camera does the same: around the ladders beside the hoist.
@export var shafts: Array[AABB] = []
## Walls to climb whose holds are in a finished model: not painted any more, just as solid.
@export var finished_walls: PackedStringArray = []

var carriers: Array[ZoneCarrier] = []
var gates: Array[ZoneGate] = []

var _rides := false


## The same steps as the harbour, on the wider layout.
func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(ZONES))
	_build()
	_hang_sacks()
	_fill_sea()
	_light()
	for spec: Dictionary in data["trasporti"]:
		var carrier := ZoneCarrier.new()
		add_child(carrier)
		carrier.build(spec, _surface("legno"))
		carriers.append(carrier)
	for works: HoistWorks in find_children("*", "HoistWorks", false, false):
		works.serve(carriers[0])
	for works: RaftWorks in find_children("*", "RaftWorks", false, false):
		works.serve(carriers[1])
	for works: TideWorks in find_children("*", "TideWorks", false, false):
		works.serve(self)
	for spec: Dictionary in data["cancelli"]:
		var gate := ZoneGate.new()
		add_child(gate)
		gate.build(spec, _surface("legno"))
		if spec.has("modello"):
			_dress(gate, spec["modello"])
		gates.append(gate)
	_stand_ladders()
	for spec: Dictionary in data["pareti"]:
		_mark_wall(spec)
	for spec: Dictionary in data["argini"]:
		_bar_way(spec)
	for lamp: Array in data["lumi"]:
		_hang_lantern(point_of(lamp))
	ShadowTwins.new().release(self)
	LanternShade.settle(self)
	_share_shadow_map()
	_hide_what_walls_cover()
	if not with_player:
		$Overlay.visible = false
		return
	player = PLAYER.instantiate()
	add_child(player)
	welcome(player)
	_sea.welcome(player)
	var herbs := HerbGarden.new()
	herbs.name = "HerbGarden"
	herbs.setup(player)
	add_child(herbs)
	var veil := LensVeil.new()
	veil.name = "LensVeil"
	add_child(veil)
	veil.setup(player, self)
	_start_playing()
	audio.hear_ways(carriers, gates)


func _physics_process(delta: float) -> void:
	super(delta)
	if player == null or ride_view == null or carriers.is_empty():
		return
	var at := player.global_position
	var rides := carriers[0].carries(at)
	rides = rides or shafts.any(func(shaft: AABB) -> bool: return shaft.has_point(at))
	if rides != _rides:
		_rides = rides
		player.camera_rig.use_view(ride_view if rides else view)


## The sacks of the plan stand still: the ones that swing take their place, body and all.
func _hang_sacks() -> void:
	var sacks := find_children("*", "HangingSack", false, false)
	sacks = sacks.filter(func(sack: HangingSack) -> bool: return sack.has_node(sack.corner))
	if sacks.is_empty():
		return
	for shape in $Collisions.get_children():
		if SACKS.any(func(title: String) -> bool: return shape.name.begins_with(title)):
			shape.free()
	for sack: HangingSack in sacks:
		sack.hang(sack.get_node(sack.corner))


## Gives a gate the two meshes of a finished corner that show it shut and open.
func _dress(gate: ZoneGate, spec: Dictionary) -> void:
	var corner := get_node_or_null(NodePath(spec["nodo"]))
	if corner == null:
		return
	var looks: Array[Array] = [[], []]
	for prefix: String in ["", FinishedCorner.FAR, FinishedCorner.SHADOW + "_"]:
		looks[0].append(corner.find_child(prefix + spec["chiuso"], true, false))
		looks[1].append(corner.find_child(prefix + spec["aperto"], true, false))
	gate.wear(
		Array(looks[0], TYPE_OBJECT, &"Node3D", null), Array(looks[1], TYPE_OBJECT, &"Node3D", null)
	)


## The cellar has no daylight past its mouth: lanterns lead from there to the hoist.
func _hang_lantern(at: Vector3) -> void:
	var lantern := OmniLight3D.new()
	lantern.position = at
	lantern.light_color = LANTERN_COLOR
	lantern.light_energy = 2.0
	lantern.omni_range = LANTERN_REACH
	lantern.omni_attenuation = 1.2
	add_child(lantern)


## Keeps her off the roofs, where the finished model will have something to see.
func _bar_way(spec: Dictionary) -> void:
	var bounds := _bounds_of(spec)
	var box := BoxShape3D.new()
	box.size = bounds.size
	var shape := CollisionShape3D.new()
	shape.shape = box
	var bar := StaticBody3D.new()
	bar.name = spec["nome"]
	bar.position = bounds.get_center()
	bar.collision_layer = BODY_LAYER
	bar.collision_mask = 0
	bar.add_child(shape)
	add_child(bar)


## A stretch of wall with holds, in a body of its own: only there she climbs.
func _mark_wall(spec: Dictionary) -> void:
	var bounds := _bounds_of(spec)
	var wall := StaticBody3D.new()
	wall.name = spec["nome"]
	wall.position = bounds.get_center()
	wall.collision_layer = WORLD_LAYER
	wall.collision_mask = 0
	wall.add_to_group(TraversalProbe.CLIMBABLE_GROUP)
	var box := BoxShape3D.new()
	box.size = bounds.size
	var shape := CollisionShape3D.new()
	shape.shape = box
	wall.add_child(shape)
	add_child(wall)
	if finished_walls.has(spec["nome"]):
		return
	var drawn_box := BoxMesh.new()
	drawn_box.size = bounds.size
	drawn_box.material = _surface("appiglio")
	var drawn := MeshInstance3D.new()
	drawn.mesh = drawn_box
	wall.add_child(drawn)


## One that hangs from a hatch comes down when that is opened.
func _stand_ladder(spec: Dictionary, wear := true) -> KitLadder:
	var ladder := super(spec, wear)
	if not spec.has("dopo"):
		return ladder
	ladder.remove_from_group(KitLadder.GROUP)
	ladder.visible = false
	for gate in gates:
		if gate.name == spec["dopo"]:
			gate.opened.connect(_let_down.bind(ladder))
	return ladder


func _let_down(ladder: KitLadder) -> void:
	ladder.visible = true
	ladder.add_to_group(KitLadder.GROUP)
