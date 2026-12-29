## The ox horn of the lookout: whoever stands at its mouthpiece blows one long blast over the
## harbour, and cannot blow again until the cliffs have finished answering. The node sits at the
## bell of the horn, where the sound comes from.
class_name AlarmHorn
extends Node3D

signal blown

const BLAST := preload("res://audio/sfx/sfx_narrows_alarm_horn_01.wav")
const PROMPT := "UI.HUD.BLOW_HORN"

## Where she stands to blow, from the bell of the horn (m), and how near she has to be.
@export var stand := Vector3(0.75, -0.3, -0.75)
@export var reach := 0.9
## Loudness of the blast (dB), and the distance (m) at which it is still as loud as recorded.
@export var level := 2.0
@export var carries := 22.0

var _voice: AudioStreamPlayer3D
var _station: Station


func _ready() -> void:
	_voice = AudioStreamPlayer3D.new()
	_voice.stream = BLAST
	_voice.bus = &"SFX"
	_voice.volume_db = level
	_voice.unit_size = carries
	add_child(_voice)
	_station = Station.create(PROMPT, reach)
	_station.position = stand
	_station.used.connect(func(_player: Node3D) -> void: blow())
	add_child(_station)


## One blast. False while the last one is still heard.
func blow() -> bool:
	if _voice.playing:
		return false
	_voice.play()
	blown.emit()
	return true
