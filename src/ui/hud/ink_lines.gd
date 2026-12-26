## Player vitals as three hand-drawn strokes, bottom left of the HUD
## (Valerio chose variant 6, "minima", of
## assets/art/concept/ui/hud-vita-proposte-2026-12-21.png):
## a glowing ink-gold drop that fills from the bottom with a thin gold line
## for Flow, a sepia brush stroke for Ink (health) whose lost part becomes
## torn bare paper, and a graphite pencil line for stamina.
## A thin cream halo keeps every stroke legible on grass and in dark forest.
##
## Displays values only: the HUD feeds it through set_flow, set_ink and
## set_stamina and it owns no game state.
class_name InkLines
extends Control

## UI palette from design/art (see UiPalette); correction red is only used
## for the flash of the chunk just lost.
const SEPIA := Color("2b1d14")
const SEPIA_STREAK := Color("5a4030")
const GOLD := Color("d9a441")
const GOLD_DEEP := Color("a8761f")
const GRAPHITE := Color("6e6a64")
const PAPER := Color("f2e6cb")
const TORN_PAPER := Color("e8d8b4")
const RED := Color("b23a2e")
const HALO := Color(0.96, 0.92, 0.82, 0.8)

## Ink units per health segment: a gold nick is drawn on the stroke at every
## multiple. Each Warden adds a segment, so max Ink grows by this amount.
@export var segment_size: float = 50.0
## Length of the Ink stroke and of the pencil line, in pixels.
@export var line_length: float = 280.0
## Thickness of the Ink stroke, the gold Flow line and the pencil line.
@export var ink_thickness: float = 11.0
@export var flow_thickness: float = 2.5
@export var pencil_thickness: float = 3.0
## Height of the Flow drop; its width follows.
@export var drop_height: float = 22.0
## Vertical gap between the rows.
@export var row_gap: float = 9.0
## Length of the tapered brush ends of the Ink stroke.
@export var taper_length: float = 30.0
## How far the torn paper edge bites in and out, in pixels.
@export var tear_jag: float = 3.5
## Speed at which the drawn values chase the real ones (per second).
@export var follow_rate: float = 12.0
## How long the lost chunk flashes correction red after damage, in seconds.
@export var flash_time: float = 0.6
## When false, values jump at once and nothing flashes (motion comfort).
@export var animate: bool = true
## Seed of the torn edge, so the tear is the same shape every frame.
@export var tear_seed: int = 7

var _flow := 0.0
var _ink := 1.0
var _ink_max := 0.0
var _stamina := 1.0
var _flow_shown := 0.0
var _ink_shown := 1.0
var _stamina_shown := 1.0
var _flash_from := 0.0
var _flash_left := 0.0


## Ratio of current to maximum clamped to 0..1; 0 when maximum is not positive.
static func ratio_of(current: float, maximum: float) -> float:
	if maximum <= 0.0:
		return 0.0
	return clampf(current / maximum, 0.0, 1.0)


## Positions (as 0..1 ratios of the stroke) of the segment nicks for a
## maximum Ink of `maximum` split every `segment`. Ends are not included.
static func segment_ratios(maximum: float, segment: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	if maximum <= 0.0 or segment <= 0.0:
		return out
	var at := segment
	while at < maximum - 0.001:
		out.append(at / maximum)
		at += segment
	return out


## A ragged line from `from` to `to`: `steps` segments whose inner points are
## pushed sideways by up to `jag`, drawn from a fixed `rng_seed` so the same
## inputs always give the same tear. The end points are not moved.
static func torn_edge(
	rng_seed: int, from: Vector2, to: Vector2, jag: float, steps: int
) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = rng_seed
	var side := (to - from).orthogonal().normalized()
	var out := PackedVector2Array()
	var count := maxi(steps, 1)
	for i in count + 1:
		var point := from.lerp(to, float(i) / count)
		if i > 0 and i < count:
			point += side * rng.randf_range(-jag, jag)
		out.append(point)
	return out


## Half thickness of a brush stroke at `t` (0..1 along it): full in the
## middle, narrowing to a point over `taper` of its length at both ends.
static func taper_profile(t: float, taper: float) -> float:
	if taper <= 0.0:
		return 1.0
	var edge := minf(t, 1.0 - t) / taper
	return lerpf(0.12, 1.0, smoothstep(0.0, 1.0, clampf(edge, 0.0, 1.0)))


## Outline of the part of a tapered brush stroke between `from_t` and `to_t`
## (0..1 of the whole stroke), so a partly filled stroke keeps the shape of
## the full one. The left tail droops and the right tip lifts, as a brush.
static func stroke_outline(
	start: Vector2, length: float, half: float, taper: float, from_t: float, to_t: float
) -> PackedVector2Array:
	var top := PackedVector2Array()
	var bottom := PackedVector2Array()
	var a := clampf(from_t, 0.0, 1.0)
	var b := clampf(to_t, a, 1.0)
	var steps := maxi(int((b - a) * 24.0), 2)
	var rel_taper := taper / length if length > 0.0 else 0.0
	for i in steps + 1:
		var t := lerpf(a, b, float(i) / steps)
		var h := half * taper_profile(t, rel_taper)
		var bend := 0.0
		if t < rel_taper:
			bend = half * 1.1 * pow(1.0 - t / rel_taper, 2.0)
		elif t > 1.0 - rel_taper:
			bend = -half * 1.3 * pow((t - (1.0 - rel_taper)) / rel_taper, 2.0)
		var center := start + Vector2(t * length, bend)
		top.append(center - Vector2(0.0, h))
		bottom.append(center + Vector2(0.0, h))
	bottom.reverse()
	top.append_array(bottom)
	return top


## The drop outline: a round belly at the bottom and a point at the top.
static func drop_outline(center: Vector2, height: float) -> PackedVector2Array:
	var r := height * 0.32
	var belly := center + Vector2(0.0, height * 0.5 - r)
	var out := PackedVector2Array([center - Vector2(0.0, height * 0.5)])
	for i in 15:
		var angle := lerpf(-PI * 0.12, PI * 1.12, float(i) / 14.0)
		out.append(belly + Vector2(cos(angle), sin(angle)) * r)
	return out


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(line_length + 8.0, _row_y(2) + pencil_thickness + 6.0)


## Sets the Flow gauge, 0..1 (clamped).
func set_flow(ratio: float) -> void:
	_flow = clampf(ratio, 0.0, 1.0)
	_settle()


## Sets Ink from its current and maximum values. A drop flashes the lost
## chunk in correction red; the maximum also places the segment nicks.
func set_ink(current: float, maximum: float) -> void:
	var ratio := ratio_of(current, maximum)
	if ratio < _ink - 0.0001 and animate and flash_time > 0.0:
		var shown := maxf(_ink_shown, _flash_from if _flash_left > 0.0 else 0.0)
		_flash_from = shown
		_flash_left = flash_time
	_ink = ratio
	_ink_max = maxf(maximum, 0.0)
	_settle()


## Sets the stamina line, 0..1 (clamped).
func set_stamina(ratio: float) -> void:
	_stamina = clampf(ratio, 0.0, 1.0)
	_settle()


## Jumps the drawn values to the real ones and stops any flash.
func snap() -> void:
	_flow_shown = _flow
	_ink_shown = _ink
	_stamina_shown = _stamina
	_flash_left = 0.0
	queue_redraw()


## Target Flow, Ink and stamina ratios, after clamping. For tests and HUD.
func flow_ratio() -> float:
	return _flow


func ink_ratio() -> float:
	return _ink


func stamina_ratio() -> float:
	return _stamina


## True while the red flash of a lost chunk is visible.
func is_flashing() -> bool:
	return _flash_left > 0.0


func _settle() -> void:
	if not animate:
		snap()
		return
	set_process(true)
	queue_redraw()


func _process(delta: float) -> void:
	var k := 1.0 - exp(-follow_rate * delta)
	_flow_shown = lerpf(_flow_shown, _flow, k)
	_ink_shown = lerpf(_ink_shown, _ink, k)
	_stamina_shown = lerpf(_stamina_shown, _stamina, k)
	_flash_left = maxf(_flash_left - delta, 0.0)
	var settled := (
		absf(_flow_shown - _flow) < 0.001
		and absf(_ink_shown - _ink) < 0.001
		and absf(_stamina_shown - _stamina) < 0.001
		and _flash_left <= 0.0
	)
	if settled:
		snap()
		set_process(false)
	queue_redraw()


func _row_y(row: int) -> float:
	var flow_y := drop_height * 0.5 + 2.0
	var ink_y := drop_height + row_gap + ink_thickness * 0.5
	var pencil_y := ink_y + ink_thickness * 0.5 + row_gap + pencil_thickness * 0.5
	return [flow_y, ink_y, pencil_y][row]


func _draw() -> void:
	_draw_flow(_row_y(0))
	_draw_ink(_row_y(1))
	_draw_pencil(_row_y(2))


func _draw_flow(y: float) -> void:
	var center := Vector2(drop_height * 0.35 + 3.0, y)
	var drop := drop_outline(center, drop_height)
	var glow := GOLD
	glow.a = 0.12 + 0.25 * _flow_shown
	draw_circle(center + Vector2(0, drop_height * 0.12), drop_height * 0.55, glow, true, -1.0, true)
	var closed := drop.duplicate()
	closed.append(drop[0])
	draw_polyline(closed, HALO, 4.0, true)
	draw_colored_polygon(drop, Color(PAPER, 0.85).lerp(GOLD, 0.25))
	var top := y - drop_height * 0.5
	var level := lerpf(y + drop_height * 0.5, top, _flow_shown)
	var liquid_rect := PackedVector2Array(
		[
			Vector2(center.x - drop_height, level),
			Vector2(center.x + drop_height, level),
			Vector2(center.x + drop_height, y + drop_height),
			Vector2(center.x - drop_height, y + drop_height),
		]
	)
	for part in Geometry2D.intersect_polygons(drop, liquid_rect):
		draw_colored_polygon(part, GOLD)
	draw_polyline(closed, GOLD_DEEP, 1.5, true)
	# Highlight on the belly.
	draw_circle(
		center + Vector2(-drop_height * 0.1, drop_height * 0.12),
		drop_height * 0.06,
		Color(1, 1, 1, 0.7),
		true,
		-1.0,
		true
	)
	var x0 := center.x + drop_height * 0.5
	var x1 := line_length
	draw_line(Vector2(x0, y), Vector2(x1, y), HALO, flow_thickness + 3.0, true)
	draw_line(Vector2(x0, y), Vector2(x1, y), Color(GOLD_DEEP, 0.55), flow_thickness, true)
	var fill_x := lerpf(x0, x1, _flow_shown)
	if fill_x > x0 + 0.5:
		draw_line(Vector2(x0, y), Vector2(fill_x, y), GOLD, flow_thickness, true)
		draw_line(
			Vector2(x0, y - flow_thickness * 0.25),
			Vector2(fill_x, y - flow_thickness * 0.25),
			Color(1, 0.93, 0.7, 0.6),
			1.0,
			true
		)


func _draw_ink(y: float) -> void:
	var start := Vector2(2.0, y)
	var half := ink_thickness * 0.5
	var whole := stroke_outline(start, line_length, half, taper_length, 0.0, 1.0)
	var closed := whole.duplicate()
	closed.append(whole[0])
	draw_polyline(closed, HALO, 3.5, true)
	var fill := _ink_shown
	# Torn paper where Ink is lost, under everything else.
	if fill < 0.995:
		_draw_torn(start, half, fill)
	if fill > 0.005:
		var inked := stroke_outline(start, line_length, half, taper_length, 0.0, fill)
		draw_colored_polygon(inked, SEPIA)
		# Dry-brush streaks along the stroke.
		for i in 3:
			var off := (float(i) - 1.0) * half * 0.45
			var x_end := (
				minf(start.x + line_length * fill, start.x + line_length - taper_length) - 2.0
			)
			var x_start := start.x + taper_length * (0.6 + 0.3 * i)
			if x_end > x_start:
				draw_line(
					Vector2(x_start, y + off),
					Vector2(x_end, y + off * 0.8),
					Color(SEPIA_STREAK, 0.55),
					1.0,
					true
				)
	# Red flash on the chunk just lost.
	if _flash_left > 0.0 and _flash_from > _ink:
		var red := RED
		red.a = clampf(_flash_left / flash_time, 0.0, 1.0)
		var chunk := stroke_outline(start, line_length, half, taper_length, _ink, _flash_from)
		draw_colored_polygon(chunk, red)
	# Segment nicks, in gold, only on the inked part.
	for r in segment_ratios(_ink_max, segment_size):
		if r < fill:
			var x := start.x + r * line_length
			draw_line(
				Vector2(x + 1.5, y - half + 1.0), Vector2(x - 1.5, y + half - 1.0), GOLD, 1.5, true
			)


func _draw_torn(start: Vector2, half: float, fill: float) -> void:
	var x_cut := start.x + fill * line_length
	var x_end := start.x + line_length
	# A gap narrower than the tear makes a polygon that crosses itself.
	if x_end - x_cut < maxf(2.0, tear_jag * 2.0):
		return
	var h := half * 1.25
	var steps_long := maxi(int((x_end - x_cut) / 6.0), 2)
	var top_edge := torn_edge(
		tear_seed + 1,
		Vector2(x_end, start.y - h),
		Vector2(x_cut, start.y - h),
		tear_jag * 0.5,
		steps_long
	)
	var cut_edge := torn_edge(
		tear_seed, Vector2(x_cut, start.y - h), Vector2(x_cut, start.y + h), tear_jag, 6
	)
	var bottom_edge := torn_edge(
		tear_seed + 2,
		Vector2(x_cut, start.y + h),
		Vector2(x_end, start.y + h),
		tear_jag * 0.5,
		steps_long
	)
	var shape := PackedVector2Array()
	shape.append_array(top_edge)
	shape.append_array(cut_edge.slice(1))
	shape.append_array(bottom_edge.slice(1, bottom_edge.size() - 1))
	var closed := shape.duplicate()
	closed.append(shape[0])
	draw_colored_polygon(shape, TORN_PAPER)
	# Hatching on the bare paper, like the pencil shading of the concept.
	var x := x_cut + 4.0
	while x < x_end - 3.0:
		draw_line(
			Vector2(x, start.y + h * 0.6),
			Vector2(x + 3.0, start.y - h * 0.6),
			Color(SEPIA, 0.18),
			1.0,
			true
		)
		x += 4.0
	draw_polyline(cut_edge, Color(SEPIA, 0.7), 1.0, true)
	draw_polyline(closed, Color(SEPIA, 0.25), 1.0, true)


func _draw_pencil(y: float) -> void:
	var x0 := 4.0
	var x1 := line_length - 6.0
	var fill_x := lerpf(x0, x1, _stamina_shown)
	draw_line(Vector2(x0, y), Vector2(x1, y), HALO, pencil_thickness + 3.0, true)
	# The spent part is only a faint construction line.
	draw_line(Vector2(x0, y), Vector2(x1 + 4.0, y), Color(GRAPHITE, 0.4), 1.0, true)
	if fill_x > x0 + 0.5:
		draw_line(Vector2(x0, y), Vector2(fill_x, y), GRAPHITE, pencil_thickness, true)
		# Grain: two lighter strokes inside the line.
		var grain := Color(0.85, 0.83, 0.8, 0.5)
		draw_line(
			Vector2(x0 + 6.0, y - pencil_thickness * 0.25),
			Vector2(fill_x - 4.0, y - pencil_thickness * 0.2),
			grain,
			1.0,
			true
		)
		draw_line(Vector2(fill_x, y), Vector2(fill_x + 5.0, y), Color(GRAPHITE, 0.7), 1.5, true)
