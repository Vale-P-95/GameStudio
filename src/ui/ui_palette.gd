## Paper and ink colours of the interface (design/art/art-direction.md,
## "Palette globale"). Gold only for what can be used, red only for the
## Chancery.
class_name UiPalette
extends RefCounted

const PAPER := Color("#F2E6CB")
const SEPIA := Color("#2B1D14")
const LIVING_INK := Color("#14110F")
const GOLD := Color("#D9A441")
const GRAPHITE := Color("#6E6A64")
const CENSOR := Color("#0B0B0B")


## Flat StyleBox for a bar or panel in one colour.
static func box(color: Color, border: Color = Color.TRANSPARENT, width := 0) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = color
	style.border_color = border
	style.set_border_width_all(width)
	style.set_content_margin_all(0.0)
	return style


## A thin line-shaped ProgressBar: ink on paper, no percentage text.
static func line_bar(fill: Color, size: Vector2) -> ProgressBar:
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.custom_minimum_size = size
	bar.add_theme_stylebox_override("background", box(Color(PAPER, 0.55), SEPIA, 1))
	bar.add_theme_stylebox_override("fill", box(fill))
	bar.max_value = 1.0
	bar.step = 0.001
	bar.value = 1.0
	return bar
