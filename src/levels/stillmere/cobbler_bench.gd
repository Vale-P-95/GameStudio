## The leprechaun's bench on the village pier (I-114, I-115). It gives
## itself away by the tick of a little hammer; once found it stays, and the
## map notes it. The hammer is the recorded tap.
class_name CobblerBench
extends Node3D

const TICK_SECONDS := 0.55
const HEARD_WITHIN := 40.0
const MODEL := "res://assets/art/creatures/leprecauno/leprecauno.glb"
const TICK := "res://audio/sfx/sfx_cobbler_tick_01.wav"
const FURNITURE := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"

var _speaker := AudioStreamPlayer3D.new()
var _cobbler: Node3D


func _ready() -> void:
	name = "CobblerBench"
	_build_bench()
	_speaker.name = "Hammer"
	_speaker.bus = &"SFX" if AudioServer.get_bus_index(&"SFX") >= 0 else &"Master"
	_speaker.stream = load(TICK)
	_speaker.max_distance = HEARD_WITHIN
	_speaker.unit_size = 5.0
	add_child(_speaker)
	var timer := Timer.new()
	timer.wait_time = TICK_SECONDS
	timer.autostart = true
	timer.timeout.connect(_tap)
	add_child(timer)
	var station := Station.create(tr("The little hammer") + "  [E]", 2.4)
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
	return HearthTalk.open(self, "cobbler", [{"Cobbler": CobblerTalk.new(player as Player)}])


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
	_cobbler = (load(MODEL) as PackedScene).instantiate() as Node3D
	_cobbler.name = "Leprechaun"
	_cobbler.position = Vector3(0.0, 0.0, -0.55)
	add_child(_cobbler)


## He leans into each tap of the hammer and straightens again.
func _tap() -> void:
	_speaker.play()
	var tween := create_tween()
	tween.tween_property(_cobbler, "rotation:x", deg_to_rad(9.0), TICK_SECONDS * 0.25)
	tween.tween_property(_cobbler, "rotation:x", 0.0, TICK_SECONDS * 0.6)
