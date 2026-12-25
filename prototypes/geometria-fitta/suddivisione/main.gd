## PROTOTYPE - NOT FOR PRODUCTION
## The things in a row, a camera that comes and goes. Keys: 1 refined, 2 source, W wireframe,
## M geomorph, space stops the camera.
extends Node3D

const MODELS := ["secchio", "sassi", "giara_LOD1"]
const FAR := 9.0
const NEAR := 1.2
const SPEED := 0.35

var _refiner := SurfaceRefiner.new()
var _camera := Camera3D.new()
var _label := Label.new()
var _time := 0.0
var _stopped := false


func _ready() -> void:
	RenderingServer.set_debug_generate_wireframes(true)
	var stage := Stage.new()
	add_child(stage)
	_camera.fov = 50.0
	add_child(_camera)
	add_child(_label)
	add_child(_refiner)
	_refiner.environment = stage.environment
	var things := Stage.things(MODELS)
	var x := -0.55 * (things.size() - 1)
	for thing in things:
		var refusal := _refiner.refine(stage.put(thing, Vector3(x, 0, 0)))
		if refusal != "":
			push_warning("%s: %s" % [thing.name, refusal])
		x += 1.1


func _process(delta: float) -> void:
	if not _stopped:
		_time += delta * SPEED
	var gap := lerpf(NEAR, FAR, cos(_time) * 0.5 + 0.5)
	_camera.look_at_from_position(Vector3(sin(_time * 0.7) * 0.8, 0.9, gap), Vector3(0, 0.4, 0))
	_label.text = "%.1f m" % gap


func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not key.pressed or key.echo:
		return
	match key.keycode:
		KEY_1, KEY_2:
			_refiner.tolerance_px = 0.35 if key.keycode == KEY_1 else 1e6
		KEY_M:
			_refiner.morph = not _refiner.morph
		KEY_W:
			var now := get_viewport().debug_draw == Viewport.DEBUG_DRAW_WIREFRAME
			get_viewport().debug_draw = (
				Viewport.DEBUG_DRAW_DISABLED if now else Viewport.DEBUG_DRAW_WIREFRAME
			)
		KEY_SPACE:
			_stopped = not _stopped
