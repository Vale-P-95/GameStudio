extends Control
## Linea del tempo: scorrimento, pose chiave (rombi trascinabili), contatti, parti nascoste, fotogrammi video.

signal scrubbed(frame: int)
signal key_drag_started(index: int)
signal key_dragged(index: int, frame: int, marker_only: bool)
signal key_drag_ended

const LEFT := 90.0
const ROWS: Array = ["fotogrammi", "pose chiave", "piede sx", "piede dx", "mano sx", "mano dx", "non visto", "video"]
const ROW_H := 17.0

var panel  ## main.gd
var _drag_key := -1
var _scrubbing := false
var _drag_span := 0.0  ## scala fissata all'inizio del trascinamento: la clip può cambiare durata sotto il mouse


func _init() -> void:
	custom_minimum_size = Vector2(0, ROW_H * ROWS.size() + 4)


func _span() -> float:
	return _drag_span if _drag_key >= 0 else maxf(1.0, panel.total_frames() - 1)


func _x(frame: float) -> float:
	return LEFT + (size.x - LEFT - 8) * frame / _span()


func _frame(x: float) -> int:
	return clampi(int(round((x - LEFT) / maxf(1.0, size.x - LEFT - 8) * (panel.total_frames() - 1))), 0, panel.total_frames() - 1)


func _draw() -> void:
	if panel == null or panel.corr == null:
		return
	var font := get_theme_default_font()
	var total: int = panel.total_frames()
	var step := maxf(1.0, _x(1) - _x(0))
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.11, 0.12, 0.14))
	for r in ROWS.size():
		draw_string(font, Vector2(4, r * ROW_H + 13), ROWS[r], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.65, 0.68, 0.72))
	if panel.loop_in >= 0 or panel.loop_out >= 0:
		var a: int = panel.range_start()
		var b: int = panel.range_end()
		draw_rect(Rect2(_x(a), 0, _x(b) - _x(a) + 2, size.y), Color(0.3, 0.5, 0.9, 0.18))
	var every := 1 if step > 26 else (5 if step > 6 else 10)
	for f in range(0, total, every):
		draw_line(Vector2(_x(f), 13), Vector2(_x(f), ROW_H), Color(0.45, 0.48, 0.52))
		if f % (every * 2) == 0:
			draw_string(font, Vector2(_x(f) - 6, 11), str(f), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(0.75, 0.77, 0.8))
	var bone: String = panel.selected_bone()
	for f in total:
		var src: float = panel.corr.source_of(f)
		for i in 4:
			if panel.contact_at(panel.corr.LIMBS[i], src):
				draw_rect(Rect2(_x(f), (2 + i) * ROW_H + 3, step + 0.5, ROW_H - 6), Color(0.35, 0.8, 0.45))
		if bone != "" and panel.hidden_at(bone, src):
			draw_rect(Rect2(_x(f), 6 * ROW_H + 3, step + 0.5, ROW_H - 6), Color(1.0, 0.55, 0.1))
	if panel.video_count() > 1:
		var last := -1
		for f in total:
			var v: int = panel.video_index(f)
			if v != last and (step > 26 or v % 5 == 0):
				draw_string(font, Vector2(_x(f), 7 * ROW_H + 13), str(v), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(0.55, 0.75, 0.95))
			last = v
	for k: Array in panel.corr.keys:
		var c := Vector2(_x(k[1]), ROW_H * 1.5)
		var moved: bool = absf(k[0] - k[1]) > 0.01
		var edited: bool = panel.corr.offsets.any(func(o: Dictionary) -> bool: return absf(o.frame - k[0]) <= 0.01)
		var color := Color(1.0, 0.8, 0.2) if moved else Color(0.85, 0.87, 0.9)
		if edited:
			color = Color(0.35, 0.85, 1.0)
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -7), c + Vector2(7, 0), c + Vector2(0, 7), c + Vector2(-7, 0)]), color)
	draw_line(Vector2(_x(panel.frame), 0), Vector2(_x(panel.frame), size.y), Color(1.0, 0.3, 0.3), 2.0)


## Il rombo più vicino a `x` (entro 8 px): con pose fitte più rombi si sovrappongono.
func _key_under(x: float) -> int:
	var best := -1
	var near := 8.0
	for i in panel.corr.keys.size():
		var d := absf(_x(panel.corr.keys[i][1]) - x)
		if d <= near:
			best = i
			near = d
	return best


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			var p: Vector2 = event.position
			if p.y >= ROW_H and p.y < ROW_H * 2:
				var i := _key_under(p.x)
				if i >= 0:
					_drag_span = maxf(1.0, panel.total_frames() - 1)
					_drag_key = i
					scrubbed.emit(panel.corr.keys[i][1])
					key_drag_started.emit(i)
					return
			_scrubbing = true
			scrubbed.emit(_frame(p.x))
		else:
			if _drag_key >= 0:
				key_drag_ended.emit()
			_drag_key = -1
			_scrubbing = false
	elif event is InputEventMouseMotion:
		if _drag_key >= 0:
			# oltre il bordo destro l'ultima posa può allungare la clip
			var f := int(round((event.position.x - LEFT) / maxf(1.0, size.x - LEFT - 8) * _drag_span))
			key_dragged.emit(_drag_key, maxi(f, 0), event.shift_pressed)
		elif _scrubbing:
			scrubbed.emit(_frame(event.position.x))
