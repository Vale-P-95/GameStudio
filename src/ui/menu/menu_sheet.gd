## A full-screen sheet of the notebook with a column of choices: the base of
## the main menu, the pause menu and the graphics screen.
class_name MenuSheet
extends RefCounted

const REVEAL_TIME := 0.22


## Builds the sheet inside `parent` and returns the column to fill.
static func build(parent: Node, shade: Color, title: String, width: float) -> VBoxContainer:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.theme = UiKit.build_theme()
	parent.add_child(root)
	var back := ColorRect.new()
	back.color = shade
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(back)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(centre)
	var page := PaperPanel.new(&"page", Vector2(110, 70))
	centre.add_child(page)
	var column := VBoxContainer.new()
	column.custom_minimum_size.x = UiKit.px(width)
	column.add_theme_constant_override("separation", roundi(UiKit.px(10)))
	page.add_child(column)
	var heading := UiKit.label(title, 52, UiKit.title_font())
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(heading)
	return column


## A sheet coming up: fades in and, unless camera motion is reduced, rises a
## little. `column` is what build() returned.
static func reveal(column: Control) -> void:
	var page := column.get_parent() as Control
	var root := page.get_parent().get_parent() as Control
	var tween := root.create_tween().set_parallel()
	root.modulate.a = 0.0
	tween.tween_property(root, "modulate:a", 1.0, REVEAL_TIME)
	if GameSession.accessibility.reduce_camera_motion:
		return
	page.offset_transform_enabled = true
	page.offset_transform_position = Vector2(0.0, UiKit.px(28))
	var rise := tween.tween_property(page, "offset_transform_position", Vector2.ZERO, REVEAL_TIME)
	rise.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## A choice of the column, with the menu sound.
static func button(column: Container, text: String, action: Callable) -> Button:
	var node := Button.new()
	node.text = text
	node.add_theme_font_size_override("font_size", roundi(UiKit.px(34)))
	if action.is_valid():
		node.pressed.connect(action)
	UiSounds.click(node)
	column.add_child(node)
	return node
