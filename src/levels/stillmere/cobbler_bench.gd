## The leprechaun's bench on the village pier (I-114, I-115). It gives
## itself away by the tick of a little hammer; once found it stays, and the
## map notes it. The hammer is the recorded tap.
class_name CobblerBench
extends Node3D

const HEARD_WITHIN := 40.0
const TICK := "res://audio/sfx/sfx_cobbler_tick_01.wav"
const FURNITURE := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"

var _speaker := AudioStreamPlayer3D.new()
var _cobbler: CobblerAtWork


func _ready() -> void:
	name = "CobblerBench"
	_build_bench()
	_speaker.name = "Hammer"
	_speaker.bus = &"SFX" if AudioServer.get_bus_index(&"SFX") >= 0 else &"Master"
	_speaker.stream = load(TICK)
	_speaker.max_distance = HEARD_WITHIN
	_speaker.unit_size = 5.0
	add_child(_speaker)
	var station := Station.create(tr("The little hammer") + "  [{key}]", 2.4)
	station.name = "Station"
	station.used.connect(visit)
	add_child(station)
	var landmark := MapLandmark.new()
	landmark.name = "Landmark"
	landmark.id = &"cobbler_bench"
	landmark.kind = MapLandmark.Kind.SHELTER
	landmark.notice_radius = 4.0
	add_child(landmark)
	GameSession.map.place_noted.connect(_on_place_noted)
	Events.game_loaded.connect(_on_game_loaded)
	var lamp := LanternPost.new()
	lamp.position = Vector3(-1.5, 0.0, -0.3)
	lamp.rotation.y = PI / 4.0
	add_child(lamp)
	_fit.call_deferred()


## Opens the bench: collect what is ready, or order the next piece.
func visit(player: Node3D) -> DialogueBalloon:
	GameSession.cobbler.found = true
	var balloon := HearthTalk.open(
		self, "cobbler", [{"Cobbler": CobblerTalk.new(player as Player)}]
	)
	_cobbler.attend()
	balloon.finished.connect(_cobbler.resume)
	return balloon


func _fit() -> void:
	GameSession.cobbler.apply_to(get_tree().get_first_node_in_group(&"player") as Player)


func _on_place_noted(id: StringName) -> void:
	if id == &"cobbler_bench":
		GameSession.cobbler.found = true


func _on_game_loaded(_slot: int) -> void:
	_fit()


## The shoemaker's bench and stool, and the leprechaun behind them.
func _build_bench() -> void:
	for piece: Array in [["boot_bench", Vector3.ZERO], ["stool", Vector3(0.85, 0.0, -0.25)]]:
		var model := (load(FURNITURE % piece[0]) as PackedScene).instantiate() as Node3D
		model.position = piece[1]
		InteriorRoom.dress(model)
		add_child(model)
	_cobbler = CobblerAtWork.new()
	_cobbler.name = "Leprechaun"
	_cobbler.position = Vector3(0.0, CobblerAtWork.STAND_HEIGHT, -CobblerAtWork.BENCH_DISTANCE)
	_cobbler.struck.connect(_speaker.play)
	add_child(_cobbler)
