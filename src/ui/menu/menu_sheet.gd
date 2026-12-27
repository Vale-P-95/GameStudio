## A menu page over the painting or the frozen game: the base of the main and
## pause menus, the options and the other lists. Words on a wash of ink, in a
## column at the left.
class_name MenuSheet
extends RefCounted

const REVEAL_TIME := 0.22
## Left margin and top margin of the column, at 1080p.
const MARGIN := Vector2(120, 80)


## Builds the page inside `parent` and returns the column to fill. A clear
## `shade` leaves the right of the screen open on the painting.
static func build(parent: Node, shade: Color, title: String, width: float) -> VBoxContainer:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.theme = MenuStyle.build_theme()
	parent.add_child(root)
	if shade.a == 0.0:
		root.add_child(MenuStyle.wash(0.84, 0.5, 0.0))
	else:
		root.add_child(MenuStyle.wash(0.94, 0.86, 0.55))
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side: String in ["left", "right"]:
		margin.add_theme_constant_override("margin_" + side, roundi(UiKit.px(MARGIN.x)))
	for side: String in ["top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, roundi(UiKit.px(MARGIN.y)))
	root.add_child(margin)
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = UiKit.px(width)
	column.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	column.add_theme_constant_override("separation", roundi(UiKit.px(10)))
	margin.add_child(column)
	if title != "":
		var heading := MenuStyle.label(title, 76, MenuStyle.CREAM, MenuStyle.title_font())
		column.add_child(heading)
		column.add_child(spacer(18))
	return column


## A gap of `height` (1080p).
static func spacer(height: float) -> Control:
	var gap := Control.new()
	gap.custom_minimum_size.y = UiKit.px(height)
	return gap


## A page coming up: fades in and, unless camera motion is reduced, slides a
## little from the left. `column` is what build() returned.
static func reveal(column: Control) -> void:
	var root := column.get_parent().get_parent() as Control
	var tween := root.create_tween().set_parallel()
	root.modulate.a = 0.0
	tween.tween_property(root, "modulate:a", 1.0, REVEAL_TIME)
	if GameSession.accessibility.reduce_camera_motion:
		return
	column.offset_transform_enabled = true
	column.offset_transform_position = Vector2(-UiKit.px(32), 0.0)
	var slide := tween.tween_property(
		column, "offset_transform_position", Vector2.ZERO, REVEAL_TIME
	)
	slide.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## A choice of the column, with the menu sound.
static func button(column: Container, text: String, action: Callable) -> Button:
	var node := Button.new()
	node.text = text
	node.alignment = HORIZONTAL_ALIGNMENT_LEFT
	node.add_theme_font_size_override("font_size", roundi(UiKit.px(38)))
	if action.is_valid():
		node.pressed.connect(action)
	UiSounds.click(node)
	column.add_child(node)
	return node


## A setting: its name at the left, its value at the right, the whole line
## chosen at once. The button's text is the value.
static func row(column: Container, name_key: String, action: Callable) -> Button:
	var node := button(column, "", action)
	node.alignment = HORIZONTAL_ALIGNMENT_RIGHT
	node.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
	node.custom_minimum_size.y = UiKit.px(56)
	var label := MenuStyle.label(name_key, 32)
	label.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	label.offset_left = UiKit.px(22)
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	node.add_child(label)
	return node


## A setting with a slider, lit as a whole while the slider is chosen.
static func slider_row(
	column: Container, name_key: String, limits: Vector3, value: float, changed: Callable
) -> HSlider:
	var frame := PanelContainer.new()
	var clear := MenuStyle.focus_box()
	clear.bg_color.a = 0.0
	clear.border_color.a = 0.0
	frame.add_theme_stylebox_override("panel", clear)
	frame.custom_minimum_size.y = UiKit.px(56)
	column.add_child(frame)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", roundi(UiKit.px(24)))
	frame.add_child(line)
	var label := MenuStyle.label(name_key, 32)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(label)
	var slider := HSlider.new()
	slider.min_value = limits.x
	slider.max_value = limits.y
	slider.step = limits.z
	slider.value = value
	slider.custom_minimum_size = Vector2(UiKit.px(360), UiKit.px(44))
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(slider)
	var percent := MenuStyle.label(percent_text(value), 30, MenuStyle.CREAM_SOFT)
	percent.custom_minimum_size.x = UiKit.px(100)
	percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	line.add_child(percent)
	slider.focus_entered.connect(
		func() -> void: frame.add_theme_stylebox_override("panel", MenuStyle.focus_box())
	)
	slider.focus_exited.connect(func() -> void: frame.add_theme_stylebox_override("panel", clear))
	slider.value_changed.connect(
		func(new_value: float) -> void:
			changed.call(new_value)
			percent.text = percent_text(new_value)
	)
	return slider


static func percent_text(value: float) -> String:
	return "%d%%" % roundi(value * 100.0)


static func on_off(on: bool) -> String:
	return "UI.GRAPHICS.ON" if on else "UI.GRAPHICS.OFF"


## A heading inside a page.
static func section(column: Container, key: String) -> void:
	column.add_child(spacer(14))
	column.add_child(MenuStyle.label(key, 30, MenuStyle.GOLD, MenuStyle.strong_font()))
	column.add_child(HSeparator.new())
