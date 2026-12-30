## The destination of the chart, seen while playing: a pennant over the spot with its name and how
## far it is, held at the edge of the picture when the spot is out of it.
class_name WaypointSign
extends Control

## Wren got there.
signal reached(title: String)

const RADIUS := 3.5
const HEIGHT := 3.0
## The sign floats this much (m) over the spot.
const OVER := 1.9
const EDGE := Vector2(70.0, 64.0)
## Difference of height (m) from which an arrow says up or down.
const STOREY := 3.0

var notes: ChartNotes
var player: Node3D

var _font: Font


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_font = UiKit.body_font()


func _process(_delta: float) -> void:
	visible = notes != null and player != null and not notes.destination.is_empty()
	if not visible:
		return
	if notes.is_reached(player.global_position, RADIUS, HEIGHT):
		var title: String = notes.destination["name"]
		notes.clear_destination()
		reached.emit(title)
		return
	queue_redraw()


## Where on the picture the sign goes for a spot seen at `spot`: {"at", "way"}, `way` being zero
## when the spot itself is in view.
static func hold(spot: Vector2, behind: bool, picture: Vector2) -> Dictionary:
	var middle := picture * 0.5
	var inside := Rect2(EDGE, picture - EDGE * 2.0)
	if not behind and inside.has_point(spot):
		return {"at": spot, "way": Vector2.ZERO}
	var way := spot - middle
	if behind:
		# Behind the camera the projection comes out mirrored.
		way = -way
	if way.length_squared() < 1.0:
		way = Vector2.DOWN
	var room := inside.size * 0.5
	var reach := minf(room.x / maxf(absf(way.x), 0.001), room.y / maxf(absf(way.y), 0.001))
	return {"at": middle + way * reach, "way": way.normalized()}


func _draw() -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or notes.destination.is_empty():
		return
	var goal: Vector3 = notes.destination["at"]
	var over := goal + Vector3.UP * OVER
	var held := hold(camera.unproject_position(over), camera.is_position_behind(over), size)
	var at: Vector2 = held["at"]
	var way: Vector2 = held["way"]
	var gold := UiPalette.GOLD
	if way != Vector2.ZERO:
		var tip := at + way * 24.0
		var side := way.orthogonal() * 6.0
		var arrow := PackedVector2Array([tip, tip - way * 10.0 + side, tip - way * 10.0 - side])
		draw_colored_polygon(arrow, gold)
	var gem := PackedVector2Array()
	for turn: Vector2 in [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]:
		gem.append(at + turn * 11.0)
	draw_colored_polygon(gem, ChartView.INK)
	for i in gem.size():
		gem[i] = at + (gem[i] - at) * 0.72
	draw_colored_polygon(gem, gold)
	var gap := goal.distance_to(player.global_position)
	var words := "%d m" % roundi(gap)
	var rise := goal.y - player.global_position.y
	if absf(rise) >= STOREY:
		words += " ▲" if rise > 0.0 else " ▼"
	_write(words, at + Vector2(0.0, 29.0), 18)
	if way == Vector2.ZERO:
		_write(tr(notes.destination["name"]), at + Vector2(0.0, -18.0), 18)


func _write(text: String, foot: Vector2, height: int) -> void:
	var wide := _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, height).x
	var from := foot - Vector2(wide * 0.5, 0.0)
	draw_string_outline(
		_font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, 6, Color(ChartView.INK, 0.9)
	)
	draw_string(_font, from, text, HORIZONTAL_ALIGNMENT_LEFT, -1, height, ChartView.VELLUM)
