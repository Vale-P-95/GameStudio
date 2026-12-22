## A painted sheet that holds its children. The nine-patch is drawn scaled
## down, so torn edges stay sharp when the window is stretched.
class_name PaperPanel
extends MarginContainer

## Which sheet of UiKit.PAPERS to draw.
@export var kind: StringName = &"sheet"
## Padding around the content, in measures of the plan (1080p).
@export var padding := Vector2(64, 48)

var _box: StyleBoxTexture
var _scale := 1.0


func _init(sheet: StringName = &"sheet", inner := Vector2(64, 48)) -> void:
	kind = sheet
	padding = inner


func _ready() -> void:
	_box = UiKit.paper_box(kind)
	_scale = UiKit.px(UiKit.PAPERS[kind][2]) / UiKit.paper_shrink(kind)
	for side: String in ["left", "right"]:
		add_theme_constant_override("margin_" + side, roundi(UiKit.px(padding.x)))
	for side: String in ["top", "bottom"]:
		add_theme_constant_override("margin_" + side, roundi(UiKit.px(padding.y)))
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(_scale, _scale))
	draw_style_box(_box, Rect2(Vector2.ZERO, size / _scale))
