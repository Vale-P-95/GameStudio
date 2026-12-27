# PROTOTYPE - NOT FOR PRODUCTION
## Numeric checks of the snow and ice light, no window needed:
## godot --headless --path . -s res://prove.gd   (exit code 1 when one fails)
extends SceneTree

const ABSORBS := Vector3(0.135, 0.0636, 0.0204)
## Linear mean of the snow picture of the game (terrain_snow_albedo.png).
const GAME_SNOW := Vector3(0.602, 0.707, 0.833)

var _failed := 0


func _init() -> void:
	_snow_colour()
	_slab()
	_slab_walk()
	_hollow()
	_pit()
	_onward()
	_glints()
	_field_ball()
	_field_pieces()
	_march()
	print("FAILED: %d" % _failed if _failed > 0 else "ALL GOOD")
	quit(1 if _failed > 0 else 0)


func _check(label: String, good: bool, detail: String) -> void:
	print("%s  %s: %s" % ["ok  " if good else "FAIL", label, detail])
	if not good:
		_failed += 1


static func _through(r: float, fall: float, d: float) -> float:
	var e := exp(-fall * d)
	return (1.0 - r * r) * e / maxf(1.0 - r * r * e * e, 1e-5)


static func _back(r: float, fall: float, d: float) -> float:
	var e := exp(-fall * d)
	return r * (1.0 - e * e) / maxf(1.0 - r * r * e * e, 1e-5)


func _snow_colour() -> void:
	var worst := 0.0
	for i in 3:
		worst = maxf(worst, absf(exp(-6.4 * sqrt(ABSORBS[i] * 0.045)) - GAME_SNOW[i]))
	_check("the snow of the game lies on the curve of pure ice", worst < 0.015, "worst channel %.3f" % worst)


func _slab() -> void:
	var most := 0.0
	for r: float in [0.02, 0.3, 0.6, 0.83, 0.95]:
		for step in 400:
			var d := step * 0.02
			most = maxf(most, _through(r, 3.0, d) + _back(r, 3.0, d))
	_check("slab: through + back never above 1", most <= 1.00001, "max %.5f" % most)
	var zero := _through(0.6, 5.0, 0.0)
	var deep := _through(0.6, 5.0, 1000.0)
	_check("slab: no depth 1, endless depth 0", is_equal_approx(zero, 1.0) and deep == 0.0, "%.4f %.4f" % [zero, deep])
	# The fall from colour and scattering is the diffusion law sqrt(3 g (g + s)).
	var worst := 0.0
	for s: float in [0.15, 0.5, 1.0, 3.0]:
		for i in 3:
			var g := ABSORBS[i]
			var q := sqrt(g / (g + s))
			var r := (1.0 - q) / (1.0 + q)
			var kept := 0.5 * (1.0 / r - r) * 0.5 * sqrt(3.0) * s
			worst = maxf(worst, absf(kept / sqrt(3.0 * g * (g + s)) - 1.0))
	_check("one scattering for the three colours", worst < 1e-4, "worst %.6f" % worst)


## Random walk of light in a slab with isotropic scattering, the brute-force answer.
func _slab_walk() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 7
	var worst := 0.0
	var told := ""
	for case: Vector3 in [Vector3(0.0204, 1.0, 1.0), Vector3(0.135, 1.0, 1.0), Vector3(0.135, 1.0, 3.0), Vector3(0.0636, 3.0, 2.0)]:
		var g := case.x
		var s := case.y
		var out := 0.0
		for n in 12000:
			var z := 0.0
			var mu := sqrt(dice.randf())
			var weight := 1.0
			while weight > 0.001:
				z += -log(maxf(dice.randf(), 1e-12)) / (g + s) * mu
				if z < 0.0:
					break
				if z > case.z:
					out += weight
					break
				weight *= s / (g + s)
				mu = 2.0 * dice.randf() - 1.0
		out /= 12000.0
		var q := sqrt(g / (g + s))
		var mine := _through((1.0 - q) / (1.0 + q), sqrt(3.0 * g * (g + s)), case.z)
		worst = maxf(worst, absf(mine - out))
		told += " %.2f/%.2f" % [mine, out]
	_check("slab against a random walk (formula/walk)", worst < 0.05, told)


func _hollow() -> void:
	var worst := 0.0
	var most := 0.0
	for a: float in [0.6, 0.71, 0.83, 0.97]:
		for open: float in [0.05, 0.3, 1.0]:
			var light := 0.0
			var bounce := open
			for n in 900:
				light += bounce
				bounce *= a * (1.0 - open)
			var mine := open / (1.0 - a * (1.0 - open))
			worst = maxf(worst, absf(light - mine))
			most = maxf(most, mine)
	_check("hollow: equals the sum of its bounces, never above 1", worst < 1e-4 and most <= 1.0, "worst %.6f max %.3f" % [worst, most])


func _pit() -> void:
	# Sky seen from the middle of the floor of a round pit, by rays.
	var worst := 0.0
	for deep: float in [0.05, 0.2, 0.55]:
		var seen := 0.0
		for i in 4000:
			var mu := sqrt((i + 0.5) / 4000.0)
			if deep * sqrt(1.0 - mu * mu) / mu < 0.27:
				seen += 1.0 / 4000.0
		worst = maxf(worst, absf(seen - 1.0 / (1.0 + pow(deep / 0.27, 2.0))))
	_check("pit: share of sky at the bottom", worst < 0.002, "worst %.4f" % worst)


func _onward() -> void:
	var least := 9.0
	var most := 0.0
	for up: float in [0.19, 0.4, 0.6, 0.88, 1.0]:
		var sum := 0.0
		for i in 120:
			for j in 120:
				var mu := (i + 0.5) / 120.0
				var onward := -mu * up + sqrt((1 - mu * mu) * (1 - up * up)) * cos((j + 0.5) / 120.0 * PI)
				var lobe := pow(0.5 + 0.5 * onward, 12.0)
				sum += 2.0 * mu * (1.0 + 3.4 * lobe) / (1.0 + 0.15 * pow(1.0 - up, 3.0)) / 14400.0
		least = minf(least, sum)
		most = maxf(most, sum)
	_check("low sun: the lobe keeps the energy", least > 0.98 and most < 1.02, "%.3f to %.3f" % [least, most])


## Wren walks at 1.4 m/s past crystals three metres away, 60 frames a second: how much one glint
## may change between two frames, and how many crystals shine at once.
func _glints() -> void:
	var turn := 1.4 / 60.0 / 3.0 * 0.5
	var jump := 0.0
	for i in 400:
		var angle := i * 0.001
		jump = maxf(jump, absf(smoothstep(0.955, 0.995, cos(angle)) - smoothstep(0.955, 0.995, cos(angle + turn))))
	var shining := (1.0 - 0.975) * 0.5
	_check("glints: change in one frame", jump < 0.05, "%.3f; one crystal in %d shines" % [jump, roundi(1.0 / shining)])


## On a ball the way out is known: 2 R cos. Four numbers must hold it.
func _field_ball() -> void:
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	var bake := PathBake.new([PathBake.Shell.new(ball.get_faces())] as Array[PathBake.Shell])
	var worst := 0.0
	var field := bake.field_at(Vector3(0.0, 0.0, 0.5), Vector3(0.0, 0.0, 1.0), 1.0)
	for way in PathBake.sphere(200):
		var true_way := maxf(-way.z, 0.0)
		var mine := maxf(field.w + field.x * way.x + field.y * way.y + field.z * way.z, 0.0)
		worst = maxf(worst, absf(mine - true_way))
	_check("field: chord of a ball of 1 m", worst < 0.1, "worst error %.3f m" % worst)


## Light that comes through, by the field, by one byte of thickness, and by rays, at the points
## between the vertices of the pieces, for suns the game really has (11 to 62 degrees).
func _field_pieces() -> void:
	for piece: String in ["bocca", "floe_ice_crystals_a_ice", "floe_ice_arch_ice"]:
		var path := "res://tmp_assets/campo_%s.res" % piece
		if not ResourceLoader.exists(path):
			print("skip  %s: run the demo once to bake it" % piece)
			continue
		var arrays := (load(path) as ArrayMesh).surface_get_arrays(0)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var bytes: PackedByteArray = arrays[Mesh.ARRAY_CUSTOM0]
		var bake := PathBake.new([PathBake.Shell.new(points)] as Array[PathBake.Shell])
		var sums := Vector4.ZERO
		var dice := RandomNumberGenerator.new()
		dice.seed = 3
		var count := 0
		while count < 1500:
			var face := dice.randi_range(0, points.size() / 3 - 1) * 3
			var u := sqrt(dice.randf())
			var share := Vector3(1.0 - u, u * dice.randf(), 0.0)
			share.z = 1.0 - share.x - share.y
			var at := Vector3.ZERO
			var field := Vector4.ZERO
			var thick := 0.0
			for k in 3:
				at += points[face + k] * share[k]
				var here := (face + k) * 4
				for c in 4:
					var value := bytes[here + c] / 255.0
					field[c] += (value * 2.0 - 1.0 if c < 3 else value) * 1.6 * share[k]
				thick += (arrays[Mesh.ARRAY_COLOR][face + k] as Color).a * 1.6 * share[k]
			var normal := (points[face + 2] - points[face]).cross(points[face + 1] - points[face]).normalized()
			var up := deg_to_rad(dice.randf_range(11.0, 62.0))
			var turn := dice.randf() * TAU
			var sun := Vector3(sin(turn) * cos(up), sin(up), cos(turn) * cos(up))
			if normal.dot(sun) > -0.1:
				continue
			count += 1
			# The green channel at the scale of the ice shader.
			var q := sqrt(ABSORBS.y / (ABSORBS.y + 0.15))
			var fall := sqrt(3.0 * ABSORBS.y * (ABSORBS.y + 0.15)) * 18.0
			var r := (1.0 - q) / (1.0 + q)
			var truth := _through(r, fall, bake.distance_out(at - normal * 0.004, sun))
			var mine := _through(r, fall, maxf(field.w + field.x * sun.x + field.y * sun.y + field.z * sun.z, 0.0))
			var plain := _through(r, fall, thick / maxf(-normal.dot(sun), 0.2))
			sums += Vector4(pow(mine - truth, 2.0), pow(plain - truth, 2.0), truth, truth * truth)
		var spread := sqrt(sums.w / count - pow(sums.z / count, 2.0))
		var error := sqrt(sums.x / count)
		var cheap := sqrt(sums.y / count)
		_check(
			"light through %s" % piece, error < cheap,
			"error of the field %.3f, of one byte %.3f, spread of the truth %.3f" % [error, cheap, spread]
		)


## The eight steps of the snow shader against a march of 2000.
func _march() -> void:
	var sum := 0.0
	var count := 0
	for degrees: float in [11.0, 24.0]:
		var up := deg_to_rad(degrees)
		var sun := Vector3(0.2 * cos(up), sin(up), -0.98 * cos(up))
		for i in 24:
			for j in 24:
				var x := -2.5 + i * 0.2
				var z := -0.9 + j * 0.05
				var here := DemoShapes.height(x, z)
				var slope := Vector3(
					DemoShapes.height(x - 0.01, z) - DemoShapes.height(x + 0.01, z), 0.02,
					DemoShapes.height(x, z - 0.01) - DemoShapes.height(x, z + 0.01)
				).normalized()
				if slope.dot(sun) > -0.05:
					continue
				var from := Vector3(x, here, z) - slope * 0.004
				var few := 0.0
				var before := 0.0
				for k in 8:
					var now := 0.9 * pow((k + 1) / 8.0, 2.0)
					var p := from + sun * (before + now) * 0.5
					few += smoothstep(0.0, 0.012 + 0.3 * (now - before), DemoShapes.height(p.x, p.z) - p.y) * (now - before)
					before = now
				var many := 0.0
				for k in 900:
					var p := from + sun * (k + 0.5) * 0.001
					many += 0.001 if DemoShapes.height(p.x, p.z) > p.y else 0.0
				sum += pow(_through(0.64, 5.5, few) - _through(0.64, 5.5, many), 2.0)
				count += 1
	var error := sqrt(sum / count)
	_check("snow: 8 steps against 900", error < 0.06, "error of the light through %.3f on %d points" % [error, count])
