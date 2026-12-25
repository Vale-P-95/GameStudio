## What the people of a village say in passing: one short everyday line at a time, on a slip
## over the head of who speaks. Nothing stops for it and nothing is lost by missing it.
class_name VillageBarks
extends CanvasLayer

## Farthest Wren hears somebody (m).
const HEARD := 6.5
## Seconds a line stays: a start, and more for each letter.
const LEAST := 1.8
const PER_LETTER := 0.045
## Seconds of silence after a line, for everybody and for who spoke.
const PAUSE := 9.0
const PAUSE_SAME := 45.0
const FADE := 0.25
## Over the head (m).
const OVER := 0.32

var _slip := PromptSlip.new(26.0)
var _speaker: VillagerRoutine
var _left := 0.0
var _silence := 3.0
var _rested: Dictionary[VillagerRoutine, float] = {}
var _next: Dictionary[VillagerRoutine, int] = {}


func _init() -> void:
	name = "Barks"
	layer = 4


func _ready() -> void:
	_slip.visible = false
	_slip.modulate.a = 0.0
	add_child(_slip)


## Call it at every frame with those who are awake.
func advance(delta: float, near: Array[VillagerRoutine], wren: Node3D) -> void:
	for routine in _rested:
		_rested[routine] -= delta
	if _speaker != null:
		_left -= delta
		var gone := wren == null or not _hears(wren, _speaker, HEARD * 1.4)
		if _left <= 0.0 or gone:
			_speaker = null
			_silence = PAUSE
	else:
		_silence -= delta
		if _silence <= 0.0 and wren != null:
			_pick(near, wren)
	_show(delta)


## The line on screen now; empty when nobody speaks.
func spoken() -> String:
	return _slip.label.text if _speaker != null else ""


func _pick(near: Array[VillagerRoutine], wren: Node3D) -> void:
	for routine in near:
		if _rested.get(routine, 0.0) > 0.0 or routine.at_home or not _hears(wren, routine, HEARD):
			continue
		var lines := routine.lines()
		if lines.is_empty():
			continue
		var number: int = _next.get(routine, 0)
		_next[routine] = number + 1
		_speaker = routine
		_rested[routine] = PAUSE_SAME
		_slip.write(tr(lines[number % lines.size()]))
		_left = LEAST + PER_LETTER * _slip.label.text.length()
		return


static func _hears(wren: Node3D, routine: VillagerRoutine, reach: float) -> bool:
	return wren.global_position.distance_to(routine.villager.global_position) < reach


func _show(delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	var on := _speaker != null and camera != null and _speaker.is_visible_in_tree()
	if on:
		var head := _speaker.villager.head_top() + Vector3.UP * OVER
		on = not camera.is_position_behind(head)
		if on:
			_slip.position = camera.unproject_position(head) - _slip.size * Vector2(0.5, 1.0)
	_slip.modulate.a = move_toward(_slip.modulate.a, 1.0 if on else 0.0, delta / FADE)
	_slip.visible = _slip.modulate.a > 0.0
