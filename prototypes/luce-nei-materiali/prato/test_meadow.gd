# PROTOTYPE - NOT FOR PRODUCTION
## The formulas of meadow.gdshaderinc (copied here one by one) against rays through the real grass
## (misure/*.txt) and against their limits. Exit code 0 when all pass.
## godot --headless --path . -s res://test_meadow.gd
extends SceneTree

## Tile: height of the meadow, metres the gust bows a tip, both as given to misure/tracer.c.
const TILES := {
	"meadow": [0.375, 0.0], "tall": [0.53, 0.0], "barley": [0.83, 0.0], "tall_bow": [0.53, 0.2]
}

var _failed := 0


func _init() -> void:
	for tile: String in TILES:
		_against_rays(tile, TILES[tile][0], TILES[tile][1])
	_limits()
	_energy()
	print("FAILED: %d" % _failed if _failed else "all passed")
	quit(mini(_failed, 1))


static func facing(way: Vector3, axis: Vector3, spread := 0.23) -> float:
	var along := way.dot(axis)
	return 0.6366 * sqrt(maxf(1.0 - spread - (1.0 - 3.0 * spread) * along * along, 0.0))


static func above(h: float, top: float, leaf_area: float) -> float:
	return 1.3 * leaf_area * exp(-3.35 * h / top)


static func sunlit(to_sun: float, to_eye: float, apart: float, clump: float) -> float:
	return exp(-maxf(to_sun - sqrt(to_sun * to_eye) * clump / (clump + apart), 0.0))


static func bounced(area: float, face: float, climb: float, kept: float) -> float:
	var beam := face / climb
	var k := 0.67 * sqrt(1.0 - kept)
	if absf(k - beam) < 0.004:
		k = beam - 0.004
	var rise := (beam + 0.615) / (k + 0.615) * exp(-k * area) - exp(-beam * area)
	return 0.35 * face * kept * rise / (beam * beam - k * k)


static func sky(area: float, kept: float) -> float:
	return exp(-1.37 * area * sqrt(1.0 - kept))


## (reflected, transmitted) of a blade.
static func blade(paint: float, thickness: float) -> Vector2:
	var p := clampf(paint, 0.01, 0.95)
	var e := exp((p - 1.0 / p) * 0.5 * thickness)
	var share := 1.0 / (1.0 - p * p * e * e)
	return Vector2(p * (1.0 - e * e), (1.0 - p * p) * e) * share


static func way(height: float, turn: float) -> Vector3:
	var a := deg_to_rad(turn)
	var up := deg_to_rad(height)
	return Vector3(cos(a) * cos(up), sin(up), sin(a) * cos(up))


func _against_rays(tile: String, top: float, bow: float) -> void:
	var axis := Vector3(4.0 * bow / top, 1.0, 0.0).normalized()
	var off := {"G": [], "P": [], "D": [], "B": [], "S": [], "S without hotspot": []}
	var leaf := 0.0
	for line in FileAccess.get_file_as_string("res://misure/%s.txt" % tile).split("\n", false):
		var kind := line.get_slice(" ", 0)
		var n := line.substr(2).split_floats(" ")
		match kind:
			"L":
				leaf = n[0]
			"G":
				off["G"].append(facing(way(n[0], n[1]), axis) - n[2])
			"P":
				var sun := way(n[0], n[1])
				off["P"].append(exp(-facing(sun, axis) * above(n[2], 1.0, leaf) / sun.y) - n[3])
			"D":
				off["D"].append(sky(above(n[0], 1.0, leaf), 0.0) - n[1])
			"B":
				var sun := way(n[0], 90.0)
				off["B"].append(bounced(above(n[2], 1.0, leaf), facing(sun, axis), sun.y, n[1]) - n[3])
			"S":
				var sun := way(n[0], 0.0)
				var eye := way(n[1], n[2])
				var area := above(n[3], 1.0, leaf)
				var to_sun := facing(sun, axis) * area / sun.y
				var to_eye := facing(eye, axis) * area / eye.y
				var apart := (sun / sun.y - eye / eye.y).length() * maxf(1.0 - n[3], 0.0) * top
				off["S"].append(sunlit(to_sun, to_eye, apart, 0.075) - n[4])
				off["S without hotspot"].append(exp(-to_sun) - n[4])
	var most := {"G": 0.05, "P": 0.075, "D": 0.085, "B": 0.015, "S": 0.10}
	for kind: String in off:
		var list: Array = off[kind]
		if list.is_empty():
			continue
		var sum := 0.0
		var worst := 0.0
		for x: float in list:
			sum += x * x
			worst = maxf(worst, absf(x))
		var mean := sqrt(sum / list.size())
		_check(mean < most.get(kind, 1.0), "%s %s: mean error %.3f, worst %.3f" % [tile, kind, mean, worst])


func _limits() -> void:
	var up := Vector3.UP
	var low := way(12, 0)
	_check(sunlit(0.0, 0.0, 1.0, 0.075) == 1.0, "no grass above: full sun")
	_check(sunlit(60.0, 0.1, 1.0, 0.075) < 1e-6, "endless grass: no sun")
	_check(sunlit(4.0, 4.0, 0.0, 0.075) == 1.0, "eye on the line of the sun: no shadow is seen")
	_check(bounced(80.0, 0.5, 0.2, 0.9) < 0.01, "endless grass: nothing bounced either")
	_check(bounced(0.0, 0.0, 0.5, 0.9) == 0.0, "no blade faces the sun: nothing bounces")
	# The two paces crossing: no jump, no division by zero.
	var last := bounced(1.0, 0.30, 1.0, 0.7)
	var jump := 0.0
	for i in 200:
		var next := bounced(1.0, 0.30 + i * 0.001, 1.0, 0.7)
		jump = maxf(jump, absf(next - last))
		last = next
	_check(jump < 0.004, "the two paces cross without a jump (%.4f)" % jump)
	var toward := facing(low, Vector3(1.5, 1, 0).normalized())
	var away := facing(low, Vector3(-1.5, 1, 0).normalized())
	_check(toward < facing(low, up) and toward < away, "gust toward the sun opens the grass, G %.2f %.2f %.2f" % [toward, facing(low, up), away])
	# The lot of each blade must give back the mean share of the sun.
	var worst := 0.0
	for i in 21:
		var share := i / 20.0
		var sum := 0.0
		for j in 1000:
			var lot := lerpf(0.05, 0.95, (j + 0.5) / 1000.0)
			sum += smoothstep(lot - 0.1, lot + 0.1, share) / 1000.0
		worst = maxf(worst, absf(sum - share))
	_check(worst < 0.05, "shadow drawn by lot keeps the mean (worst %.3f)" % worst)


func _energy() -> void:
	var worst := 0.0
	for i in 96:
		for thickness: float in [0.2, 0.32, 0.8, 1.0, 3.0]:
			var b := blade(i / 100.0, thickness)
			worst = maxf(worst, b.x + b.y)
	_check(worst <= 1.0, "a blade gives back at most %.3f of the light" % worst)
	for k: float in [0.35, 0.45]:
		var sum := 0.0
		for i in 2000:
			var d := 1.0 - k * (-1.0 + (i + 0.5) / 1000.0)
			sum += (1.0 - k * k) / (d * d) / 2000.0
		_check(absf(sum - 1.0) < 0.001, "forward lobe %.2f sums to %.4f" % [k, sum])
	# All that a meadow eats against what falls on it: the densest of the game (1.5 square metres of
	# blade, 1.95 with the factor of the fit) and an endless one, where the fit is not exact.
	var dense := 0.0
	var endless := 0.0
	for height: float in [7.0, 12.0, 25.0, 40.0, 62.0]:
		var sun := way(height, 0)
		var g := facing(sun, Vector3.UP)
		for kept: float in [0.1, 0.3, 0.6, 0.85, 0.9]:
			var eaten := 0.0
			for i in 6000:
				var area := (i + 0.5) * 0.01
				eaten += (1.0 - kept) * (g * exp(-g * area / sun.y) + 2.0 * bounced(area, g, sun.y, kept)) * 0.01 / sun.y
				if i == 194:
					dense = maxf(dense, eaten)
			endless = maxf(endless, eaten)
	_check(dense <= 1.0, "the densest meadow eats at most %.3f of the sun" % dense)
	_check(endless <= 1.06, "an endless one %.3f" % endless)


func _check(fine: bool, what: String) -> void:
	print("%s  %s" % ["ok  " if fine else "FAIL", what])
	if not fine:
		_failed += 1
