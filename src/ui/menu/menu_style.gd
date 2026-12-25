## The look of menus and submenus, "the illustrated plate": no sheets of paper,
## words laid on the painting under a wash of ink, gold for what is chosen.
## Fraunces for titles, Alegreya Sans for the rest (both cover every name in
## the game). The parchment of the play screens stays in UiKit.
class_name MenuStyle
extends RefCounted

const CREAM := Color("#F2E6CB")
const CREAM_SOFT := Color("#C9BEA8")
const CREAM_BRIGHT := Color("#FFF4D6")
const GOLD := UiPalette.GOLD
const INK_SHADE := Color(0.05, 0.03, 0.02)

const _FONTS := "res://assets/ui/fonts/"


static func title_font() -> Font:
	var font := FontVariation.new()
	font.base_font = load(_FONTS + "fraunces.ttf")
	font.variation_opentype = {"wght": 620}
	return font


static func body_font() -> Font:
	return load(_FONTS + "alegreya_sans.ttf")


static func strong_font() -> Font:
	return load(_FONTS + "alegreya_sans_medium.ttf")


## A label in cream with a soft shadow. `size` is a measure at 1080p.
static func label(text: String, size: float, color := CREAM, font: Font = null) -> Label:
	var node := Label.new()
	node.text = text
	node.add_theme_font_override("font", font if font != null else body_font())
	node.add_theme_font_size_override("font_size", roundi(UiKit.px(size)))
	node.add_theme_color_override("font_color", color)
	return node


## The wash that keeps the words readable over what is behind them: dense on
## the left, where the menu lives, and thinning to `right`.
static func wash(left: float, middle: float, right: float) -> TextureRect:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	ramp.colors = PackedColorArray(
		[Color(INK_SHADE, left), Color(INK_SHADE, middle), Color(INK_SHADE, right)]
	)
	var painted := GradientTexture2D.new()
	painted.gradient = ramp
	var shade := TextureRect.new()
	shade.texture = painted
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return shade


## The chosen line: a gold bar at its left and a faint light behind. Never
## the colour alone.
static func focus_box() -> StyleBoxFlat:
	var box := _plain_box()
	box.bg_color = Color(CREAM, 0.12)
	box.border_color = GOLD
	box.border_width_left = roundi(UiKit.px(6))
	return box


static func build_theme() -> Theme:
	var theme := Theme.new()
	theme.default_font = body_font()
	theme.default_font_size = roundi(UiKit.px(30))
	theme.set_color("font_color", "Label", CREAM)
	var plain := _plain_box()
	plain.draw_center = false
	var hover := _plain_box()
	hover.bg_color = Color(CREAM, 0.06)
	for state: String in ["normal", "pressed", "disabled", "hover_pressed"]:
		theme.set_stylebox(state, "Button", plain)
	theme.set_stylebox("hover", "Button", hover)
	theme.set_stylebox("focus", "Button", focus_box())
	theme.set_color("font_color", "Button", CREAM_SOFT)
	for state: String in [
		"font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"
	]:
		theme.set_color(state, "Button", CREAM_BRIGHT)
	theme.set_color("font_disabled_color", "Button", Color(CREAM_SOFT, 0.4))
	for state: String in ["normal", "pressed", "hover_pressed", "disabled"]:
		theme.set_stylebox(state, "CheckButton", plain)
	theme.set_stylebox("hover", "CheckButton", hover)
	theme.set_stylebox("focus", "CheckButton", focus_box())
	theme.set_color("font_color", "CheckButton", CREAM_SOFT)
	for state: String in [
		"font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"
	]:
		theme.set_color(state, "CheckButton", CREAM_BRIGHT)
	for state: String in ["checked", "checked_disabled"]:
		theme.set_icon(state, "CheckButton", _pill(true))
	for state: String in ["unchecked", "unchecked_disabled"]:
		theme.set_icon(state, "CheckButton", _pill(false))
	var track := UiPalette.box(Color(CREAM, 0.25))
	var filled := UiPalette.box(GOLD)
	for box: StyleBoxFlat in [track, filled]:
		box.content_margin_top = 2.0
		box.content_margin_bottom = 2.0
	theme.set_stylebox("slider", "HSlider", track)
	theme.set_stylebox("grabber_area", "HSlider", filled)
	theme.set_stylebox("grabber_area_highlight", "HSlider", filled)
	theme.set_icon("grabber", "HSlider", UiKit._dot(CREAM))
	theme.set_icon("grabber_highlight", "HSlider", UiKit._dot(CREAM_BRIGHT))
	var line := StyleBoxLine.new()
	line.color = Color(CREAM, 0.22)
	theme.set_stylebox("separator", "HSeparator", line)
	return theme


## A switch drawn as a pill: gold with the knob at the right when on.
static func _pill(on: bool) -> ImageTexture:
	var size := Vector2i(roundi(UiKit.px(72)), roundi(UiKit.px(36)))
	var image := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
	var radius := size.y * 0.5
	var knob := Vector2(size.x - radius if on else radius, radius)
	var body := GOLD if on else Color(CREAM, 0.25)
	for y in size.y:
		for x in size.x:
			var at := Vector2(x + 0.5, y + 0.5)
			var near := Vector2(clampf(at.x, radius, size.x - radius), radius)
			var colour := Color(body, body.a * clampf(radius - at.distance_to(near), 0.0, 1.0))
			var dot := clampf(radius - 3.0 - at.distance_to(knob), 0.0, 1.0)
			image.set_pixel(x, y, colour.blend(Color(INK_SHADE if on else CREAM, dot)))
	return ImageTexture.create_from_image(image)


static func _plain_box() -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.content_margin_left = UiKit.px(22)
	box.content_margin_right = UiKit.px(22)
	box.content_margin_top = UiKit.px(4)
	box.content_margin_bottom = UiKit.px(4)
	return box
