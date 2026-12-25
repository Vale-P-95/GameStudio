## Leaves, twigs, clover and moss shoots, one metre long, ground at y = 0.
## Each function gives the point of a sheet at (along, across), both from 0 to 1.
class_name FormePiante
extends RefCounted

const FOGLIE := 12
const RAMETTI := 8
const TRIFOGLI := 8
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


static func _profile(kind: int, along: float) -> float:
	var at := clampf(along, 0.0, 1.0) * 8.0
	var i := mini(int(at), 7)
	return lerpf(PROFILI[kind][i], PROFILI[kind][i + 1], at - i)


## A dry leaf: a fold along the midrib, an arc along its length and edges that roll up.
static func foglia(row: int, _part: int, at: Vector2) -> Vector3:
	var kind := row % 4
	var way := row / 4
	var across := (at.y - 0.5) * 2.0
	var half := _profile(kind, at.x)
	# Dry in three ways: nearly flat, arched, rolled on one side.
	var arc: float = [0.35, 0.95, -0.75][way]
	var fold: float = [0.10, 0.20, 0.16][way]
	var roll: float = [0.35, 0.75, 1.35][way]
	var twist: float = [0.15, -0.45, 0.6][way] * (1.0 if kind % 2 == 0 else -1.0)
	var bow: float = [0.05, -0.07, 0.10][way]
	# Along: an arc of circle of total angle `arc`, so the length does not change.
	var turn := (at.x - 0.5) * arc
	var x := sin(turn) / arc
	# Arched leaves touch with both ends, cupped ones with the middle.
	var y := (1.0 - cos(turn)) / -arc if arc < 0.0 else (cos(turn) - cos(arc * 0.5)) / arc
	# Across: another arc, tighter towards the edge.
	var side := absf(across)
	var angle := fold + roll * side * side * (1.0 if across > 0.0 or way < 2 else 0.35)
	var z := half * side * cos(angle * 0.75) * signf(across)
	var lift := half * side * sin(angle * 0.75)
	lift += 0.012 * sin(at.x * 25.0 + across * 2.0) * side
	var lean := twist * (at.x - 0.5)
	return Vector3(x, y + lift * cos(lean) + z * sin(lean) + 0.03, z * cos(lean) - lift * sin(lean) + bow * sin(at.x * PI))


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


## Clover (three heart-shaped leaflets on each stem) or shoots of moss.
static func trifoglio(row: int, part: int, at: Vector2) -> Vector3:
	var dice := RandomNumberGenerator.new()
	var sprig := part / 3 if part < FOGLIOLINE else part - FOGLIOLINE
	dice.seed = row * 131 + sprig * 17 + 5
	var turn := TAU * (sprig + dice.randf_range(-0.3, 0.3)) / STELI
	var out := dice.randf_range(0.16, 0.36) * (0.35 if sprig == 0 else 1.0)
	var high := dice.randf_range(0.30, 0.55)
	var head := Vector3(cos(turn) * out, high, sin(turn) * out)
	var across := (at.y - 0.5) * 2.0
	if row >= PRIMO_MUSCHIO:
		if part >= FOGLIOLINE:
			return Vector3(0, -0.05, 0) + Vector3(0.001 * across, 0.001 * at.x, 0)
		# Shoots: narrow blades that open from a common foot. The sheet starts at the tip, so the
		# coarsest mesh (one triangle each) keeps a pointed blade.
		dice.seed = row * 131 + part * 29 + 11
		var way := TAU * part / FOGLIOLINE + dice.randf_range(-0.35, 0.35)
		var lean := dice.randf_range(0.10, 0.95)
		var long := dice.randf_range(0.40, 0.78)
		var up := 1.0 - at.x
		var bent := lean + up * 0.7
		var face := Vector3(cos(way), 0, sin(way))
		var foot := face * dice.randf_range(0.02, 0.16)
		var wide := 0.075 * (1.0 - up * up)
		var body := foot + (face * sin(bent) + Vector3.UP * cos(bent)) * long * up
		return body - face.cross(Vector3.UP) * wide * across + Vector3(0, 0.02 * absf(across) - 0.02, 0)
	if part >= FOGLIOLINE:
		var stem := Vector3(head.x * 0.25, -0.03, head.z * 0.25).lerp(head, at.x)
		stem += Vector3(cos(turn + 1.0), 0, sin(turn + 1.0)) * 0.05 * sin(at.x * PI)
		return stem + Vector3(-sin(turn), 0, cos(turn)) * across * 0.012 * (1.0 - at.x * 0.7)
	var leaflet := turn + (part % 3) * TAU / 3.0 + dice.randf_range(-0.2, 0.2)
	var long := dice.randf_range(0.20, 0.27)
	var face := Vector3(cos(leaflet), 0, sin(leaflet))
	var beside := Vector3(-face.z, 0, face.x)
	# A heart: widest at three quarters, with a notch at the end of the midrib.
	var wide := 0.62 * at.x * (1.0 if at.x < 0.75 else 1.0 - (at.x - 0.75) * 1.3)
	var reach := at.x * (1.0 - 0.16 * (1.0 - absf(across)) * at.x)
	var body := head + face * long * reach + beside * long * wide * across
	body.y += long * (0.35 * absf(across) * at.x + 0.25 * at.x - 0.45 * at.x * at.x)
	return body
