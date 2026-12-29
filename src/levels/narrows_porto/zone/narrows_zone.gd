## The harbour of The Narrows with the three new places around it, as a greybox to walk in: the sea
## cellar under the inn, the slate quarry with its pinewood, the reef with the wreck. The harbour is
## the scene next door, untouched: this one opens the ways into it and adds the rest from
## data/zone_grigio.json, written by tools/blender/narrows_porto/zone/zone.py.
class_name NarrowsZone
extends NarrowsPorto

const ZONES := "res://src/levels/narrows_porto/data/zone_grigio.json"

## Only bodies stop there: neither the camera nor her hands on a ledge ask this layer.
const BODY_LAYER := 1 << 2

const LANTERN_COLOR := Color(1.0, 0.72, 0.42)
const LANTERN_REACH := 11.0
## Between the rungs of a ladder (m).
const RUNG_GAP := 0.3
## The camera turns behind her in this time (s) when she starts down from the top of a ladder: that
## is, with her feet nearer to it than this (m).
const HATCH_TURN := 0.45
const HATCH_NEAR := 1.2

## In the shaft of the hoist the rock keeps the camera near her: a wide view, from higher up, with
## her and the sling at the side of the picture.
@export var ride_view: CameraView

var carriers: Array[ZoneCarrier] = []
var gates: Array[ZoneGate] = []

var _rides := false
var _hatch_time := 0.0
var _hatch_yaw := NAN


## The same steps as the harbour, on the wider layout.
func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(ZONES))
	_build()
	_fill_sea()
	_light()
	for spec: Dictionary in data["trasporti"]:
		var carrier := ZoneCarrier.new()
		add_child(carrier)
		carrier.build(spec, _surface("legno"))
		carriers.append(carrier)
	for spec: Dictionary in data["cancelli"]:
		var gate := ZoneGate.new()
		add_child(gate)
		gate.build(spec, _surface("legno"))
		gates.append(gate)
	for spec: Dictionary in data["scale_a_pioli"]:
		_stand_ladder(spec)
	for spec: Dictionary in data["pareti"]:
		_mark_wall(spec)
	for spec: Dictionary in data["argini"]:
		_bar_way(spec)
	for lamp: Array in data["lumi"]:
		_hang_lantern(point_of(lamp))
	if not with_player:
		$Overlay.visible = false
		return
	player = PLAYER.instantiate()
	add_child(player)
	welcome(player)
	_sea.welcome(player)
	choose_view(first_view, true)
	go_to(start_place)
	add_child(PauseMenu.new())
	GameSession.graphics.apply_picture(get_viewport(), self)


func _physics_process(delta: float) -> void:
	super(delta)
	if player == null:
		return
	_look_down_the_hatch(delta)
	if ride_view == null or carriers.is_empty():
		return
	var rides := carriers[0].carries(player.global_position)
	if rides != _rides:
		_rides = rides
		player.camera_rig.use_view(ride_view if rides else view)


## Going down a ladder she turns round, and the lens would stay over the deck she came from: it
## comes round behind her, where the hatch is open, and follows her through it.
func _look_down_the_hatch(delta: float) -> void:
	if player.state != Player.State.CLIMB:
		_hatch_time = 0.0
		return
	var starts := _hatch_time <= 0.0
	_hatch_time += delta
	if starts:
		_hatch_yaw = NAN
		for ladder: KitLadder in get_tree().get_nodes_in_group(KitLadder.GROUP):
			if ladder.top.distance_to(player.global_position) < HATCH_NEAR:
				_hatch_yaw = MovementMath.yaw_of(-ladder.normal)
	if is_nan(_hatch_yaw) or _hatch_time > HATCH_TURN * 3.0:
		return
	var turn := 1.0 - exp(-delta * 3.0 / HATCH_TURN)
	player.camera_rig.yaw = lerp_angle(player.camera_rig.yaw, _hatch_yaw, turn)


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
	var drawn_box := BoxMesh.new()
	drawn_box.size = bounds.size
	drawn_box.material = _surface("appiglio")
	var drawn := MeshInstance3D.new()
	drawn.mesh = drawn_box
	wall.add_child(drawn)
	add_child(wall)


## A ladder to climb; one that hangs from a hatch comes down when that is opened.
func _stand_ladder(spec: Dictionary) -> void:
	var ladder := KitLadder.new()
	ladder.foot = point_of(spec["piede"])
	ladder.top = point_of(spec["cima"])
	ladder.normal = Vector3(spec["verso"][0], 0.0, spec["verso"][1]).normalized()
	ladder.exit = point_of(spec["uscita"])
	var tall := ladder.top.y - ladder.foot.y
	var across := ladder.normal.cross(Vector3.UP)
	var wood := _surface("legno")
	for side in [-1.0, 1.0]:
		_draw_pole(
			ladder, Vector3(0.07, tall, 0.07), across * 0.25 * side + Vector3.UP * tall * 0.5, wood
		)
	for i in int(tall / RUNG_GAP):
		_draw_pole(ladder, Vector3(0.5, 0.05, 0.05), Vector3.UP * (i + 0.5) * RUNG_GAP, wood)
	add_child(ladder)
	if not spec.has("dopo"):
		ladder.add_to_group(KitLadder.GROUP)
		return
	ladder.visible = false
	for gate in gates:
		if gate.name == spec["dopo"]:
			gate.opened.connect(_let_down.bind(ladder))


func _let_down(ladder: KitLadder) -> void:
	ladder.visible = true
	ladder.add_to_group(KitLadder.GROUP)


func _draw_pole(ladder: KitLadder, size: Vector3, at: Vector3, material: Material) -> void:
	var pole := BoxMesh.new()
	pole.size = size
	pole.material = material
	var drawn := MeshInstance3D.new()
	drawn.mesh = pole
	drawn.transform = Transform3D(Basis.looking_at(ladder.normal), ladder.foot + at)
	ladder.add_child(drawn)
