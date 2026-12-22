## Wren's own sounds: steps, moves, combat, quick tools and the quill.
##
## Child of Player. It only reads the player's state, so the movement and
## combat code does not know about sound.
class_name PlayerSounds
extends Node

const DIR := "res://audio/wren/%s_%02d.wav"
const TAKES := {
	&"wren_step_grass": 1,
	&"wren_step_wood": 2,
	&"wren_step_stone": 2,
	&"wren_step_mud": 2,
	&"wren_step_water": 3,
	&"wren_swim_stroke": 3,
	&"wren_dodge": 1,
	&"wren_swing_light": 1,
	&"wren_swing_heavy": 2,
	&"wren_jump_land": 2,
	&"wren_sling_shot": 1,
	&"wren_hit_weak_spot": 2,
	&"wren_parry": 2,
	&"wren_guard_block": 1,
	&"wren_hurt": 2,
	&"wren_quill_write": 2,
	&"wren_bandage": 2,
	&"wren_smoke_pot": 2,
	&"wren_eat_cucumber": 1,
	&"wren_bait_drop": 2,
	&"wren_quill_line": 1,
	&"wren_catalogue_start": 1,
	&"wren_catalogue_break": 2,
	&"wren_catalogue_seal": 2,
	&"wren_page_tear": 1,
	&"wren_sling_stretch": 2,
	&"wren_climb_grab": 2,
	&"ui_error": 2,
}
## Water this deep over Wren's feet sounds like a swimming stroke.
const SWIM_DEPTH := 0.9
## Words in the name of a floor (or in its "floor" meta) that say what it is made
## of. Wood is read first, so "stairs_wood" is wood and "stairs_stone" is stone.
const WOOD_WORDS: Array[String] = [
	"plank",
	"log",
	"wood",
	"bridge",
	"pier",
	"walkway",
	"catwalk",
	"deck",
	"boardwalk",
	"platform",
	"stump",
	"house",
	"balcony",
	"barn",
	"gallery",
]
const STONE_WORDS: Array[String] = [
	"pillar",
	"rock",
	"stone",
	"stair",
	"retain",
	"wall",
	"portico",
	"arch",
	"paving",
	"boulder",
	"keep",
	"gate",
	"well",
	"threshing",
]
## Metres walked between two footsteps.
const STRIDE := 1.6
const SPRINT_STRIDE := 2.2
## Falls shorter than this make no landing sound.
const MIN_LANDING_SPEED := 4.0

var _streams: Dictionary[StringName, AudioStreamRandomizer] = {}
var _feet: AudioStreamPlayer
var _body: AudioStreamPlayer
var _page: AudioStreamPlayer
var _formula_target: Node3D
var _walked := 0.0
var _last_state := Player.State.MOVE
var _last_attack: AttackData
var _sling_fired := false
var _fall_speed := 0.0
var _counter_left := 0.0

@onready var player := get_parent() as Player


func _ready() -> void:
	_feet = _make_player()
	_body = _make_player()
	_page = _make_player()
	for sound: StringName in TAKES:
		var takes := AudioStreamRandomizer.new()
		takes.random_pitch = 1.04
		for i in TAKES[sound]:
			takes.add_stream(-1, load(DIR % [sound, i + 1]))
		_streams[sound] = takes
	# The parent fills its nodes only when it is ready, after its children.
	player.ready.connect(_listen, CONNECT_ONE_SHOT)


func _physics_process(delta: float) -> void:
	_watch_actions()
	_watch_feet(delta)


func _listen() -> void:
	player.health.damaged.connect(_on_damaged)
	player.hitbox.hit_confirmed.connect(_on_hit_confirmed)
	player.tool_used.connect(_on_tool_used)


## Which step sound a floor gives, from what is said of the body under Wren.
static func step_for(floor_name: String, wading: bool) -> StringName:
	if wading:
		return &"wren_step_water"
	var said := floor_name.to_lower()
	for word in WOOD_WORDS:
		if said.contains(word):
			return &"wren_step_wood"
	for word in STONE_WORDS:
		if said.contains(word):
			return &"wren_step_stone"
	if said.contains("mud"):
		return &"wren_step_mud"
	return &"wren_step_grass"


func _watch_actions() -> void:
	var state := player.state
	var entered := state != _last_state
	var attack: AttackData = player.get(&"_attack")
	if entered and (state == Player.State.DODGE or state == Player.State.ROLL):
		_play(_body, &"wren_dodge")
	elif state == Player.State.ATTACK and (entered or attack != _last_attack):
		var heavy: bool = (
			attack == player.get(&"_heavy_attack") or attack == player.get(&"_heavy_followup")
		)
		_play(_body, &"wren_swing_heavy" if heavy else &"wren_swing_light")
	_watch_formula(state, entered)
	if entered and state == Player.State.AIM:
		_play(_body, &"wren_sling_stretch")
	elif entered and (state == Player.State.CLIMB or state == Player.State.LEDGE):
		_play(_body, &"wren_climb_grab")
	elif entered and state == Player.State.TOOL:
		if player.belt.tool_at(player.tools.slot).id == &"bandage":
			_play(_body, &"wren_bandage")
	var counter: float = player.get(&"_counter_left")
	if counter > _counter_left and state == Player.State.BLOCK:
		_play(_body, &"wren_parry")
	_counter_left = counter
	for i in 4:
		var action := "tool_%d" % (i + 1)
		if state == Player.State.MOVE and Input.is_action_just_pressed(action):
			if not player.belt.can_use(i):
				_play(_body, &"ui_error")
	var fired: bool = player.get(&"_sling_fired")
	if fired and not _sling_fired:
		_play(_body, &"wren_sling_shot")
	_sling_fired = fired
	_last_state = state
	_last_attack = attack


## The quill starts with the formula; the page seals it or it breaks off.
func _watch_formula(state: Player.State, entered: bool) -> void:
	if state == Player.State.FORMULA:
		_formula_target = player.get(&"_formula_target")
		if entered:
			_play(_body, &"wren_quill_write")
			_play(_page, &"wren_catalogue_start")
	elif entered and _last_state == Player.State.FORMULA:
		var broken: bool = (
			is_instance_valid(_formula_target) and _formula_target.call("can_be_catalogued")
		)
		_play(_page, &"wren_catalogue_break" if broken else &"wren_catalogue_seal")


func _watch_feet(delta: float) -> void:
	if not player.is_on_floor():
		_fall_speed = maxf(_fall_speed, -player.velocity.y)
		return
	if _fall_speed >= MIN_LANDING_SPEED:
		_play(_feet, &"wren_jump_land")
		_walked = 0.0
	_fall_speed = 0.0
	if player.state != Player.State.MOVE:
		return
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	if speed < 0.5:
		_walked = 0.0
		return
	_walked += speed * delta
	var stride := SPRINT_STRIDE if speed > player.stats.walk_speed + 0.5 else STRIDE
	if _walked >= stride:
		_walked -= stride
		var wading := not is_nan(player.water_surface_y) or player.environment_speed_scale < 1.0
		if wading and player.water_surface_y - player.global_position.y > SWIM_DEPTH:
			_play(_feet, &"wren_swim_stroke")
		else:
			_play(_feet, _step(wading))


func _on_damaged(info: DamageInfo) -> void:
	_play(_body, &"wren_guard_block" if info.blocked else &"wren_hurt")


func _on_hit_confirmed(info: DamageInfo) -> void:
	if info.weak_point:
		_play(_body, &"wren_hit_weak_spot")


func _on_tool_used(_slot: int, tool_data: QuickToolData) -> void:
	if tool_data.id == &"bait":
		_play(_body, &"wren_bait_drop")
	elif tool_data.id == &"smoke":
		_play(_body, &"wren_smoke_pot")
	elif tool_data.id == &"cucumber":
		_play(_body, &"wren_eat_cucumber")


## The step under Wren: the body she stands on, or else the ground of the land.
func _step(wading: bool) -> StringName:
	var step := step_for(_floor_name(), wading)
	var land := player.get_parent()
	if step == &"wren_step_grass" and land != null and land.has_method(&"ground_floor"):
		step = step_for(land.call(&"ground_floor", player.global_position), false)
	return step


## What the body under Wren says it is: its "floor" meta, or that of a parent,
## or else its own name.
func _floor_name() -> String:
	for i in player.get_slide_collision_count():
		var hit := player.get_slide_collision(i)
		var body := hit.get_collider() as Node
		if hit.get_normal().y > 0.6 and body != null:
			return floor_of(body)
	return ""


static func floor_of(body: Node) -> String:
	var node := body
	for level in 3:
		if node == null:
			break
		if node.has_meta(&"floor"):
			return String(node.get_meta(&"floor"))
		node = node.get_parent()
	return String(body.name)


func _play(out: AudioStreamPlayer, sound: StringName) -> void:
	out.stream = _streams[sound]
	out.play()


func _make_player() -> AudioStreamPlayer:
	var out := AudioStreamPlayer.new()
	out.bus = &"SFX"
	add_child(out)
	return out
