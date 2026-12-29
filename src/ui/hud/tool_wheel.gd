## Quick-tool wheel (Valerio chose "inventario strumenti, variante 4, ruota a
## pennini" of assets/art/concept/ui/inventario-strumenti-proposte-2026-12-21.png):
## a compass rose of pen nibs around an ink dot, with one engraved medallion
## per quick-tool slot (up, right, down, left: d-pad or keys 1-4). The slot in
## use glows ink gold, empty slots are faint dashed circles, and the charges
## left are tally marks inside each medallion, never digits.
##
## Shown bottom right only when a tool is pressed or used, then it fades out
## (design/mechanics/meccaniche-di-gioco.md, section 8 "HUD"). It reads the
## player's belt and owns no game state.
class_name ToolWheel
extends Control

## Slot directions, in belt order: up, right, down, left.
const DIRS: Array[Vector2] = [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]
## Diagonal directions of the decorative nibs between the slots.
const DIAGONALS: Array[Vector2] = [
	Vector2(0.70710678, -0.70710678),
	Vector2(0.70710678, 0.70710678),
	Vector2(-0.70710678, 0.70710678),
	Vector2(-0.70710678, -0.70710678),
]
const HALO := Color(0.95, 0.9, 0.8, 0.5)

## Engraved glyphs drawn when a tool has no icon texture, keyed by tool id.
## Coordinates are in a unit box (-1..1, y down). Each stroke is either
## {"line": [x0, y0, x1, y1, ...]} or {"arc": [cx, cy, r, from_deg, to_deg]}.
const GLYPHS := {
	# A wrapped bundle: round sack, cross wrap and a knot on top.
	&"bait":
	[
		{"arc": [0.0, 0.15, 0.6, 0.0, 360.0]},
		{"line": [-0.42, -0.25, 0.42, 0.55]},
		{"line": [0.42, -0.25, -0.42, 0.55]},
		{"line": [-0.12, -0.45, -0.4, -0.8, 0.0, -0.6, 0.4, -0.8, 0.12, -0.45]},
	],
	# A round pot with two curls of smoke.
	&"smoke":
	[
		{"arc": [0.0, 0.2, 0.55, 0.0, 180.0]},
		{"line": [-0.62, 0.2, 0.62, 0.2]},
		{"line": [-0.4, 0.2, -0.4, 0.05, 0.4, 0.05, 0.4, 0.2]},
		{"arc": [-0.12, -0.25, 0.18, 90.0, 270.0]},
		{"arc": [-0.12, -0.61, 0.18, -90.0, 90.0]},
		{"arc": [0.25, -0.3, 0.14, 90.0, 270.0]},
		{"arc": [0.25, -0.58, 0.14, -90.0, 90.0]},
	],
	# A jar with a cork and a cucumber inside.
	&"cucumber":
	[
		{"line": [-0.35, -0.45, -0.45, -0.25, -0.45, 0.7, 0.45, 0.7, 0.45, -0.25, 0.35, -0.45]},
		{"line": [-0.3, -0.45, -0.3, -0.75, 0.3, -0.75, 0.3, -0.45, -0.3, -0.45]},
		{"line": [-0.22, 0.48, 0.18, -0.12, 0.26, -0.04, -0.12, 0.56, -0.22, 0.48]},
	],
	# A rolled strip of cloth with its loose tail.
	&"bandage":
	[
		{"arc": [-0.2, 0.0, 0.48, 0.0, 360.0]},
		{"arc": [-0.2, 0.0, 0.22, 0.0, 360.0]},
		{"line": [-0.2, 0.48, 0.7, 0.48, 0.78, 0.2, 0.18, 0.2]},
	],
	# A sprig: a stem with three pairs of leaves.
	&"remedy":
	[
		{"line": [0.0, 0.75, 0.0, -0.7]},
		{"line": [0.0, 0.4, -0.5, 0.15, 0.0, 0.15, 0.5, 0.15, 0.0, 0.4]},
		{"line": [0.0, 0.0, -0.42, -0.25, 0.0, -0.22, 0.42, -0.25, 0.0, 0.0]},
		{"line": [0.0, -0.38, -0.3, -0.62, 0.0, -0.6, 0.3, -0.62, 0.0, -0.38]},
	],
	# A running noose with its rope end.
	&"snare":
	[
		{"arc": [0.0, 0.2, 0.5, 0.0, 360.0]},
		{"line": [0.0, -0.3, -0.14, -0.45, 0.0, -0.6, 0.14, -0.45, 0.0, -0.3]},
		{"line": [0.0, -0.6, 0.2, -0.85, 0.55, -0.75]},
	],
}
## Glyph for each tool kind, when the id has no glyph of its own.
const KIND_GLYPH := {
	QuickToolData.Kind.BAIT: &"bait",
	QuickToolData.Kind.SMOKE: &"smoke",
	QuickToolData.Kind.OFFERING: &"cucumber",
	QuickToolData.Kind.BANDAGE: &"bandage",
	QuickToolData.Kind.REMEDY: &"remedy",
	QuickToolData.Kind.SNARE: &"snare",
	QuickToolData.Kind.TONIC: &"remedy",
}

## Seconds the wheel stays fully visible after a tool is pressed or used.
@export var hold_time: float = 2.0
## Seconds of the fade in and of the fade out.
@export var fade_in_time: float = 0.15
@export var fade_out_time: float = 0.6
## Distance from the centre to each medallion centre.
@export var slot_distance: float = 66.0
## Radius of a medallion.
@export var medallion_radius: float = 28.0
## Radius of the central compass.
@export var hub_radius: float = 20.0
## Most tally marks drawn under a tool, whatever its charges.
@export var max_tally: int = 5
@export var line_width: float = 1.5

## The belt the wheel draws. Set by `bind()` or directly in tests.
var belt: QuickToolBelt:
	set(value):
		if belt != null and belt.changed.is_connected(_on_belt_changed):
			belt.changed.disconnect(_on_belt_changed)
		belt = value
		if belt != null:
			belt.changed.connect(_on_belt_changed)
		queue_redraw()
## Slot ringed in gold: the last one pressed or used, -1 for none.
var selected := -1:
	set(value):
		if value != selected:
			selected = value
			queue_redraw()
## When true the wheel pops in and out without fading (comfort preset).
var reduce_motion := false

var _player: Player
var _elapsed := INF


## Opacity of the wheel `elapsed` seconds after it was shown: fade in, hold,
## fade out, then 0. A zero fade time switches instantly. Pure, for tests.
static func alpha_at(elapsed: float, fade_in: float, hold: float, fade_out: float) -> float:
	if elapsed < 0.0:
		return 0.0
	if elapsed < fade_in:
		return elapsed / fade_in
	var out_start := fade_in + hold
	if elapsed < out_start:
		return 1.0
	if elapsed < out_start + fade_out:
		return 1.0 - (elapsed - out_start) / fade_out
	return 0.0


## Offset from the wheel centre of a slot's medallion (0 up, 1 right, 2 down,
## 3 left). An invalid slot sits on the centre. Pure, for tests.
static func slot_offset(slot: int, distance: float) -> Vector2:
	if slot < 0 or slot >= DIRS.size():
		return Vector2.ZERO
	return DIRS[slot] * distance


## Tally marks drawn for `charges`, clamped to 0..`max_marks`. Pure, for tests.
static func tally_count(charges: int, max_marks: int) -> int:
	return clampi(charges, 0, maxi(max_marks, 0))


## Glyph strokes for a tool without an icon: its id first, then its kind.
## Empty for a null tool. Pure, for tests.
static func glyph_for(tool: QuickToolData) -> Array:
	if tool == null:
		return []
	if GLYPHS.has(tool.id):
		return GLYPHS[tool.id]
	return GLYPHS.get(KIND_GLYPH.get(tool.kind, &""), [])


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.0


## Starts following `player`: its belt, the slot of the gesture in progress
## and the quick-tool keys, even when a slot is empty.
func bind(player: Player) -> void:
	_player = player
	belt = player.belt
	if belt == null and not player.is_node_ready():
		await player.ready
		belt = player.belt
	reduce_motion = GameSession.accessibility.reduce_camera_motion


## Shows the wheel now and keeps it for `hold_time` seconds.
func reveal() -> void:
	_elapsed = fade_in_time if reduce_motion else 0.0
	queue_redraw()


## True while the wheel is at least partly on screen. For tests.
func is_shown() -> bool:
	return modulate.a > 0.0


func _process(delta: float) -> void:
	if _player != null and _player.tools.slot >= 0 and _player.tools.slot != selected:
		selected = _player.tools.slot
		reveal()
	if is_inf(_elapsed):
		return
	_elapsed += delta
	var fade_out := 0.0 if reduce_motion else fade_out_time
	modulate.a = alpha_at(_elapsed, fade_in_time, hold_time, fade_out)
	if modulate.a <= 0.0 and _elapsed > fade_in_time:
		_elapsed = INF


func _unhandled_input(event: InputEvent) -> void:
	if _player == null:
		return
	for i in DIRS.size():
		if event.is_action_pressed("tool_%d" % (i + 1)):
			selected = i
			reveal()


func _on_belt_changed() -> void:
	queue_redraw()
	if _player != null:
		reveal()


func _draw() -> void:
	var c := size * 0.5
	var ink := UiPalette.SEPIA
	var faint := Color(ink, 0.35)
	# Outer guide ring, dashed like the engraving's construction lines.
	_dashed_circle(c, slot_distance + medallion_radius + 6.0, faint, 1.0, 48)
	# Long nibs past the slots, shorter nibs on the diagonals.
	var reach := slot_distance + medallion_radius + 18.0
	for dir in DIRS:
		_nib(c + dir * (slot_distance + medallion_radius - 2.0), dir, 26.0, 6.0, ink)
	for dir in DIAGONALS:
		_nib(c + dir * hub_radius, dir, reach * 0.62, 6.0, Color(ink, 0.8))
	# Short nibs from the hub to each medallion.
	for dir in DIRS:
		_nib(c + dir * hub_radius, dir, slot_distance - medallion_radius - hub_radius, 4.0, ink)
	_draw_hub(c, ink)
	for slot in DIRS.size():
		_draw_slot(slot, c + slot_offset(slot, slot_distance))


func _draw_hub(c: Vector2, ink: Color) -> void:
	draw_circle(c, hub_radius + 2.0, HALO, true, -1.0, true)
	draw_circle(c, hub_radius, UiPalette.PAPER, true, -1.0, true)
	draw_arc(c, hub_radius, 0.0, TAU, 40, UiPalette.GOLD, line_width + 0.5, true)
	draw_arc(c, hub_radius - 4.0, 0.0, TAU, 40, ink, 1.0, true)
	for dir in DIRS:
		draw_line(c + dir * 5.0, c + dir * (hub_radius - 4.0), ink, 1.0, true)
	draw_circle(c, 4.0, UiPalette.PAPER, true, -1.0, true)
	draw_circle(c, 3.0, ink, true, -1.0, true)


func _draw_slot(slot: int, at: Vector2) -> void:
	var r := medallion_radius
	var tool := belt.tool_at(slot) if belt != null else null
	if tool == null:
		_dashed_circle(at, r, Color(UiPalette.SEPIA, 0.4), 1.0, 20)
		draw_circle(at, 1.5, Color(UiPalette.SEPIA, 0.4), true, -1.0, true)
		return
	var lit := slot == selected
	var charges := belt.charges(slot)
	var ink := UiPalette.SEPIA if charges > 0 else Color(UiPalette.SEPIA, 0.45)
	if lit:
		for i in 3:
			draw_circle(at, r + 7.0 - i * 2.0, Color(UiPalette.GOLD, 0.14), true, -1.0, true)
	draw_circle(at, r, UiPalette.PAPER, true, -1.0, true)
	var ring := UiPalette.GOLD if lit else UiPalette.SEPIA
	draw_arc(at, r, 0.0, TAU, 48, ring, line_width + (1.0 if lit else 0.0), true)
	draw_arc(at, r - 3.0, 0.0, TAU, 48, Color(ring, 0.6), 1.0, true)
	var icon_centre := at + Vector2(0.0, -r * 0.18)
	var icon_size := r * 0.68
	if tool.icon != null:
		var rect := Rect2(icon_centre - Vector2.ONE * icon_size, Vector2.ONE * icon_size * 2.0)
		draw_texture_rect(tool.icon, rect, false, Color(1, 1, 1, ink.a))
	else:
		_draw_glyph(glyph_for(tool), icon_centre, icon_size * 0.95, ink)
	_draw_tally(at + Vector2(0.0, r * 0.62), charges, belt.max_charges(slot), ink)


## Tally marks: one stroke per charge left, spent ones faint, every fifth
## struck across the previous four.
func _draw_tally(at: Vector2, charges: int, per_rest: int, ink: Color) -> void:
	var total := tally_count(maxi(per_rest, charges), max_tally)
	var left := tally_count(charges, max_tally)
	var step := 3.5
	var half := 3.5
	var x0 := at.x - (total - 1) * step * 0.5
	for i in total:
		var x := x0 + i * step
		var colour := ink if i < left else Color(ink, 0.2)
		if i == 4:
			draw_line(
				Vector2(x0 - 1.5, at.y + half),
				Vector2(x0 + 3.0 * step + 1.5, at.y - half),
				colour,
				1.2,
				true
			)
			continue
		draw_line(Vector2(x + 0.6, at.y - half), Vector2(x - 0.6, at.y + half), colour, 1.2, true)


func _draw_glyph(strokes: Array, at: Vector2, scale_px: float, ink: Color) -> void:
	for stroke: Dictionary in strokes:
		if stroke.has("arc"):
			var a: Array = stroke["arc"]
			var centre := at + Vector2(a[0], a[1]) * scale_px
			draw_arc(
				centre, a[2] * scale_px, deg_to_rad(a[3]), deg_to_rad(a[4]), 24, ink, 1.4, true
			)
		elif stroke.has("line"):
			var coords: Array = stroke["line"]
			var points := PackedVector2Array()
			for i in range(0, coords.size() - 1, 2):
				points.append(at + Vector2(coords[i], coords[i + 1]) * scale_px)
			draw_polyline(points, ink, 1.4, true)


## One pen nib from `base` along `dir`: paper inside, ink outline, a slit.
func _nib(base: Vector2, dir: Vector2, length: float, half_width: float, ink: Color) -> void:
	var side := dir.orthogonal()
	var shoulder := base + dir * length * 0.3
	var points := PackedVector2Array(
		[
			base,
			shoulder + side * half_width,
			base + dir * length,
			shoulder - side * half_width,
			base
		]
	)
	draw_colored_polygon(points.slice(0, 4), UiPalette.PAPER)
	draw_polyline(points, HALO, line_width + 2.0, true)
	draw_polyline(points, ink, line_width, true)
	draw_line(base + dir * 2.0, base + dir * (length - 4.0), Color(ink, 0.7), 1.0, true)


func _dashed_circle(at: Vector2, radius: float, colour: Color, width: float, dashes: int) -> void:
	var arc := TAU / dashes
	for i in dashes:
		draw_arc(at, radius, i * arc, i * arc + arc * 0.55, 4, colour, width, true)
