## The sling ammunition loaded now: an engraved medallion in the style of the
## quick-tool wheel, with tally marks for the shots left (never digits) and
## the key that changes it. River stones never run out and have no tallies.
##
## Shown at the bottom right, beside the wheel, while Wren aims and for a
## moment after the ammunition changes. While Wren aims, a line above it says
## how to throw and how to put the sling away. It owns no game state.
class_name SlingAmmoBadge
extends Control

## Seconds the badge stays after the ammunition changed.
@export var hold_time: float = 2.0
@export var fade_time: float = 0.25
@export var medallion_radius: float = 34.0
## Most tally marks on one row; more shots go on a second row.
@export var row: int = 10

var pouch: SlingPouch:
	set(value):
		if pouch != null:
			pouch.changed.disconnect(queue_redraw)
			pouch.selected.disconnect(_on_selected)
		pouch = value
		if pouch != null:
			pouch.changed.connect(queue_redraw)
			pouch.selected.connect(_on_selected)
		queue_redraw()

var _player: Player
var _hold_left := 0.0
var _name: Label
var _keys: Label


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	modulate.a = 0.0
	_name = _line(Control.PRESET_BOTTOM_WIDE, 16)
	_name.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_keys = _line(Control.PRESET_CENTER_TOP, 20)
	_keys.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_keys.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_keys.offset_top = -14.0
	_keys.offset_bottom = -14.0


## Starts following `player` and its pouch.
func bind(player: Player) -> void:
	_player = player
	if player.pouch == null and not player.is_node_ready():
		await player.ready
	pouch = player.shooter.pouch()
	player.weapon_changed.connect(func(_w: Weapon) -> void: pouch = player.shooter.pouch())


## True while the badge is at least partly on screen. For tests.
func is_shown() -> bool:
	return modulate.a > 0.0


## The line that says how to throw ("" while Wren is not aiming). For tests.
func keys_text() -> String:
	return _keys.text if _keys.visible else ""


## Tally marks to draw for `shots`: how many on each row. Pure, for tests.
static func tally_rows(shots: int, per_row: int) -> Array[int]:
	var out: Array[int] = []
	while shots > 0:
		out.append(mini(shots, per_row))
		shots -= per_row
	return out


func _process(delta: float) -> void:
	_hold_left = maxf(_hold_left - delta, 0.0)
	var wanted := _hold_left > 0.0 or (_player != null and _player.is_aiming())
	_keys.visible = _player != null and _player.is_aiming()
	if _keys.visible:
		var keys := [HintData.key_label(&"sling"), HintData.key_label(&"block")]
		_keys.text = tr("HUD.SLING.AIM_KEYS").format(keys)
	var speed := delta / maxf(fade_time, 0.01)
	if GameSession.accessibility.reduce_camera_motion:
		speed = 1.0
	modulate.a = move_toward(modulate.a, 1.0 if wanted else 0.0, speed)
	if wanted and pouch != null and pouch.current() != null:
		var key := HintData.key_label(&"sling_ammo")
		_name.text = "[%s] %s" % [key, tr(pouch.current().name_key)]


func _line(preset: Control.LayoutPreset, font_size: int) -> Label:
	var label := Label.new()
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	label.add_theme_color_override("font_outline_color", UiPalette.PAPER)
	label.add_theme_constant_override("outline_size", 6)
	label.add_theme_font_size_override("font_size", font_size)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.set_anchors_and_offsets_preset(preset)
	add_child(label)
	return label


func _on_selected(_ammo: SlingAmmoData) -> void:
	_hold_left = hold_time
	queue_redraw()


func _draw() -> void:
	var ammo := pouch.current() if pouch != null else null
	if ammo == null:
		return
	var r := medallion_radius
	var at := Vector2(size.x * 0.5, r + 8.0)
	for i in 3:
		draw_circle(at, r + 7.0 - i * 2.0, Color(UiPalette.GOLD, 0.14), true, -1.0, true)
	draw_circle(at, r, UiPalette.PAPER, true, -1.0, true)
	draw_arc(at, r, 0.0, TAU, 48, UiPalette.GOLD, 2.5, true)
	draw_arc(at, r - 3.0, 0.0, TAU, 48, Color(UiPalette.GOLD, 0.6), 1.0, true)
	var shots := pouch.count(ammo)
	_draw_balls(at + Vector2(0.0, -r * 0.2 if shots > 0 else 0.0), r * 0.3, ammo)
	var rows := tally_rows(shots, row)
	for i in rows.size():
		_draw_tally(at + Vector2(0.0, r * 0.42 + i * 9.0), rows[i])


## Three balls in the ammunition's own colour, inked like an engraving; a
## marking kind has a splash behind them.
func _draw_balls(at: Vector2, ball: float, ammo: SlingAmmoData) -> void:
	if ammo.marks():
		MapSketch.draw_blot(self, at, ball * 2.3, Color(ammo.colour, 0.45), hash(ammo.id))
	for offset: Vector2 in [Vector2(-0.95, 0.45), Vector2(0.95, 0.45), Vector2(0.0, -0.75)]:
		var c := at + offset * ball
		draw_circle(c, ball, ammo.colour, true, -1.0, true)
		draw_circle(c, ball, UiPalette.SEPIA, false, 1.4, true)
		draw_arc(c, ball * 0.62, deg_to_rad(10), deg_to_rad(100), 10, UiPalette.SEPIA, 1.0, true)
		draw_circle(
			c + Vector2(-0.35, -0.35) * ball, ball * 0.18, UiPalette.PAPER, true, -1.0, true
		)


func _draw_tally(at: Vector2, marks: int) -> void:
	var step := 4.0
	var x0 := at.x - (marks - 1) * step * 0.5
	for i in marks:
		var x := x0 + i * step
		draw_line(
			Vector2(x + 0.6, at.y - 3.5), Vector2(x - 0.6, at.y + 3.5), UiPalette.SEPIA, 1.3, true
		)
