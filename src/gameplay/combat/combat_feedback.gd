## Hit-stop and camera shake, driven by `Events.feedback_requested`.
##
## Put one in each level, with `camera` set to the active Camera3D. Shake
## uses trauma (Squirrel Eiserloh's model): offset = max * trauma^2 * noise,
## and trauma decays linearly. It moves `h_offset`/`v_offset`, which
## Phantom Camera does not touch.
class_name CombatFeedback
extends Node

@export var camera: Camera3D
@export var max_offset: float = 0.25
@export var trauma_decay: float = 1.6
## Time scale while hit-stop is active.
@export var hitstop_scale: float = 0.05
@export var enable_hitstop := true

var trauma := 0.0
var _noise := FastNoiseLite.new()
var _time := 0.0
var _hitstop_timer: SceneTreeTimer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_noise.frequency = 2.0
	Events.feedback_requested.connect(_on_feedback_requested)


func _process(delta: float) -> void:
	_time += delta
	trauma = maxf(trauma - trauma_decay * delta, 0.0)
	if camera == null:
		return
	var amount := max_offset * trauma * trauma
	camera.h_offset = amount * _noise.get_noise_2d(_time * 60.0, 0.0)
	camera.v_offset = amount * _noise.get_noise_2d(0.0, _time * 60.0)


## Adds camera trauma, clamped to 1.
func add_trauma(value: float) -> void:
	trauma = minf(trauma + value, 1.0)


## Freezes the game for `seconds` of real time.
func hitstop(seconds: float) -> void:
	if not enable_hitstop or seconds <= 0.0:
		return
	Engine.time_scale = hitstop_scale
	_hitstop_timer = get_tree().create_timer(seconds, true, false, true)
	_hitstop_timer.timeout.connect(_end_hitstop.bind(_hitstop_timer))


func _end_hitstop(timer: SceneTreeTimer) -> void:
	# Only the latest hit-stop restores time, so overlapping hits extend it.
	if timer == _hitstop_timer:
		Engine.time_scale = 1.0


func _on_feedback_requested(value: float, seconds: float) -> void:
	add_trauma(value)
	hitstop(seconds)
