# PROTOTYPE - NOT FOR PRODUCTION
## Leaves, twigs, clover and moss shoots, one metre long, ground at y = 0.
## Each function gives the point of a sheet at (along, across), both from 0 to 1.
class_name FormePiante
extends RefCounted

const FOGLIE := 24
const RAMETTI := 8
const TRIFOGLI := 10
const PAGLIE := 10
## Stalks of a pinch of straw.
const GAMBI := 4
## Leaflets and stems of a tuft.
const FOGLIOLINE := 15
const STELI := 5
## Tufts from this row on are shoots of moss and grass.
const PRIMO_MUSCHIO := 4

## Half width along the leaf, at nine stations: beech, willow, oak, aspen.
const PROFILI: Array[Array] = [
	[0.0, 0.018, 0.16, 0.255, 0.285, 0.255, 0.185, 0.09, 0.0],
	[0.0, 0.016, 0.075, 0.115, 0.13, 0.12, 0.09, 0.045, 0.0],
	[0.0, 0.020, 0.13, 0.105, 0.24, 0.165, 0.29, 0.20, 0.0],
	[0.0, 0.014, 0.23, 0.36, 0.38, 0.33, 0.24, 0.12, 0.0],
]


## How a leaf dried, six ways: arc along its length (rad), fold at the midrib, roll of the edges,
## twist, sideways bow, share of the roll on the far half, part of the far half torn away.
const MODI: Array[Array] = [
	[0.45, 0.16, 0.55, 0.25, 0.05, 1.0, 0.0],
	[1.35, 0.30, 1.05, -0.55, -0.08, 0.8, 0.0],
	[-1.15, 0.22, 1.45, 0.80, 0.10, 0.45, 0.0],
	[0.90, 0.10, 2.50, 0.35, 0.12, 0.9, 0.0],
	[-0.65, 0.50, 0.70, -0.90, -0.12, 1.3, 0.0],
	[0.70, 0.12, 0.90, 0.60, -0.04, 0.6, 0.75],
]


static func _profile(kind: int, along: float) -> float:
	var at := clampf(along, 0.0, 1.0) * 8.0
	var i := mini(int(at), 7)
	var wide := lerpf(PROFILI[kind][i], PROFILI[kind][i + 1], at - i)
	if kind == 2 and along > 0.15:
		# Oak: rounded lobes, deeper towards the middle.
		wide = 0.27 * pow(sin(PI * pow((along - 0.12) / 0.88, 1.25)), 0.55) * (0.74 + 0.30 * sin(along * 24.0 + 1.2))
	return maxf(wide, 0.0)


## A dry leaf: a fold along the midrib, an arc along its length, edges that roll up, and between
## two veins the blade that swells.
static func foglia(row: int, _part: int, at: Vector2) -> Vector3:
	var kind := row % 4
	var way: Array = MODI[row / 4]
	var hand := 1.0 if (kind + row / 4) % 2 == 0 else -1.0
	var across := (at.y - 0.5) * 2.0
	var side := absf(across)
	var half := _profile(kind, at.x)
	if across * hand < 0.0:
		half *= 1.0 - float(way[6]) * smoothstep(0.42, 0.60, at.x) * (0.8 + 0.2 * sin(at.x * 60.0))
	# Along: an arc of circle, tighter at the tip, so the length does not change.
	var arc: float = way[0]
	var t := at.x - 0.5
	var turn := t * arc * (1.0 + 0.5 * t)
	var x := sin(turn) / arc
	var y := (1.0 - cos(turn)) / -arc if arc < 0.0 else (cos(turn) - cos(arc * 0.5)) / arc
	# Across: another arc. An arc of angle `roll` and length 1 seen as sine and cosine.
	var roll: float = maxf(way[2] * (1.0 if across * hand > 0.0 else way[5]) * (0.55 + 0.9 * at.x), 0.05)
	var angle: float = way[1]
	var out := (sin(angle + roll * side) - sin(angle)) / roll
	var lift := (cos(angle) - cos(angle + roll * side)) / roll
	var z := half * out * signf(across)
	var rise := half * lift
	rise += 0.016 * sin(at.x * 27.0 - side * 3.5 + row) * side * minf(half * 6.0, 1.0)
	var lean: float = way[3] * hand * t
	# The stalk lifts or drops on its own.
	y += 0.05 * smoothstep(0.16, 0.0, at.x) * hand
	return Vector3(x, y + rise * cos(lean) + z * sin(lean) + 0.03, z * cos(lean) - rise * sin(lean) + way[4] * sin(at.x * PI))


## A twig: a stem that bends at its knots and two shorter shoots.
static func rametto(row: int, part: int, at: Vector2) -> Vector3:
	var turn := -at.y * TAU
	var along := at.x
	var middle := _twig_line(row, part, along)
	var ahead := _twig_line(row, part, along + 0.02)
	var behind := _twig_line(row, part, along - 0.02)
	var way := (ahead - behind).normalized()
	var side := way.cross(Vector3.UP).normalized()
	var up := side.cross(way)
	var thick := (0.030 if part == 0 else 0.017) * (1.0 - 0.72 * along) + 0.002
	# Knots: the stem swells where a shoot leaves.
	if part == 0:
		thick *= 1.0 + 0.45 * exp(-pow((along - 0.36) * 16.0, 2.0)) + 0.4 * exp(-pow((along - 0.63) * 16.0, 2.0))
	if along >= 0.999:
		thick = 0.0
	return middle + (side * cos(turn) + up * sin(turn)) * thick


static func _twig_line(row: int, part: int, along: float) -> Vector3:
	var s := float(row) * 2.399
	if part == 0:
		return Vector3(
			along - 0.5,
			0.018 + 0.05 * absf(sin(along * 4.0 + s)) * along,
			0.09 * sin(along * 3.1 + s) + 0.03 * sin(along * 9.0 + s * 2.0) - 0.09 * sin(s + 1.5)
		)
	var start := _twig_line(row, 0, 0.36 if part == 1 else 0.63)
	var hand := 1.0 if (part + row) % 2 == 0 else -1.0
	var long := (0.34 if part == 1 else 0.24) * (0.8 + 0.4 * absf(sin(s * 3.0)))
	var spread := 0.75 + 0.25 * sin(s + part)
	return start + Vector3(
		cos(spread) * long * along, long * (0.22 * along + 0.10 * sin(along * 3.0)), hand * long * (sin(spread) * along - 0.12 * along * along)
	)


## Half width of a clover leaflet at five stations: widest near the end, where it is notched.
const CUORE: Array[float] = [0.02, 0.17, 0.35, 0.46, 0.32]


## Clover (three heart-shaped leaflets on each stem) or blades of short grass.
static func trifoglio(row: int, part: int, at: Vector2) -> Vector3:
	var dice := RandomNumberGenerator.new()
	var across := (at.y - 0.5) * 2.0
	if row >= PRIMO_MUSCHIO:
		return _blade(row, part, at, across, dice)
	var sprig := part / 3 if part < FOGLIOLINE else part - FOGLIOLINE
	dice.seed = row * 131 + sprig * 17 + 5
	var turn := TAU * (sprig + dice.randf_range(-0.35, 0.35)) / STELI
	var out := dice.randf_range(0.14, 0.46) * (0.35 if sprig == 0 else 1.0)
	var high := dice.randf_range(0.26, 0.62) * (1.0 - out * 0.5)
	var size := dice.randf_range(0.14, 0.215)
	var tip_x := dice.randf_range(-0.35, 0.35)
	var tip_z := dice.randf_range(-0.35, 0.35)
	var head := Vector3(cos(turn) * out, high, sin(turn) * out)
	if part >= FOGLIOLINE:
		var stem := Vector3(head.x * 0.2, -0.03, head.z * 0.2).lerp(head, at.x)
		stem += Vector3(cos(turn + 1.0), 0, sin(turn + 1.0)) * 0.06 * sin(at.x * PI)
		stem.y += 0.10 * sin(at.x * PI)
		return stem + Vector3(-sin(turn), 0, cos(turn)) * across * 0.011 * (1.0 - at.x)
	dice.seed = row * 577 + part * 61 + 3
	var leaflet := turn + (part % 3) * TAU / 3.0 + dice.randf_range(-0.22, 0.22)
	var long := size * dice.randf_range(0.88, 1.1)
	var rise := dice.randf_range(-0.05, 0.55)
	var face := Vector3(cos(leaflet), 0, sin(leaflet))
	var beside := Vector3(-face.z, 0, face.x)
	var s := clampf(at.x, 0.0, 1.0) * 4.0
	var i := mini(int(s), 3)
	var wide := lerpf(CUORE[i], CUORE[i + 1], s - i)
	var side := absf(across)
	var reach := at.x * (1.0 - 0.20 * (1.0 - side) * at.x * at.x)
	# A shallow gutter along the midrib whose edges turn down again, and a tip that droops.
	var up := long * (rise * at.x - 0.42 * at.x * at.x + (0.34 * side - 0.22 * side * side) * wide * 2.0)
	var body := head + face * long * reach + beside * long * wide * across
	body.y += up + (body.x - head.x) * tip_x + (body.z - head.z) * tip_z
	return body


# Blades that open from a common foot. The sheet starts at the tip, so the coarsest mesh (one
# triangle each) keeps a pointed blade.
static func _blade(row: int, part: int, at: Vector2, across: float, dice: RandomNumberGenerator) -> Vector3:
	dice.seed = row * 131 + part * 29 + 11
	var way := dice.randf() * TAU
	# A lawn is not a rosette: most blades stand, a few lie down.
	var lean := pow(dice.randf(), 1.6) * 0.95 + 0.04
	var long := dice.randf_range(0.34, 1.05) * (0.7 if part >= FOGLIOLINE else 1.0)
	var droop := dice.randf_range(0.25, 1.25)
	var up := 1.0 - at.x
	var face := Vector3(cos(way), 0, sin(way))
	var foot := face * dice.randf_range(0.0, 0.34)
	foot = foot.rotated(Vector3.UP, dice.randf_range(-1.2, 1.2))
	var wide := 0.034 * (1.0 - up * up * up) * (0.7 + 0.3 * up)
	if part >= FOGLIOLINE:
		# The net of these sheets ends in a point: so must the shape, or a coarser mesh loses a piece.
		wide *= smoothstep(0.0, 0.3, up)
	var bent := lean + up * droop * 0.5
	var body := foot + (face * sin(bent) + Vector3.UP * cos(bent)) * long * up
	return body - face.cross(Vector3.UP) * wide * across + Vector3(0, 0.012 * absf(across) - 0.03, 0)


## Straw: from one to four broken stalks that fell together, flattened tubes with a bend at a
## knot; from the seventh row on one of them is broken and its end sticks up.
static func paglia(row: int, part: int, at: Vector2) -> Vector3:
	var dice := RandomNumberGenerator.new()
	dice.seed = row * 197 + part * 43 + 7
	# The missing ones shrink to a point in the ground.
	if part > [0, 1, 1, 2, 2, 3, 3, 0, 1, 2][row]:
		return Vector3(0, -0.02, 0)
	var way := dice.randfn(0.0, 0.42)
	var long := dice.randf_range(0.45, 1.0) if part > 0 else 1.0
	var middle := Vector3(dice.randf_range(-0.22, 0.22), 0.0, dice.randf_range(-0.16, 0.16)) if part > 0 else Vector3.ZERO
	var bend := dice.randf_range(-0.30, 0.30)
	var knot := dice.randf_range(0.42, 0.7)
	var up := dice.randf_range(0.25, 0.55) if row >= 7 and part == 0 else 0.03
	var along := (at.x - 0.5) * long
	var past := maxf(at.x - knot, 0.0) * long
	var turn := -at.y * TAU
	var face := Vector3(cos(way), 0, sin(way))
	var side := Vector3(-face.z, 0, face.x)
	var wide := 0.017 * (1.0 - 0.45 * at.x) + 0.002
	if at.x >= 0.999:
		wide = 0.0
	var body := middle + face * along + side * past * bend + Vector3.UP * (past * up + 0.012 + 0.008 * part)
	return body + side * cos(turn) * wide + Vector3.UP * sin(turn) * wide * 0.55
