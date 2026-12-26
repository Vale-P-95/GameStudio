## The common table of The Landing (I-118): a meal before a hunt, where each
## of the three at the table gives one clue about the next creature still to
## bring back. The clue goes into the notebook. No bonuses: only knowing.
class_name CommonTable
extends Node3D

const DATA_PATH := "res://src/levels/stillmere/data/stillmere_table.json"
const CANDLE := "res://assets/art/3d/environments/hollow_plains/interiors/props/candle_15.glb"
const FURNITURE := "res://assets/art/3d/environments/hollow_plains/interiors/furniture/%s.glb"

const CANDLE_LIGHT := Color(1.0, 0.72, 0.4)
const CANDLE_ENERGY := 0.7
## The flame of the candle model: height over the table top and halo around it (m).
const WICK := 0.16
const CANDLE_HALO := 0.22
## Beyond this the small halos of the candles are not drawn (m): past their own fade.
const GLOW_SEEN := LanternPost.GLOW_SEEN

## The diners' places on the benches of the long table.
const SEATS: Array[Vector3] = [
	Vector3(-0.4, 0.45, -0.72), Vector3(0.4, 0.45, -0.72), Vector3(-0.4, 0.45, 0.72)
]

var _data: Dictionary = {}
var _diners := Node3D.new()
var _seated_for := "-"
var _candle_lights: Array[OmniLight3D] = []
var _candle_glow: LampGlow
var _time := 0.0


func _ready() -> void:
	name = "CommonTable"
	_data = JSON.parse_string(FileAccess.get_file_as_string(DATA_PATH))
	_build_table()
	_diners.name = "Diners"
	add_child(_diners)
	_seat_diners()
	Events.creature_catalogued.connect(func(_id: StringName) -> void: _seat_diners())
	Events.game_loaded.connect(func(_slot: int) -> void: _seat_diners())
	var station := Station.create(tr("Sit at the table") + "  [{key}]", 2.6)
	station.name = "Station"
	station.used.connect(func(_player: Node3D) -> void: sit())
	add_child(station)


func _process(delta: float) -> void:
	_time += delta
	for i in _candle_lights.size():
		_candle_lights[i].light_energy = CANDLE_ENERGY * LampGlow.flicker(_time, i + 1)
	_candle_glow.tick(_time, 1.0)


## A small halo round each candle flame; the flame itself is part of the model.
func _add_candle_glow() -> void:
	var halos: Array[Dictionary] = []
	for i in _candle_lights.size():
		var at := _candle_lights[i].position
		at.y = 0.8 + WICK
		var half := Vector2(0.03, 0.05)
		halos.append(LampGlow.lamp(at, CANDLE_LIGHT, half, i + 1, false, false, CANDLE_HALO))
	_candle_glow = LampGlow.create(halos)
	_candle_glow.visibility_range_end = GLOW_SEEN
	add_child(_candle_glow)


## The creature the table talks about now; empty when all are back.
func next_hunt() -> String:
	for id: String in _data["order"]:
		if GameSession.bestiary.state_of(StringName(id)) < Bestiary.State.CATALOGUED:
			return id
	return ""


## Eats: writes the three clues in the notebook and lets the three talk.
func sit() -> DialogueBalloon:
	var id := next_hunt()
	for note: String in _data["meals"].get(id, []):
		GameSession.bestiary.add_note(StringName(note))
	return HearthTalk.open(self, "table_" + (id if id != "" else "done"))


## Sits down whoever will talk about the next hunt.
func _seat_diners() -> void:
	var id := next_hunt()
	if id == _seated_for:
		return
	_seated_for = id
	for old: Node in _diners.get_children():
		_diners.remove_child(old)
		old.queue_free()
	var who: Array = _data["diners"][id]
	for i in who.size():
		var villager := Villager.create(StringName(who[i]), &"Sitting_Idle")
		_diners.add_child(villager)
		var seat: Vector3 = SEATS[i]
		villager.sit(to_global(seat), global_basis * Vector3(0.0, 0.0, -signf(seat.z)))


## The long table and its two benches of the village furniture, solid to walk into.
func _build_table() -> void:
	for piece: Array in [
		["long_table", Vector3.ZERO],
	]:
		var model := (load(FURNITURE % piece[0]) as PackedScene).instantiate() as Node3D
		model.position = piece[1]
		InteriorRoom.dress(model)
		add_child(model)
	for side: float in [-1.0, 1.0]:
		var lamp := LanternPost.new()
		lamp.position = Vector3(side * 1.85, 0.0, 0.0)
		lamp.rotation.y = -side * PI / 2.0
		add_child(lamp)
	var candle_scene := load(CANDLE) as PackedScene
	for x: float in [-0.55, 0.6]:
		var candle := candle_scene.instantiate() as Node3D
		candle.position = Vector3(x, 0.8, 0.05)
		InteriorRoom.dress(candle)
		add_child(candle)
		var flame := OmniLight3D.new()
		flame.position = Vector3(x, 1.1, 0.05)
		flame.light_color = CANDLE_LIGHT
		flame.light_energy = CANDLE_ENERGY
		flame.omni_range = 2.5
		add_child(flame)
		_candle_lights.append(flame)
	_add_candle_glow()
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2.4, 0.8, 1.0)
	shape.shape = box
	shape.position.y = 0.4
	body.add_child(shape)
	add_child(body)
