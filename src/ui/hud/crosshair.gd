## Sling crosshair (piano animazioni e controlli, PR 5): a compass star of four
## pen nibs around an ink dot, in the engraving style of the UI (Valerio chose
## proposal 3 of assets/art/concept/ui/mirino-proposte-2026-12-21.png).
## The nib outline turns correction red on a creature and ink gold on a
## breakable part or a harmless target; the nibs close in on the dot as the aim charges.
class_name Crosshair
extends Control

enum Kind { NONE, CREATURE, WEAK_PART }

## UI palette from design/art: sepia ink, correction red, ink gold.
const COLORS := {
	Kind.NONE: Color("2b1d14"),
	Kind.CREATURE: Color("b23a2e"),
	Kind.WEAK_PART: Color("d9a441"),
}
const PAPER := Color("f2e6cb")
const HALO := Color(0.95, 0.9, 0.8, 0.45)

## Distance from the centre to each nib tip, at no charge.
@export var radius: float = 26.0
## Distance from the centre to each nib base, at no charge and at full charge.
@export var gap_open: float = 7.0
@export var gap_closed: float = 3.0
## Half width of a nib at its shoulder.
@export var nib_width: float = 4.5
@export var thickness: float = 1.5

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
	if collider is SlingTarget:
		return Kind.WEAK_PART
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


## Inner end of each nib for a given charge: the nibs close in as it fills.
func nib_gap(at_charge: float) -> float:
	return lerpf(gap_open, gap_closed, clampf(at_charge, 0.0, 1.0))


## The outline of one nib pointing along `dir`, as a closed polygon.
func nib_points(center: Vector2, dir: Vector2, gap: float) -> PackedVector2Array:
	var side := dir.orthogonal()
	var shoulder := center + dir * (gap + (radius - gap) * 0.3)
	return PackedVector2Array(
		[
			center + dir * gap,
			shoulder + side * nib_width,
			center + dir * radius,
			shoulder - side * nib_width,
		]
	)


func _draw() -> void:
	var ink: Color = COLORS[kind]
	var c := size * 0.5
	var gap := nib_gap(charge)
	draw_circle(c, radius * 0.45, Color(HALO, HALO.a * 0.5), true, -1.0, true)
	for dir: Vector2 in [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]:
		var nib := nib_points(c, dir, gap)
		draw_colored_polygon(nib, PAPER)
		var outline := nib.duplicate()
		outline.append(nib[0])
		draw_polyline(outline, HALO, thickness + 2.0, true)
		draw_polyline(outline, ink, thickness, true)
		# Engraved slit down the middle of the nib.
		draw_line(c + dir * (gap + 1.5), c + dir * (radius - 4.0), ink, 1.0, true)
	draw_circle(c, 3.0, PAPER, true, -1.0, true)
	draw_circle(c, 2.2, ink, true, -1.0, true)
