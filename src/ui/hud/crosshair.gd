## Sling crosshair (piano animazioni e controlli, PR 5): a ring at the centre
## of the screen while Wren aims. It turns red on a creature, gold on a
## breakable part and shows the aim charge as an arc.
class_name Crosshair
extends Control

enum Kind { NONE, CREATURE, WEAK_PART }

const COLORS := {
	Kind.NONE: Color(1.0, 1.0, 1.0, 0.85),
	Kind.CREATURE: Color(0.95, 0.35, 0.3, 0.95),
	Kind.WEAK_PART: Color(1.0, 0.8, 0.25, 1.0),
}

@export var radius: float = 16.0
@export var thickness: float = 2.0

## What the aim points at, set each frame by the HUD.
var kind := Kind.NONE:
	set(value):
		if value != kind:
			kind = value
			queue_redraw()
## Aim charge 0-1, drawn as an arc around the ring.
var charge := 0.0:
	set(value):
		if not is_equal_approx(value, charge):
			charge = value
			queue_redraw()


## The crosshair kind for whatever the aim ray hit. Pure, so tests can check it.
static func kind_for(collider: Object) -> Kind:
	var hurtbox := collider as Hurtbox
	if hurtbox == null:
		return Kind.NONE
	var part := hurtbox.damageable as BreakablePart
	if part != null and not part.is_broken():
		return Kind.WEAK_PART
	return Kind.CREATURE


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _draw() -> void:
	var color: Color = COLORS[kind]
	var c := size * 0.5
	draw_arc(c, radius, 0.0, TAU, 48, Color(0, 0, 0, 0.35), thickness + 2.0, true)
	draw_arc(c, radius, 0.0, TAU, 48, color, thickness, true)
	draw_circle(c, 2.0, color)
	if charge > 0.0:
		var start := -PI / 2.0
		draw_arc(
			c,
			radius + 5.0,
			start,
			start + TAU * charge,
			48,
			color,
			thickness + 1.0,
			true
		)
