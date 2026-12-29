## The place of rest of the harbour, by the fire of the inn: she sits a while, gets up whole and
## with her kit full, the plants she picked have grown back and the light has moved on. Resting is
## also the save (PlayKit listens to `rested` of the level).
class_name HarbourRest
extends Node3D

## Name of the place in the save.
const PLACE := "narrows_inn"
## How near she must stand (m), and how much higher or lower.
const REACH := 1.7
const RISE := 1.0
## Seconds of dark while she rests.
const DARK := 1.4

## Where she stands to rest: between the benches and the hearth.
@export var spot := Vector3(22.35, 23.0, -59.35)

var _level: NarrowsPorto
var _prompt := PromptSlip.new()
var _resting := false


func set_up(level: NarrowsPorto) -> void:
	_level = level


func _ready() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	_prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.offset_top = -196.0
	_prompt.offset_bottom = -150.0
	_prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompt.hide()
	layer.add_child(_prompt)


func _process(_delta: float) -> void:
	var text := ""
	if can_rest():
		text = tr("UI.HUD.REST_PROMPT").format({"key": HintData.key_label(&"interact")})
	if text != _prompt.label.text or _prompt.visible != (text != ""):
		_prompt.write(text)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"interact") and can_rest():
		get_viewport().set_input_as_handled()
		_sit_a_while()


func can_rest() -> bool:
	if _resting or _level == null or _level.player == null:
		return false
	var wren := _level.player
	var off := wren.global_position - spot
	return (
		wren.state == Player.State.MOVE
		and Vector2(off.x, off.z).length() < REACH
		and absf(off.y) < RISE
	)


## What the rest gives, at once.
func rest() -> void:
	var wren := _level.player
	wren.health.reset()
	wren.belt.refill()
	for garden: Gathering in _level.find_children("*", "Gathering", true, false):
		garden.regrow()
	_level.next_light()
	_level.rested.emit(PLACE, _level.current_preset)


func _sit_a_while() -> void:
	_resting = true
	var wren := _level.player
	wren.input.move = Vector2.ZERO
	wren.velocity = Vector3.ZERO
	wren.read_device_input = false
	var fade := ScreenFade.cover(get_tree())
	rest()
	await get_tree().create_timer(DARK).timeout
	fade.lift()
	wren.read_device_input = true
	_resting = false
