## The harbour of The Narrows with the three new places around it, as a greybox to walk in: the sea
## cellar under the inn, the slate quarry with its pinewood, the reef with the wreck. The harbour is
## the scene next door, untouched: this one opens the ways into it and adds the rest from
## data/zone_grigio.json, written by tools/blender/narrows_porto/zone/zone.py.
class_name NarrowsZone
extends NarrowsPorto

const ZONES := "res://src/levels/narrows_porto/data/zone_grigio.json"

const LANTERN_COLOR := Color(1.0, 0.72, 0.42)
const LANTERN_REACH := 11.0

## In the shaft of the hoist the rock keeps the camera near her: a wide view, from higher up, with
## her and the sling at the side of the picture.
@export var ride_view: CameraView

var carriers: Array[ZoneCarrier] = []
var gates: Array[ZoneGate] = []

var _rides := false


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
	if player == null or ride_view == null or carriers.is_empty():
		return
	var rides := carriers[0].carries(player.global_position)
	if rides != _rides:
		_rides = rides
		player.camera_rig.use_view(ride_view if rides else view)


## The cellar has no daylight past its mouth: lanterns lead from there to the hoist.
func _hang_lantern(at: Vector3) -> void:
	var lantern := OmniLight3D.new()
	lantern.position = at
	lantern.light_color = LANTERN_COLOR
	lantern.light_energy = 2.0
	lantern.omni_range = LANTERN_REACH
	lantern.omni_attenuation = 1.2
	add_child(lantern)
