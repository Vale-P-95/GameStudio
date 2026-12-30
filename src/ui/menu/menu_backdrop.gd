## The painting behind the main menu (the approved harbour of The Narrows), drifting very
## slowly, with a shadow on the side where the page lies.
class_name MenuBackdrop
extends Control

const PICTURE := "res://assets/ui/menu/backdrop.jpg"
const DRIFT_TIME := 26.0
const DRIFT_SCALE := 1.07


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	var picture := TextureRect.new()
	picture.texture = load(PICTURE)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(picture)
	add_child(_shadow())
	if GameSession.accessibility.reduce_camera_motion:
		return
	picture.resized.connect(func() -> void: picture.pivot_offset = picture.size * Vector2(0.6, 0.4))
	var drift := picture.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
	drift.tween_property(picture, "scale", Vector2.ONE * DRIFT_SCALE, DRIFT_TIME)
	drift.tween_property(picture, "scale", Vector2.ONE, DRIFT_TIME)


## Dark on the left, clear from the middle on.
static func _shadow() -> TextureRect:
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.05, 0.03, 0.02, 0.72))
	ramp.set_color(1, Color(0.05, 0.03, 0.02, 0.0))
	ramp.add_point(0.32, Color(0.05, 0.03, 0.02, 0.45))
	var painted := GradientTexture2D.new()
	painted.gradient = ramp
	painted.fill_to = Vector2(0.65, 0.0)
	var shade := TextureRect.new()
	shade.texture = painted
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return shade
