## What Wren's body sounds like when the Ink runs low.
##
## Under `breath_below` a breath now and then, never continuous. Under
## `heart_below` the heartbeat too, and the world muffles once on the way in.
## Healing fades the heartbeat out. Everything plays on the SFX bus, so the
## effects slider turns it down; its peaks stay under the creatures' tells.
class_name LowHealthSounds
extends Node

const DIR := "res://audio/wren/wren_%s_%02d.wav"
const SILENT_DB := -40.0

## Share of full health under which the breath is heard.
@export var breath_below := 0.5
## Share of full health under which the heart is heard.
@export var heart_below := 0.25
@export var breath_pause_min := 6.0
@export var breath_pause_max := 10.0
@export var beat_period := 1.3
## Seconds the heartbeat takes to come and go.
@export var fade_time := 2.0

var breath: AudioStreamPlayer
var heart: AudioStreamPlayer
var muffle: AudioStreamPlayer

var _breath_left := 0.0
var _beat_left := 0.0
var _critical := false

@onready var player := get_parent() as Player


func _ready() -> void:
	breath = _make_player("breath_low", 2)
	heart = _make_player("heartbeat", 2)
	muffle = _make_player("muffle", 1)
	heart.volume_db = SILENT_DB


func _physics_process(delta: float) -> void:
	var share := player.health.current / player.health.max_health
	var alive := share > 0.0
	var critical := alive and share < heart_below
	if critical and not _critical:
		muffle.play()
		_beat_left = 0.0
	_critical = critical
	_beat(critical, delta)
	_breathe(alive and share < breath_below, delta)


func _beat(critical: bool, delta: float) -> void:
	var target := 0.0 if critical else SILENT_DB
	heart.volume_db = move_toward(heart.volume_db, target, -SILENT_DB / fade_time * delta)
	if heart.volume_db <= SILENT_DB:
		return
	_beat_left -= delta
	if _beat_left <= 0.0:
		_beat_left = beat_period
		heart.play()


func _breathe(low: bool, delta: float) -> void:
	if not low:
		_breath_left = 1.0
		return
	_breath_left -= delta
	if _breath_left <= 0.0:
		_breath_left = randf_range(breath_pause_min, breath_pause_max)
		breath.play()


func _make_player(sound: String, takes: int) -> AudioStreamPlayer:
	var stream := AudioStreamRandomizer.new()
	for i in takes:
		stream.add_stream(-1, load(DIR % [sound, i + 1]))
	var out := AudioStreamPlayer.new()
	out.stream = stream
	out.bus = &"SFX"
	add_child(out)
	return out
