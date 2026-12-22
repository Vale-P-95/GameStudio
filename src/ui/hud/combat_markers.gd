## Screen marks of a fight (design/mechanics/piano-sistema-combattimento.md, B4):
## a ring on the locked part, and at the screen edge an arc for every attack
## that starts out of view (I-98), with the colour and shape of its tell.
class_name CombatMarkers
extends Control

const EDGE_MARGIN := 56.0
## Extra room at the bottom, above the key hints.
const HINT_CLEARANCE := 110.0
const ARC_RADIUS := 44.0
const ARC_SPAN := deg_to_rad(80.0)

var player: Player


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)


func _process(_delta: float) -> void:
	queue_redraw()


## Screen direction (x right, y down) toward a point given in camera space.
## A point behind the camera goes to the lower edge, on its side.
static func edge_direction(local: Vector3) -> Vector2:
	var direction := Vector2(local.x, -local.y if local.z < 0.0 else local.z)
	return direction.normalized() if direction.length() > 0.001 else Vector2.DOWN


## Where on the screen edge (inside the margin) `direction` from the centre lands.
static func edge_point(direction: Vector2, screen: Vector2, margin: float) -> Vector2:
	var half := screen * 0.5 - Vector2(margin, margin)
	var scale_x := half.x / absf(direction.x) if absf(direction.x) > 0.001 else INF
	var scale_y := half.y / absf(direction.y) if absf(direction.y) > 0.001 else INF
	return screen * 0.5 + direction * minf(scale_x, scale_y)


## Attacks aimed at Wren that are not on screen now: {direction, parryable}.
func hidden_attacks() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var camera := get_viewport().get_camera_3d()
	if player == null or camera == null or not GameSession.accessibility.offscreen_indicator:
		return out
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature == null or not creature.is_attacking() or creature.target() != player:
			continue
		var at := creature.get_lock_on_point()
		if camera.is_position_in_frustum(at):
			continue
		var direction := edge_direction(camera.to_local(at))
		out.append({"direction": direction, "parryable": creature.current_attack.parryable})
	return out


func _draw() -> void:
	_draw_part_mark()
	for attack in hidden_attacks():
		var direction: Vector2 = attack["direction"]
		var at := edge_point(direction, size - Vector2(0, HINT_CLEARANCE), EDGE_MARGIN)
		_draw_tell(at, direction.angle(), attack["parryable"])


func _draw_part_mark() -> void:
	var camera := get_viewport().get_camera_3d()
	if player == null or camera == null or player.lock_on.locked_part() == null:
		return
	var point := player.lock_on.target_point()
	if camera.is_position_behind(point):
		return
	var at := camera.unproject_position(point)
	draw_arc(at, 15.0, 0.0, TAU, 32, UiPalette.PAPER, 6.0, true)
	draw_arc(at, 15.0, 0.0, TAU, 32, UiPalette.LIVING_INK, 2.5, true)


## White and smooth (double arc) can be parried; red ink with three spikes
## must be dodged.
func _draw_tell(at: Vector2, angle: float, parryable: bool) -> void:
	var centre := at - Vector2.from_angle(angle) * ARC_RADIUS
	var from := angle - ARC_SPAN * 0.5
	var to := angle + ARC_SPAN * 0.5
	var color := Creature.TELEGRAPH_PARRYABLE if parryable else Creature.TELEGRAPH_DODGE
	var outline := UiPalette.SEPIA if parryable else UiPalette.PAPER
	draw_arc(centre, ARC_RADIUS, from, to, 24, outline, 17.0, true)
	draw_arc(centre, ARC_RADIUS, from, to, 24, color, 10.0, true)
	if parryable:
		draw_arc(centre, ARC_RADIUS - 13.0, from, to, 24, outline, 5.0, true)
		draw_arc(centre, ARC_RADIUS - 13.0, from, to, 24, color, 2.5, true)
		return
	for spike: float in [-0.5, 0.0, 0.5]:
		var out := Vector2.from_angle(angle + ARC_SPAN * spike * 0.8)
		var side := out.orthogonal() * 7.0
		var base := centre + out * (ARC_RADIUS + 4.0)
		var points := PackedVector2Array([base + side, base + out * 18.0, base - side])
		draw_colored_polygon(points, color)
