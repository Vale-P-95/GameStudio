## A wash of ink that spreads over the screen, hides a jump and draws back
## (I-158). Plays while the game runs; one sweep at a time.
class_name InkVeil
extends CanvasLayer

const SHADER := preload("res://src/ui/hud/ink_veil.gdshader")

@export var cover_time := 0.45
@export var reveal_time := 0.65

var _sheet: ColorRect
var _busy := false


func _ready() -> void:
	layer = 15
	_sheet = ColorRect.new()
	_sheet.set_anchors_preset(Control.PRESET_FULL_RECT)
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ink := ShaderMaterial.new()
	ink.shader = SHADER
	ink.set_shader_parameter("ink", UiPalette.LIVING_INK)
	_sheet.material = ink
	_sheet.visible = false
	add_child(_sheet)


## True from the first drop to the last.
func is_busy() -> bool:
	return _busy


## Covers the screen, calls `covered`, then uncovers it when the place is all there. Ignored while
## busy.
func sweep(covered: Callable) -> void:
	if _busy:
		return
	_busy = true
	_sheet.visible = true
	var tween := create_tween()
	tween.tween_method(_set_cover, 0.0, 1.0, cover_time).set_ease(Tween.EASE_IN).set_trans(
		Tween.TRANS_SINE
	)
	tween.tween_callback(covered)
	tween.tween_interval(0.12)
	await tween.finished
	await PaintWarmup.over(get_tree().current_scene)
	tween = create_tween()
	tween.tween_method(_set_cover, 1.0, 0.0, reveal_time).set_ease(Tween.EASE_OUT).set_trans(
		Tween.TRANS_SINE
	)
	tween.tween_callback(_finish)


func _set_cover(value: float) -> void:
	(_sheet.material as ShaderMaterial).set_shader_parameter("cover", value)


func _finish() -> void:
	_sheet.visible = false
	_busy = false
