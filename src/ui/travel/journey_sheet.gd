## The drawing of the journey page: two places and the inked way between them.
class_name JourneySheet
extends Control

const POINTS := 48
## Outline of the boat, in ninetieths of the height of the page.
const BOAT_HULL: Array[Vector2] = [
	Vector2(-3.4, -1.0), Vector2(3.6, -1.2), Vector2(2.4, 0.6), Vector2(-2.4, 0.6)
]

var caption := ""
var place := ""
## A little boat goes at the head of the ink instead of a dot.
var by_boat := false
## How much of the way is inked, 0 to 1.
var drawn := 0.0:
	set(value):
		drawn = value
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), MapPage.PARCHMENT)
	var from := size * Vector2(0.2, 0.68)
	var to := size * Vector2(0.8, 0.38)
	var way := PackedVector2Array()
	for i in int(POINTS * drawn) + 1:
		var t := float(i) / POINTS
		var bend := Vector2(0.0, sin(t * TAU) * size.y * 0.07)
		way.append(from.lerp(to, t) + bend)
	if way.size() > 1:
		draw_polyline(way, UiPalette.SEPIA, 4.0, true)
	draw_circle(from, 10.0, UiPalette.SEPIA)
	draw_circle(to, 10.0, UiPalette.SEPIA, drawn >= 1.0, -1.0 if drawn >= 1.0 else 2.0)
	if by_boat:
		_draw_boat(way[way.size() - 1])
	else:
		draw_circle(way[way.size() - 1], 6.0, UiPalette.GOLD)
	var font := UiKit.title_font()
	var width := size.x
	draw_string(
		font,
		Vector2(0, size.y * 0.16),
		caption,
		HORIZONTAL_ALIGNMENT_CENTER,
		width,
		int(UiKit.px(56)),
		UiPalette.SEPIA
	)
	draw_string(
		font,
		Vector2(0, size.y * 0.86),
		place,
		HORIZONTAL_ALIGNMENT_CENTER,
		width,
		int(UiKit.px(34)),
		UiPalette.SEPIA
	)


## A punt seen from the side with its pole, on two strokes of water.
func _draw_boat(at: Vector2) -> void:
	var unit := size.y / 90.0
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
