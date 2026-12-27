## The common shape of an options screen: title, tabs when opened as a hub,
## a scrolling body of settings and a way back.
class_name OptionsPage
extends RefCounted

const WIDTH := 1240.0


## Builds the page on `screen` and returns the body to fill. `hub` is null
## when the screen is opened alone (from the book).
static func build(
	screen: CanvasLayer, tab: StringName, title: String, hub: OptionsHub
) -> VBoxContainer:
	var heading := "UI.OPTIONS.TITLE" if hub != null else title
	var column := MenuSheet.build(screen, Color(0, 0, 0, 0.9), heading, WIDTH)
	if hub != null:
		_tabs(column, tab, hub)
	var scroll := ScrollContainer.new()
	scroll.follow_focus = true
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(scroll)
	var body := VBoxContainer.new()
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", roundi(UiKit.px(6)))
	scroll.add_child(body)
	return body


## The line under the body: a back button and the keys of the device in use.
static func footer(body: VBoxContainer, back: Callable, hub: OptionsHub) -> Button:
	var column := body.get_parent().get_parent() as VBoxContainer
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", roundi(UiKit.px(48)))
	column.add_child(line)
	var done := MenuSheet.button(line, "UI.OPTIONS.BACK", back)
	done.add_theme_font_size_override("font_size", roundi(UiKit.px(32)))
	var hint := MenuFooter.create(true)
	hint.tabs = hub != null
	line.add_child(hint)
	MenuSheet.reveal(column)
	return done


static func _tabs(column: VBoxContainer, current: StringName, hub: OptionsHub) -> void:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", roundi(UiKit.px(28)))
	column.add_child(line)
	for tab: StringName in OptionsHub.TABS:
		var node := Button.new()
		node.text = OptionsHub.TABS[tab]
		node.focus_mode = Control.FOCUS_NONE
		node.add_theme_font_size_override("font_size", roundi(UiKit.px(34)))
		if tab == current:
			var lit := StyleBoxFlat.new()
			lit.draw_center = false
			lit.border_color = MenuStyle.GOLD
			lit.border_width_bottom = roundi(UiKit.px(5))
			lit.content_margin_left = UiKit.px(12)
			lit.content_margin_right = UiKit.px(12)
			for state: String in ["normal", "hover", "pressed"]:
				node.add_theme_stylebox_override(state, lit)
			node.add_theme_color_override("font_color", MenuStyle.GOLD)
			node.add_theme_font_override("font", MenuStyle.strong_font())
		else:
			node.pressed.connect(hub.show_tab.bind(tab))
			UiSounds.click(node)
		line.add_child(node)
	column.add_child(HSeparator.new())
