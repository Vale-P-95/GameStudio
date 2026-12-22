## A sound that lives at one place of a land: a loop (a fire) or a detail heard
## now and then (a far saw, a creaking cedar). Plays on the Ambience bus.
class_name LandSpot
extends AudioStreamPlayer3D

## Seconds of rest between two plays, picked at random in this range. Both at
## zero means the stream loops without rest.
@export var pause_min := 0.0
@export var pause_max := 0.0

var _wait := 0.0


func _ready() -> void:
	bus = &"Ambience"
	if pause_max > 0.0:
		_wait = randf_range(pause_min, pause_max)
		return
	set_process(false)
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true
	if stream != null:
		# A random start keeps twin loops from sounding as one.
		play(randf() * stream.get_length())


func _process(delta: float) -> void:
	if playing:
		return
	_wait -= delta
	if _wait <= 0.0:
		_wait = randf_range(pause_min, pause_max)
		play()
