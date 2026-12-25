# PROTOTYPE - NOT FOR PRODUCTION
## Stones, round pebbles, clods and bark chips: surfaces over a diamond of parameters
## (0 = top, |x|+|y| = 1 the rim, under the ground). One metre wide, ground at y = 0.
class_name FormeSassi
extends RefCounted

## Rows: 0-9 broken stones, 10-13 pebbles, 14-17 clods, 18-21 bark, 22-25 flakes of dry clay, 26 a flat
## disc that the shader lays on a heap.
const RIGHE := 27
const DISCO := 26
const PRIMO_CIOTTOLO := 10
const PRIMA_ZOLLA := 14
const PRIMA_CORTECCIA := 18
const PRIMA_SCAGLIA := 22
const FACES := 11
## Width of the rounded edge between two faces of a stone.
const EDGE := 0.018

static var _cuts: Dictionary[int, PackedVector3Array] = {}


## Point of the surface of shape `row` at `at`.
static func punto(row: int, _part: int, at: Vector2) -> Vector3:
	var out := absf(at.x) + absf(at.y)
	var turn := 0.0
	# Angle along the sides of the diamond, so that the vertices are evenly spread.
	if out > 1e-6:
		var quarter := absf(at.y) / out * PI * 0.5
		turn = atan2(sin(quarter) * signf(at.y), cos(quarter) * signf(at.x))
	if row == DISCO:
		return Vector3(cos(turn), 0.0, sin(turn)) * out * 0.5
	if row >= PRIMA_SCAGLIA:
		return _flake(row, out, turn)
	if row >= PRIMA_CORTECCIA:
		return _bark(row, out, turn)
	var polar := out * FormeMinute.DOME_REACH
	var way := Vector3(sin(polar) * cos(turn), cos(polar), sin(polar) * sin(turn))
	if row >= PRIMA_ZOLLA:
		return _clod(row, way)
	if row >= PRIMO_CIOTTOLO:
		var soft := 1.0 + 0.10 * _swell(way * 1.3, row) + 0.03 * _swell(way * 3.1, row + 5)
		return Vector3(way.x * 0.5, way.y * 0.30, way.z * 0.40) * soft + Vector3(0, 0.03, 0)
	# A stone broken by planes: the nearest cut wins, with a rounded passage between two.
	var cuts := _cuts_of(row)
	var sum := 0.0
	for cut in cuts:
		var far := cut.length()
		var facing := way.dot(cut / far)
		if facing > 0.02:
			sum += exp(-(far / facing) / EDGE)
	var radius := -EDGE * log(maxf(sum, 1e-30))
	radius = minf(radius, 0.66)
	radius *= 1.0 + 0.018 * _swell(way * 4.0, row)
	return Vector3(way.x, way.y * 0.82 + 0.04, way.z * 0.86) * radius


static func _cuts_of(row: int) -> PackedVector3Array:
	if _cuts.has(row):
		return _cuts[row]
	var dice := RandomNumberGenerator.new()
	dice.seed = 7121 + row * 977
	var cuts := PackedVector3Array()
	# A top never quite level, then faces around in two belts.
	cuts.append(Vector3(dice.randf_range(-0.35, 0.35), 1.0, dice.randf_range(-0.35, 0.35)).normalized() * dice.randf_range(0.30, 0.40))
	var turn := dice.randf() * TAU
	for i in FACES - 1:
		turn += TAU / (FACES - 1) * dice.randf_range(0.65, 1.35) * 2.0
		var rise := dice.randf_range(0.45, 1.1) if i % 2 == 0 else dice.randf_range(-0.25, 0.3)
		var normal := Vector3(cos(turn), rise, sin(turn)).normalized()
		cuts.append(normal * dice.randf_range(0.36, 0.47))
	# Something must close it all around.
	for i in 5:
		var side := TAU * i / 5.0 + 0.3
		cuts.append(Vector3(cos(side), -0.1, sin(side)).normalized() * 0.47)
	_cuts[row] = cuts
	return cuts


static func _clod(row: int, way: Vector3) -> Vector3:
	var lumps := 0.13 * _swell(way * 2.1, row) + 0.10 * absf(_swell(way * 4.3, row + 9)) + 0.05 * _swell(way * 8.0, row + 17)
	return Vector3(way.x * 0.46, way.y * 0.33 + 0.02, way.z * 0.41) * (0.95 + lumps)


# A chip: long, thin, bent like the trunk it comes from, ribbed along the grain, broken ends.
static func _bark(row: int, out: float, turn: float) -> Vector3:
	var dice := row - PRIMA_CORTECCIA
	var flat := minf(out / 0.72, 1.0)
	var rag := 1.0 + 0.16 * sin(turn * 3.0 + dice * 1.7) + 0.09 * sin(turn * 7.0 + dice * 4.1)
	# A superellipse: chips are more square than round.
	var c := cos(turn)
	var s := sin(turn)
	var square := pow(pow(absf(c), 3.2) + pow(absf(s), 3.2), -1.0 / 3.2)
	var x := c * square * flat * 0.5 * rag
	var z := s * square * flat * (0.20 + 0.03 * dice) * (2.0 - rag)
	var bend := 1.5 + 0.5 * dice
	var top := 0.105 - bend * z * z + 0.05 * sin(x * 5.0 + dice)
	top += 0.016 * sin(z * 62.0 + sin(x * 9.0) * 1.4) * (1.0 - flat * 0.4)
	var down := smoothstep(0.72, 1.0, out)
	return Vector3(x * (1.0 - 0.05 * down), top - down * 0.14, z * (1.0 - 0.08 * down))


# A flake of mud that shrank as it dried: five or six straight sides, thin, the rim curled up
# because the top dries first.
static func _flake(row: int, out: float, turn: float) -> Vector3:
	var dice := RandomNumberGenerator.new()
	dice.seed = 4099 + row * 613
	var sides := 5 + row % 2
	var reach := 1.0
	for i in sides:
		var way := (i + dice.randf_range(-0.28, 0.28)) * TAU / sides
		var facing := cos(turn - way)
		var far := dice.randf_range(0.34, 0.46)
		if facing > 0.05:
			reach = minf(reach, far / facing)
	reach = minf(reach, 0.56)
	var flat := minf(out / 0.70, 1.0)
	var curl := dice.randf_range(0.10, 0.22)
	var x := cos(turn) * reach * flat
	var z := sin(turn) * reach * flat
	var top := 0.045 + curl * flat * flat * (0.7 + 0.3 * sin(turn * 2.0 + row))
	top += 0.010 * _swell(Vector3(x * 5.0, 0.0, z * 5.0), row)
	var down := smoothstep(0.70, 1.0, out)
	return Vector3(x * (1.0 - 0.10 * down), top - down * (0.09 + curl * 0.75), z * (1.0 - 0.10 * down))


static func _swell(at: Vector3, salt: int) -> float:
	var s := float(salt) * 1.917
	return (
		(
			sin(at.x * 2.3 + s + sin(at.y * 1.9 + s * 1.3))
			+ sin(at.y * 2.9 - s * 0.7 + sin(at.z * 2.1 + s))
			+ sin(at.z * 2.6 + s * 2.1 + sin(at.x * 1.7 - s))
		)
		/ 3.0
	)
