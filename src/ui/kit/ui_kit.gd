## Shared look of the interface: "the notebook and loose sheets"
## (design/ui-ux/piano-interfaccia.md). Fonts, painted paper pieces and the
## Theme are built here so every screen uses the same ones.
##
## The plan gives sizes at 1920x1080; the project lays the UI out on a
## 1152x648 base and stretches it, so wrap a 1080p measure in px().
class_name UiKit
extends RefCounted

## Layout units for one pixel of the plan.
const UNIT := 0.6
## Text sizes offered to the player (section 2 of the plan).
const TEXT_SCALES: Array[float] = [1.0, 1.25, 1.5]

const INK := UiPalette.SEPIA
const INK_SOFT := UiPalette.GRAPHITE
const RIBBON_INK := UiPalette.PAPER

const _FONTS := "res://assets/ui/fonts/"
const _ART := "res://assets/ui/kit/"

## Painted sheets: texture, its nine-patch margins (left, top, right, bottom)
## wide enough to keep the ivy corners whole, drawing scale and the width the
## margins were measured on.
const PAPERS := {
	&"sheet": ["sheet_dialogue.png", Vector4(200, 150, 140, 165), 0.8, 1291],
	&"page": ["page_menu.png", Vector4(150, 190, 140, 180), 0.8, 768],
	&"slip": ["slip.png", Vector4(60, 45, 60, 45), 0.7, 557],
}


## Converts a measure of the plan (pixels at 1080p) into layout units.
static func px(value: float) -> float:
	return value * UNIT


## Body text: EB Garamond, which covers every name in the game.
static func body_font() -> Font:
	return load(_FONTS + "eb_garamond.ttf")


## Titles and speaker names: IM Fell, with EB Garamond for missing letters.
static func title_font() -> Font:
	return _with_fallback("im_fell_english_sc.ttf")


## Wren's handwriting, for notes and letters only.
static func hand_font() -> Font:
	return _with_fallback("caveat.ttf")


## The high-legibility option that replaces the other three.
static func readable_font() -> Font:
	return load(_FONTS + "andika.ttf")


## A piece of painted art by file name, without extension.
static func art(piece: String) -> Texture2D:
	return load(_ART + piece + ".png")


## How much the sheet was shrunk on import (the CI caps texture sizes), so
## margins and drawing scale can follow it.
static func paper_shrink(kind: StringName) -> float:
	var spec: Array = PAPERS[kind]
	return art(String(spec[0]).get_basename()).get_width() / float(spec[3])


## StyleBox of a painted sheet, in texture pixels (PaperPanel scales it).
static func paper_box(kind: StringName) -> StyleBoxTexture:
	var spec: Array = PAPERS[kind]
	var margins: Vector4 = spec[1] * paper_shrink(kind)
	var box := StyleBoxTexture.new()
	box.texture = art(String(spec[0]).get_basename())
	box.texture_margin_left = margins.x
	box.texture_margin_top = margins.y
	box.texture_margin_right = margins.z
	box.texture_margin_bottom = margins.w
	# Tiles meet in a visible join on the wide dialogue sheet: stretch it instead.
	if kind != &"sheet":
		box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
		box.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	return box


## A label in the kit's ink. `size` is a measure of the plan.
static func label(text: String, size: float, font: Font = null, color := INK) -> Label:
	var node := Label.new()
	node.text = text
	node.add_theme_font_override("font", font if font != null else body_font())
	node.add_theme_font_size_override("font_size", roundi(px(size)))
	node.add_theme_color_override("font_color", color)
	return node


## The project Theme: ink on paper, no grey engine controls. The focus mark
## is a gold stroke painted in the lower edge of an empty canvas, so it
## stretches with the control.
static func build_theme() -> Theme:
	var theme := Theme.new()
	theme.default_font = body_font()
	theme.default_font_size = roundi(px(28))
	theme.set_color("font_color", "Label", INK)
	var empty := StyleBoxEmpty.new()
	var mark := StyleBoxTexture.new()
	mark.texture = art("underline_mark")
	mark.expand_margin_bottom = 2.0
	mark.expand_margin_left = 6.0
	mark.expand_margin_right = 6.0
	for type: String in ["Button", "CheckButton", "CheckBox", "OptionButton"]:
		for state: String in ["normal", "hover", "pressed", "disabled", "hover_pressed"]:
			theme.set_stylebox(state, type, empty)
		theme.set_stylebox("focus", type, mark)
		for state: String in ["font_color", "font_hover_color", "font_focus_color"]:
			theme.set_color(state, type, INK)
		for state: String in ["font_pressed_color", "font_hover_pressed_color"]:
			theme.set_color(state, type, UiPalette.LIVING_INK)
		theme.set_color("font_disabled_color", type, Color(INK_SOFT, 0.6))
	var track := UiPalette.box(Color(INK, 0.25))
	track.content_margin_top = 1.5
	track.content_margin_bottom = 1.5
	var filled := UiPalette.box(INK)
	filled.content_margin_top = 1.5
	filled.content_margin_bottom = 1.5
	theme.set_stylebox("slider", "HSlider", track)
	theme.set_stylebox("grabber_area", "HSlider", filled)
	theme.set_stylebox("grabber_area_highlight", "HSlider", filled)
	theme.set_icon("grabber", "HSlider", _dot(INK))
	theme.set_icon("grabber_highlight", "HSlider", _dot(UiPalette.LIVING_INK))
	return theme


## A round blot of ink for the slider grabber.
static func _dot(color: Color) -> ImageTexture:
	var side := roundi(px(30))
	var image := Image.create_empty(side, side, false, Image.FORMAT_RGBA8)
	var middle := Vector2(side, side) * 0.5
	for y in side:
		for x in side:
			var edge := side * 0.5 - Vector2(x + 0.5, y + 0.5).distance_to(middle)
			image.set_pixel(x, y, Color(color, clampf(edge, 0.0, 1.0)))
	return ImageTexture.create_from_image(image)


static func _with_fallback(file: String) -> Font:
	var font := FontVariation.new()
	font.base_font = load(_FONTS + file)
	font.fallbacks = [body_font()]
	return font
