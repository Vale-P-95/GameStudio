## The painted chart of a land, to move and zoom, with what stands on it: places, notes, the
## destination and Wren. It only shows and tells what was pointed at; ChartScreen decides.
class_name ChartView
extends Control

## A place, a note or a bare point was picked: {"kind", "index", "at": Vector2 (x, z)}.
signal picked(what: Dictionary)
## The same with the quick button: go there.
signal sent(what: Dictionary)

const NEAR := 4.5
const STEP := 1.2
const TOUCH := 15.0
## A press that moves less than this is a click, not a drag.
const DRAG := 5.0
## Small places are named from this zoom on.
const NAMES_FROM := 1.7

const INK := Color("5a3b22")
const VELLUM := Color("f6ead0")
const MADDER := Color("a3372c")
const SIGN_COLOURS: Dictionary[StringName, Color] = {
	&"star": Color("c8892b"),
	&"danger": Color("a3372c"),
	&"chest": Color("7a4f2a"),
	&"herb": Color("5c7434"),
}

var picture: Texture2D
## Metres of the land the picture covers (x and z).
var land := Rect2()
## Each {"name": key, "at": Vector3, "main": bool}.
var places: Array[Dictionary] = []
var notes: ChartNotes
var selected: Dictionary = {}
var wren_at := Vector2.ZERO
var wren_way := Vector2.UP
## Width at the right covered by the panel: the chart can be moved out from under it.
var covered := 0.0
## With a gamepad the middle of the free part is the pointer.
var by_pad := false

var zoom := 1.0
var _corner := Vector2.ZERO
var _pressed_at := Vector2.INF
var _dragged := false
var _font: Font
var _hand: Font


func _ready() -> void:
	_font = UiKit.title_font()
	_hand = UiKit.hand_font()
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	clip_contents = true
	resized.connect(func() -> void: _settle())


## Page point of the ground point `at` (x, z).
func to_page(at: Vector2) -> Vector2:
	return _corner + (at - land.position) * scale_now()


## Ground point (x, z) under the page point `spot`.
func to_land(spot: Vector2) -> Vector2:
	return land.position + (spot - _corner) / scale_now()


## Layout units for one metre.
func scale_now() -> float:
	return size.x / land.size.x * zoom


func free_middle() -> Vector2:
	return Vector2((size.x - covered) * 0.5, size.y * 0.5)


func centre_on(at: Vector2) -> void:
	_corner = free_middle() - (at - land.position) * scale_now()
	_settle()


func zoom_by(factor: float, around: Vector2) -> void:
	var held := to_land(around)
	zoom = clampf(zoom * factor, farthest(), NEAR)
	_corner = around - (held - land.position) * scale_now()
	_settle()


func move_by(offset: Vector2) -> void:
	_corner += offset
	_settle()


## The whole land beside the panel.
func farthest() -> float:
	return (size.x - covered) / size.x if size.x > 0.0 else 1.0


## What stands under the page point `spot`: a note, then a place, then the bare ground.
func what_is_at(spot: Vector2) -> Dictionary:
	var best := {"kind": &"point", "index": -1, "at": to_land(spot)}
	var gap := TOUCH
	for kind: StringName in [&"place", &"note"]:
		var row: Array[Dictionary] = places if kind == &"place" else notes.notes
		for i in row.size():
			var at := MapProjection.flat(row[i]["at"])
			var far := spot.distance_to(to_page(at))
			if far <= gap:
				gap = far
				best = {"kind": kind, "index": i, "at": at}
	return best


func _settle() -> void:
	if land.size.x <= 0.0 or size.x <= 0.0:
		return
	var page := land.size * scale_now()
	var free := Vector2(size.x - covered, size.y)
	for axis in 2:
		if page[axis] <= free[axis]:
			_corner[axis] = (free[axis] - page[axis]) * 0.5
		else:
			_corner[axis] = clampf(_corner[axis], free[axis] - page[axis], 0.0)
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	var button := event as InputEventMouseButton
	var motion := event as InputEventMouseMotion
	if button != null:
		match button.button_index:
			MOUSE_BUTTON_WHEEL_UP when button.pressed:
				zoom_by(STEP, button.position)
			MOUSE_BUTTON_WHEEL_DOWN when button.pressed:
				zoom_by(1.0 / STEP, button.position)
			MOUSE_BUTTON_RIGHT when button.pressed:
				sent.emit(what_is_at(button.position))
			MOUSE_BUTTON_LEFT:
				if button.pressed:
					_pressed_at = button.position
					_dragged = false
				else:
					if _pressed_at.is_finite() and not _dragged:
						picked.emit(what_is_at(button.position))
					_pressed_at = Vector2.INF
			_:
				return
		accept_event()
	elif motion != null and _pressed_at.is_finite():
		if not _dragged and motion.position.distance_to(_pressed_at) > DRAG:
			_dragged = true
		if _dragged:
			move_by(motion.relative)
		accept_event()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("3b2a1b"))
	if picture == null or land.size.x <= 0.0:
		return
	draw_texture_rect(picture, Rect2(_corner, land.size * scale_now()), false)
	for i in places.size():
		_draw_place(i)
	for i in notes.notes.size():
		_draw_note(i)
	if selected.get("kind") == &"point":
		_ring(to_page(selected["at"]), 7.0)
	if not notes.destination.is_empty():
		_draw_goal(to_page(MapProjection.flat(notes.destination["at"])))
	_draw_wren(to_page(wren_at))
	if by_pad:
		_draw_pointer(free_middle())


func _draw_place(index: int) -> void:
	var place := places[index]
	var at := to_page(MapProjection.flat(place["at"]))
	var chosen := _is_selected(&"place", index)
	draw_circle(at, 4.6, VELLUM, true, -1.0, true)
	draw_circle(at, 3.2, MADDER if chosen else INK, true, -1.0, true)
	if chosen:
		_ring(at, 8.0)
	if place["main"] or chosen or zoom >= NAMES_FROM:
		# Under the spot when the pennant of the destination stands over it.
		var goal: Vector3 = notes.destination.get("at", Vector3.INF)
		var foot := Vector2(0.0, 28.0 if goal.is_equal_approx(place["at"]) else -9.0)
		_write(_font, tr(place["name"]), at + foot, 17, MADDER if chosen else INK)


func _draw_note(index: int) -> void:
	var note := notes.notes[index]
	var at := to_page(MapProjection.flat(note["at"]))
	if _is_selected(&"note", index):
		_ring(at, 13.0)
	draw_circle(at + Vector2(1.0, 1.5), 9.5, Color(INK, 0.35), true, -1.0, true)
	draw_circle(at, 9.5, VELLUM, true, -1.0, true)
	draw_circle(at, 9.5, SIGN_COLOURS[note["sign"]], false, 1.4, true)
	draw_sign(self, note["sign"], at, 6.0)
	if note["text"] != "" and (zoom >= NAMES_FROM or _is_selected(&"note", index)):
		var text: String = note["text"]
		if text.length() > 28:
			text = text.left(27) + "…"
		_write(_hand, text, at + Vector2(0.0, 26.0), 19, INK)


## The destination: a small pennant planted in the spot.
func _draw_goal(at: Vector2) -> void:
	draw_circle(at, 3.0, MADDER, true, -1.0, true)
	draw_arc(at, 11.0, 0.0, TAU, 32, VELLUM, 3.6, true)
	draw_arc(at, 11.0, 0.0, TAU, 32, MADDER, 1.8, true)
	draw_line(at, at + Vector2(0.0, -26.0), VELLUM, 4.0, true)
	draw_line(at, at + Vector2(0.0, -26.0), INK, 1.8, true)
	var flag := PackedVector2Array(
		[at + Vector2(0.0, -27.0), at + Vector2(16.0, -22.0), at + Vector2(0.0, -16.0)]
	)
	draw_colored_polygon(flag, MADDER)
	flag.append(flag[0])
	draw_polyline(flag, VELLUM, 1.0, true)


## Wren: a gold arrow that points where she looks.
func _draw_wren(at: Vector2) -> void:
	var side := wren_way.orthogonal()
	var shape := func(big: float) -> PackedVector2Array:
		return PackedVector2Array(
			[
				at + wren_way * 12.0 * big,
				at - wren_way * 8.0 * big + side * 8.0 * big,
				at - wren_way * 3.5 * big,
				at - wren_way * 8.0 * big - side * 8.0 * big,
			]
		)
	draw_circle(at, 17.0, Color(VELLUM, 0.55), true, -1.0, true)
	draw_colored_polygon(shape.call(1.25), INK)
	draw_colored_polygon(shape.call(0.95), UiPalette.GOLD)


func _draw_pointer(at: Vector2) -> void:
	for way: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		draw_line(at + way * 6.0, at + way * 16.0, VELLUM, 4.0, true)
		draw_line(at + way * 6.5, at + way * 15.5, MADDER, 1.8, true)


func _ring(at: Vector2, radius: float) -> void:
	draw_circle(at, radius, VELLUM, false, 3.4, true)
	draw_circle(at, radius, MADDER, false, 1.6, true)


func _write(font: Font, text: String, foot: Vector2, height: int, colour: Color) -> void:
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var from := (foot - Vector2(wide * 0.5, 0.0)).round()
	draw_string_outline(
		font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, 9, Color(VELLUM, 0.95)
	)
	draw_string(font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, colour)


func _is_selected(kind: StringName, index: int) -> bool:
	return selected.get("kind") == kind and selected.get("index") == index


## The little drawing of a note's sign, about `r` around `at`.
static func draw_sign(on: CanvasItem, sign_name: StringName, at: Vector2, r: float) -> void:
	var colour := SIGN_COLOURS[sign_name]
	match sign_name:
		&"danger":
			on.draw_line(at + Vector2(-r, -r) * 0.7, at + Vector2(r, r) * 0.7, colour, 2.2, true)
			on.draw_line(at + Vector2(r, -r) * 0.7, at + Vector2(-r, r) * 0.7, colour, 2.2, true)
		&"chest":
			on.draw_rect(Rect2(at + Vector2(-r, -r * 0.6), Vector2(r * 2.0, r * 1.3)), colour)
			on.draw_line(at + Vector2(-r, -r * 0.1), at + Vector2(r, -r * 0.1), VELLUM, 1.0)
			on.draw_rect(Rect2(at + Vector2(-1.0, -r * 0.3), Vector2(2.0, 3.0)), VELLUM)
		&"herb":
			on.draw_line(at + Vector2(0.0, r), at + Vector2(0.0, -r * 0.4), colour, 1.6, true)
			for turn: float in [-0.9, 0.0, 0.9]:
				var way := Vector2.UP.rotated(turn)
				var foot := at + Vector2(0.0, r * 0.25)
				var leaf := way.orthogonal() * r * 0.3
				var middle := foot + way * r * 0.65
				on.draw_colored_polygon(
					PackedVector2Array([foot, middle + leaf, foot + way * r * 1.3, middle - leaf]),
					colour
				)
		_:
			var star := PackedVector2Array()
			for i in 10:
				var reach := r * (1.1 if i % 2 == 0 else 0.46)
				star.append(at + Vector2.UP.rotated(TAU * i / 10.0) * reach)
			on.draw_colored_polygon(star, colour)
