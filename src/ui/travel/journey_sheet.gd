## The drawing of the journey page: a sheet of the notebook with two shelters on their patches
## of land and the way between them, inked by the quill.
class_name JourneySheet
extends Control

const POINTS := 64
## Every how many points of the way one dash of ink is left open.
const GAP_EVERY := 3
## Size of the sheet, as a share of the screen.
const SHEET := Vector2(0.78, 0.82)
## Corner of the painted page kept whole, with all its flourish, as a share of its width.
const CORNER := 0.36
## Outline of the boat, in ninetieths of the height of the sheet.
const BOAT_HULL: Array[Vector2] = [
	Vector2(-3.4, -1.0), Vector2(3.6, -1.2), Vector2(2.4, 0.6), Vector2(-2.4, 0.6)
]

var caption := ""
var place := ""
## A little boat goes at the head of the ink instead of the quill.
var by_boat := false
## How much of the way is inked, 0 to 1.
var drawn := 0.0:
	set(value):
		drawn = value
		queue_redraw()

var _paper: StyleBoxTexture
# Held here: a font let go after the drawing takes its letters with it.
var _title: Font
var _hand: Font


func _ready() -> void:
	_paper = UiKit.paper_box(&"page")
	_paper.set_texture_margin_all(_paper.texture.get_width() * CORNER)
	# This sheet is wide and the page is tall: tiles would show their joins.
	_paper.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	_paper.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	_title = UiKit.title_font()
	_hand = UiKit.hand_font()


## The point of the way at `t` (0 to 1), inside the sheet `page`.
static func way_point(t: float, page: Rect2) -> Vector2:
	var from := page.position + page.size * Vector2(0.18, 0.66)
	var to := page.position + page.size * Vector2(0.82, 0.44)
	var bend := sin(t * TAU) * page.size.y * 0.09 + sin(t * TAU * 3.0) * page.size.y * 0.012
	return from.lerp(to, t) + Vector2(0.0, bend)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), UiPalette.SEPIA.darkened(0.55))
	var page := Rect2(size * (Vector2.ONE - SHEET) * 0.5, size * SHEET)
	_draw_paper(page)
	var from := way_point(0.0, page)
	var to := way_point(1.0, page)
	var reach := page.size.y * 0.13
	for spot: Vector2 in [from, to]:
		var outline := MapProjection.torn_outline(spot, reach, int(spot.x), 72)
		MapSketch.draw_patch(self, outline, 9.0)
	var icon := page.size.y * 0.13
	_draw_shelter(from, icon)
	_draw_shelter(to, icon)
	_draw_way(page)
	var nib := page.size.y * 0.045
	var rose := page.position + Vector2(page.size.x * 0.86, page.size.y * 0.77)
	for k in 4:
		var dir := Vector2.UP.rotated(k * PI * 0.5)
		MapSketch.draw_nib(self, rose + dir * nib, dir, nib * 0.85, nib * 0.14, UiPalette.SEPIA)
	draw_circle(rose, nib * 0.12, UiPalette.GOLD, true, -1.0, true)
	_write(caption, page, 0.19, 60.0, _title)
	_write(place, page, 0.86, 40.0, _hand)


func _draw_paper(page: Rect2) -> void:
	# The painted sheet is drawn scaled down, so its torn edges stay sharp.
	var scale := UiKit.px(UiKit.PAPERS[&"page"][2]) / UiKit.paper_shrink(&"page")
	draw_set_transform(page.position, 0.0, Vector2.ONE * scale)
	draw_style_box(_paper, Rect2(Vector2.ZERO, page.size / scale))
	draw_set_transform(Vector2.ZERO)


func _draw_shelter(base: Vector2, s: float) -> void:
	draw_set_transform(base)
	MapSketch.draw_icon(
		self, MapLandmark.Kind.SHELTER, s, UiPalette.SEPIA, MapPage.PARCHMENT.lightened(0.2), 2.0
	)
	draw_set_transform(Vector2.ZERO)


## The inked part of the way in dashes, with the quill or the boat at its head.
func _draw_way(page: Rect2) -> void:
	var last := int(POINTS * drawn)
	for i in last:
		if i % GAP_EVERY == GAP_EVERY - 1:
			continue
		var a := way_point(float(i) / POINTS, page)
		var b := way_point(float(i + 1) / POINTS, page)
		draw_line(a, b, UiPalette.SEPIA, 4.0, true)
	if by_boat:
		_draw_boat(way_point(drawn, page), page.size.y / 90.0)
	elif drawn > 0.0 and drawn < 1.0:
		var head := way_point(drawn, page)
		var ahead := head - way_point(maxf(drawn - 0.02, 0.0), page)
		MapSketch.draw_quill(self, head, ahead.normalized(), page.size.y * 0.09)


func _write(text: String, page: Rect2, height: float, points: float, font: Font) -> void:
	draw_string(
		font,
		page.position + Vector2(0.0, page.size.y * height),
		text,
		HORIZONTAL_ALIGNMENT_CENTER,
		page.size.x,
		int(UiKit.px(points)),
		UiKit.INK
	)


## A punt seen from the side with its pole, on two strokes of water.
func _draw_boat(at: Vector2, unit: float) -> void:
	var hull := PackedVector2Array()
	for point: Vector2 in BOAT_HULL:
		hull.append(at + point * unit)
	draw_colored_polygon(hull, UiPalette.SEPIA)
	draw_line(
		at + Vector2(-1.6, 0.6) * unit, at + Vector2(0.4, -4.2) * unit, UiPalette.SEPIA, 3.0, true
	)
	for row in 2:
		var left := at + Vector2(-2.6 + row * 1.4, 1.1 + row * 0.7) * unit
		draw_line(left, left + Vector2(3.4, 0.0) * unit, UiPalette.GOLD, 2.0, true)
