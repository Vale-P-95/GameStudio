# PROTOTYPE - NOT FOR PRODUCTION
## What grows on a surface: the shape of one element and how it lies on the others. All lengths
## are fractions of the length of the element, unless said otherwise. Every number to tune is here.
class_name ElementSpec
extends Resource

## CELL = outlines read from a .celle file, the others are drawn by formulas.
enum Kind { SCALE, SHINGLE, FEATHER, CELL }

@export var kind := Kind.SCALE
## Length of an element over the distance between two rows: 2 = each point is covered twice.
@export var overlap := 2.2
## Width of an element over the distance to its neighbour in the row.
@export var width_fill := 1.12
## Height of the edge over the element beneath: what makes the elements stand on one another.
@export var clearance := 0.055
## Bulge of the middle, and height and half width of the ridge along it.
@export var crown := 0.05
@export var keel := 0.05
@export var keel_width := 0.22
## Fine relief that lives only in the shape map (growth rings, wood grain, barbs).
@export var detail := 0.0032
## How much a stiff element follows a surface that curves away (1 = moulded on it).
@export_range(0.0, 1.0) var flex := 0.75
## Limits of the stretch taken into account at the joints (1 = rest).
@export var stretch_limits := Vector2(0.4, 1.8)
## Random differences: length, direction (radians), lift.
@export var jitter := Vector3(0.10, 0.05, 0.18)
## How much of the colour is one per element (the rest follows the host texture point by point).
@export_range(0.0, 1.0) var own_colour := 0.55
@export var roughness := 0.55
## Share of the cavity shading that also darkens direct light.
@export_range(0.0, 1.0) var cavity := 0.55

@export_group("Cells")
## Height of the edge at the root and at the tip, bulge of the middle.
@export var rise := Vector3(0.025, 0.10, 0.04)
## Size of a grown element over its cell: root, tip, sides; share of the width lost at the tip. The tip
## lies on the next row, as slates do.
@export var cover := Vector4(1.0, 1.0, 1.0, 0.0)
## Shade where the row above stands over the root, and in the gaps.
@export_range(0.0, 1.0) var gap_shade := 0.25
## Most difference of lightness between two elements.
@export_range(0.0, 0.5) var tone := 0.0
## Share of the radius where the edge starts to fall, and the four rings of the mesh.
@export var edge_from := 0.78
## Depth of the rim under the skin: more for boards that bridge steps.
@export var sink := 0.03
@export var rings := Vector4(0.45, 0.8, 0.93, 1.0)


## Slope of an element at rest: it leans on the row beneath, one pitch further.
func rest_tilt() -> float:
	return clearance * overlap


## Half width of the outline at `z` (0 root, 1 tip), 1 = widest.
func outline(z: float) -> float:
	match kind:
		Kind.SCALE:
			if z < 0.45:
				return lerpf(0.86, 1.0, smoothstep(0.0, 0.45, z))
			return pow(maxf(0.0, 1.0 - pow((z - 0.45) / 0.55, 2.3)), 0.62)
		Kind.FEATHER:
			if z < 0.55:
				return lerpf(0.55, 1.0, smoothstep(0.0, 0.55, z))
			return pow(maxf(0.0, 1.0 - pow((z - 0.55) / 0.45, 2.4)), 0.6)
	return lerpf(0.985, 1.0, z)


## Height of the upper face at `across` (-1..1 of the outline) and `z`, without the slope at rest.
func height(across: float, z: float, fine: bool) -> float:
	var a := absf(across)
	var h := 0.0
	match kind:
		Kind.SCALE:
			h = crown * (1.0 - a * a) + clearance * 0.5 * (1.0 - pow(a, 8.0)) * (1.0 - pow(z, 14.0))
			var ridge := maxf(0.0, 1.0 - a / keel_width)
			h += keel * ridge * ridge * (3.0 - 2.0 * ridge) * smoothstep(0.1, 0.6, z) * (1.0 - pow(z, 6.0))
			if fine:
				# Growth rings: ovals around a point under the row above, wider towards the edge.
				var r := Vector2(across * 0.62, (z - 0.3) / 0.7).length()
				h += detail * sin(r * r * 5.0 * TAU) * smoothstep(0.1, 0.4, r) * smoothstep(1.02, 0.85, r)
		Kind.SHINGLE:
			h = clearance * (1.0 - smoothstep(0.965, 1.0, a)) * (1.0 - smoothstep(0.965, 1.0, z))
			h += crown * sin(across * 5.0 + 1.0) * 0.3
			if fine:
				var x := across * 11.0 + sin(z * 5.0) * 0.5
				h += detail * (sin(x * 3.1) + 0.7 * sin(x * 7.3 + z * 2.0) + 0.5 * sin(x * 13.7 - z * 3.0))
		Kind.FEATHER:
			h = crown * (1.0 - a * a) + clearance * 0.3 * (1.0 - pow(a, 6.0)) * (1.0 - pow(z, 10.0))
			var shaft := maxf(0.0, 1.0 - a / keel_width)
			h += keel * shaft * shaft * (1.0 - z)
			if fine:
				h += detail * sin((z * 1.0 - a * 0.35) * 26.0 * TAU) * (1.0 - shaft)
	return h


## Places of the 9 columns (-1..1) and of the 9 rows (0..1) of the finest mesh. The coarser ones
## keep one line in two, then one in four, so every vertex has a place to go to.
func columns() -> PackedFloat32Array:
	if kind == Kind.SHINGLE:
		return [-1.0, -0.985, -0.965, -0.5, 0.0, 0.5, 0.965, 0.985, 1.0]
	return [-1.0, -0.82, -0.55, -0.2, 0.0, 0.2, 0.55, 0.82, 1.0]


## See `columns`.
func rows() -> PackedFloat32Array:
	if kind == Kind.SHINGLE:
		return [0.0, 0.3, 0.6, 0.8, 0.965, 0.975, 0.985, 0.992, 1.0]
	return [0.0, 0.22, 0.45, 0.6, 0.72, 0.82, 0.9, 0.96, 1.0]


## Scales of the back of a creature.
static func scale() -> ElementSpec:
	return ElementSpec.new()


## Split wooden shingles.
static func shingle() -> ElementSpec:
	var one := ElementSpec.new()
	one.kind = Kind.SHINGLE
	one.overlap = 2.4
	one.width_fill = 0.97
	one.clearance = 0.05
	one.crown = 0.012
	one.detail = 0.0014
	one.flex = 0.3
	one.jitter = Vector3(0.12, 0.02, 0.15)
	one.own_colour = 0.6
	one.roughness = 0.88
	return one


## Contour feathers.
static func feather() -> ElementSpec:
	var one := ElementSpec.new()
	one.kind = Kind.FEATHER
	one.overlap = 3.0
	one.width_fill = 1.5
	one.clearance = 0.03
	one.crown = 0.07
	one.keel = 0.018
	one.keel_width = 0.09
	one.detail = 0.0035
	one.flex = 1.0
	one.jitter = Vector3(0.18, 0.12, 0.5)
	one.roughness = 0.7
	return one


## Horny scales in the cells painted on a skin.
static func painted_scale() -> ElementSpec:
	var one := ElementSpec.new()
	one.kind = Kind.CELL
	one.overlap = 1.0
	one.width_fill = 1.0
	one.jitter = Vector3.ZERO
	one.keel = 0.0
	one.detail = 0.0
	return one


## Living hide: the scales overlap in rows, thin at the root and raised at the tip.
static func hide() -> ElementSpec:
	var one := ElementSpec.painted_scale()
	one.rise = Vector3(0.03, 0.14, 0.02)
	one.edge_from = 0.92
	one.rings = Vector4(0.45, 0.8, 0.94, 1.0)
	one.cover = Vector4(1.1, 1.38, 1.2, 0.15)
	one.keel = 0.045
	one.keel_width = 0.34
	one.detail = 0.0012
	one.gap_shade = 0.65
	one.tone = 0.12
	return one


## Split boards in the cells painted on a roof.
static func painted_shake() -> ElementSpec:
	var one := ElementSpec.painted_scale()
	one.rise = Vector3(0.012, 0.085, 0.006)
	one.sink = 0.2
	one.edge_from = 0.95
	one.rings = Vector4(0.5, 0.95, 0.985, 1.0)
	one.flex = 0.0
	one.roughness = 0.9
	return one
