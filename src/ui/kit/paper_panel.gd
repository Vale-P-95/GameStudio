## A painted sheet that holds its children. The nine-patch is drawn scaled
## down, so torn edges stay sharp when the window is stretched.
class_name PaperPanel
extends MarginContainer

## Which sheet of UiKit.PAPERS to draw.
@export var kind: StringName = &"sheet"
## Padding around the content, in measures of the plan (1080p).
@export var padding := Vector2(64, 48)

## Drop shadow that lifts the sheet off the scene behind it.
var shadow := true

var _box: StyleBoxTexture
var _shade: StyleBoxTexture
var _scale := 1.0


func _init(sheet: StringName = &"sheet", inner := Vector2(64, 48)) -> void:
	kind = sheet
	padding = inner


func _ready() -> void:
	_box = UiKit.paper_box(kind)
	_shade = _box.duplicate()
	_shade.modulate_color = Color(0.05, 0.03, 0.02, 0.38)
	_scale = UiKit.px(UiKit.PAPERS[kind][2]) / UiKit.paper_shrink(kind)
	for side: String in ["left", "right"]:
		add_theme_constant_override("margin_" + side, roundi(UiKit.px(padding.x)))
	for side: String in ["top", "bottom"]:
		add_theme_constant_override("margin_" + side, roundi(UiKit.px(padding.y)))
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _draw() -> void:
	# A sheet shorter than its painting shrinks whole: squeezing only the middle
	# of the nine-patch leaves a visible join across the paper.
	var fit := _scale
	if kind == &"sheet":
		fit = minf(_scale, size.y / _box.texture.get_height())
	var area := Rect2(Vector2.ZERO, size / fit)
	# Past the painting's size the tiles show their joins: stretch instead.
	for box: StyleBoxTexture in [_box, _shade]:
		box.axis_stretch_horizontal = _axis(area.size.x, box.texture.get_width())
		box.axis_stretch_vertical = _axis(area.size.y, box.texture.get_height())
	if shadow:
		draw_set_transform(Vector2(UiKit.px(8), UiKit.px(12)), 0.0, Vector2(fit, fit))
		draw_style_box(_shade, area)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(fit, fit))
	draw_style_box(_box, area)


static func _axis(length: float, painted: int) -> StyleBoxTexture.AxisStretchMode:
	if length > painted:
		return StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	return StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
