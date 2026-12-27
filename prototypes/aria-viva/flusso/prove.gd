## PROTOTYPE - NOT FOR PRODUCTION
## The numbers of the heavy air, asked to the real compute shaders. Exits with 1 when one is wrong.
## `./scatto.sh flusso/prove.gd -- [names]`
extends SceneTree

const Air := preload("heavy_air.gd")
const Valle := preload("res://comune/valle.gd")
const SIDE := 256
const DX := 2.0

var _rd: RenderingDevice
var _air: Air
var _bad := 0
var _maps: Array[RID] = []


func _initialize() -> void:
	_rd = RenderingServer.get_rendering_device()
	var wanted := OS.get_cmdline_user_args()
	var tests: Dictionary[String, Callable] = {
		"massa": _mass,
		"piana": _still_water,
		"conca": _hollow,
		"dondolo": _rocking,
		"muro": _wall,
		"casa": _house,
		"pendio": _slope,
		"finestra": _window,
		"vento": _storm,
		"bilancio": _budget,
		"macchie": _spots,
		"profilo": _profile,
		"scia": _wake,
		"memoria": _memory,
	}
	for name: String in tests:
		if wanted.is_empty() or name in wanted:
			var before := Time.get_ticks_msec()
			_begin()
			tests[name].call()
			_end()
			print("   %s: %.1f s" % [name, (Time.get_ticks_msec() - before) / 1000.0])
			await process_frame
	print("PROVE: %s" % ("tutte passate" if _bad == 0 else "%d FALLITE" % _bad))
	quit(1 if _bad > 0 else 0)


func _begin() -> void:
	_air = Air.new()
	if not _air.setup(_rd):
		_check("shader", false, "non compila")
		quit(1)
	_air.sources = false
	_air.use_far = false


func _end() -> void:
	_air.release()
	for map in _maps:
		_rd.free_rid(map)
	_maps.clear()


func _check(name: String, good: bool, said: String) -> void:
	print("%s %s: %s" % ["ok  " if good else "NO  ", name, said])
	if not good:
		_bad += 1


## A square of land of 512 m at `texel` metres from a function (x, z) -> Vector2(ground, top).
func _land(shape: Callable, texel := 1.0) -> void:
	var count := int(512.0 / texel)
	var floats := PackedFloat32Array()
	floats.resize(count * count * 4)
	for j in count:
		for i in count:
			var at := (Vector2(i, j) + Vector2(0.5, 0.5)) * texel - Vector2(256, 256)
			var here: Vector2 = shape.call(at.x, at.y)
			floats[(j * count + i) * 4] = here.x
			floats[(j * count + i) * 4 + 1] = here.y
	var form := RDTextureFormat.new()
	form.width = count
	form.height = count
	form.format = RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT
	form.usage_bits = (
		RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	)
	var map := _rd.texture_create(form, RDTextureView.new(), [floats.to_byte_array()])
	_maps.append(map)
	var window := Vector4(-256, -256, texel, count)
	_air.set_ground(map, window, map, window, true)
	_air.follow(Vector3.ZERO)


## Fills the near level from a function (x, z, floor) -> thickness, water 0.2 g/m3.
func _pour(shape: Callable) -> void:
	var land := _air.get_land(Air.Level.NEAR)
	var layer := PackedFloat32Array()
	layer.resize(SIDE * SIDE * 2)
	for j in range(-128, 128):
		for i in range(-128, 128):
			var k := _texel(i, j)
			var h: float = maxf(0.0, shape.call((i + 0.5) * DX, (j + 0.5) * DX, land[k * 4]))
			layer[k * 2] = h
			layer[k * 2 + 1] = h * 0.2
	_air.set_layer(Air.Level.NEAR, layer)


static func _e(value: float) -> String:
	return String.num_scientific(snappedf(value, 1e-12))


static func _texel(i: int, j: int) -> int:
	return (j & 255) * SIDE + (i & 255)


## Steps in small bundles: the card gets the work a little at a time.
func _steps(count: int, level := Air.Level.NEAR) -> void:
	while count > 0:
		_air.advance(level, mini(count, 50))
		_air.get_speeds(level)
		count -= 50


## Sum of h and q (in doubles), least h, number of values that are not numbers.
func _totals(level := Air.Level.NEAR) -> Dictionary:
	var out := {"h": 0.0, "q": 0.0, "least": 1e9, "most": 0.0, "broken": 0}
	var layer := _air.get_layer(level)
	for k in layer.size() / 2:
		var h := layer[k * 2]
		var q := layer[k * 2 + 1]
		if not (is_finite(h) and is_finite(q)):
			out.broken += 1
			continue
		out.h += h
		out.q += q
		out.least = minf(out.least, minf(h, q))
		out.most = maxf(out.most, h)
	return out


func _fastest(level := Air.Level.NEAR) -> float:
	var best := 0.0
	for one in _air.get_speeds(level):
		best = maxf(best, absf(one))
	return best


## Highest and lowest top among the cells deeper than 1 cm.
func _unevenness() -> float:
	var layer := _air.get_layer(Air.Level.NEAR)
	var land := _air.get_land(Air.Level.NEAR)
	var low := 1e9
	var high := -1e9
	for k in SIDE * SIDE:
		if layer[k * 2] > 0.01:
			low = minf(low, land[k * 4] + layer[k * 2])
			high = maxf(high, land[k * 4] + layer[k * 2])
	return high - low


static func _rough(x: float, z: float) -> Vector2:
	var y := 8.0 * sin(x * 0.031) * cos(z * 0.027) + 4.0 * sin(x * 0.09 + z * 0.07)
	y += 3.0 * cos(x * 0.21 - z * 0.13)
	return Vector2(y, y)


static func _bowl(x: float, z: float) -> Vector2:
	var y := (x * x + z * z) / 900.0
	return Vector2(y, y)


func _mass() -> void:
	_land(_rough)
	_pour(func(x: float, z: float, _y: float) -> float: return 6.0 * exp(-(x * x + z * z) / 9000.0))
	_air.conditions(Vector2(2.0, 1.0), 0.0)
	var first := _totals()
	_steps(3000)
	var last := _totals()
	var air := absf(last.h / first.h - 1.0)
	var water := absf(last.q / first.q - 1.0)
	_check(
		"massa e acqua dopo 3000 passi",
		air < 1e-4 and water < 1e-4 and last.least >= 0.0 and last.broken == 0,
		"errore %s e %s, minimo %s" % [_e(air), _e(water), last.least]
	)
	_check(
		"acqua per metro costante", absf(last.q / last.h - 0.2) < 1e-4, "%.6f" % (last.q / last.h)
	)


func _still_water() -> void:
	_land(
		func(x: float, z: float) -> Vector2:
			var y := _bowl(x, z).x + _rough(x, z).x * 0.2
			return Vector2(y, y)
	)
	_pour(func(_x: float, _z: float, y: float) -> float: return 9.0 - y)
	_steps(3000)
	var uneven := _unevenness()
	var speed := _fastest()
	_check(
		"nebbia gia' piana, 3000 passi",
		uneven < 1e-3 and speed < 1e-3,
		"dislivello %s m, velocita' %s m/s" % [_e(uneven), _e(speed)]
	)


func _hollow() -> void:
	_air.settings.damping = 0.02  # the value of the study, whose limit this is
	_air.refresh_settings()
	var uneven := _pour_on_the_side()
	_check(
		"conca: si appiana (freno 0,02)",
		uneven.y < 0.05,
		"dislivello %.3f m a 5 min, %.4f m a 10 min" % [uneven.x, uneven.y]
	)


## With the lighter brake of the game the hollow still rocks a little: it must die down.
func _rocking() -> void:
	var uneven := _pour_on_the_side()
	_check(
		"conca: col freno del gioco dondola e si calma",
		uneven.y < 0.5 and uneven.y < uneven.x * 0.25,
		"dislivello %.3f m a 5 min, %.4f m a 10 min" % [uneven.x, uneven.y]
	)


func _pour_on_the_side() -> Vector2:
	_land(_bowl)
	_pour(
		func(x: float, z: float, _y: float) -> float:
			return 5.0 if Vector2(x - 60.0, z).length() < 30.0 else 0.0
	)
	_steps(4500)
	var five := _unevenness()
	_steps(4500)
	return Vector2(five, _unevenness())


func _wall() -> void:
	# A wall 40 cm thick, slanted, 3 m high, in cells of 2 m.
	var shape := func(x: float, z: float) -> Vector2:
		var away := absf(x - 3.0 - z * 0.21)
		var ground := 20.0 if x < z * 0.21 - 30.0 else 0.0
		return Vector2(ground, 3.0 if away < 0.36 else ground)
	_land(shape, 0.5)
	for deep: float in [2.5, 5.0]:
		_pour(
			func(x: float, z: float, _y: float) -> float:
				return deep if x < -1.0 + z * 0.21 and x > z * 0.21 - 28.0 else 0.0
		)
		_steps(2500 if deep < 3.0 else 7000)
		var layer := _air.get_layer(Air.Level.NEAR)
		var beyond := 0.0
		var behind := 0.0
		for j in range(-128, 128):
			for i in range(-128, 128):
				var x := (i + 0.5) * DX
				var line := 3.0 + (j + 0.5) * DX * 0.21
				var h := layer[_texel(i, j) * 2]
				if x > line + 3.5:
					beyond += h
				elif x < line - 3.5:
					behind = maxf(behind, h if x > line - 28.0 else 0.0)
		if deep < 3.0:
			_check("muro da 40 cm, nebbia sotto la cresta", beyond == 0.0, "oltre: %s" % beyond)
		else:
			_check(
				"nebbia piu' alta del muro: trabocca e si ferma alla cresta",
				beyond > 100.0 and behind < 3.2,
				"oltre %.0f m3/m2, dietro resta %.2f m" % [beyond, behind]
			)


func _house() -> void:
	var shape := func(x: float, z: float) -> Vector2:
		var in_it := absf(x) < 4.8 and absf(z) < 4.3
		return Vector2(-x * 0.02, -x * 0.02 + (7.0 if in_it else 0.0))
	_land(shape, 0.5)
	_pour(func(x: float, _z: float, _y: float) -> float: return 4.0 if x < -20.0 else 0.0)
	_steps(2500)
	var layer := _air.get_layer(Air.Level.NEAR)
	var inside := 0.0
	for j in range(-1, 1):
		for i in range(-1, 1):
			inside += layer[_texel(i, j) * 2]
	var behind := layer[_texel(6, 0) * 2]
	var beside := layer[_texel(0, 6) * 2]
	_check(
		"casa: dentro niente, attorno passa",
		inside == 0.0 and behind > 0.1 and beside > 0.5,
		"dentro %s, dietro %.2f m, di fianco %.2f m" % [inside, behind, beside]
	)


func _slope() -> void:
	_land(func(x: float, _z: float) -> Vector2: return Vector2(-0.02 * x, -0.02 * x))
	var usual := _air.settings.damping
	for deep: float in [3.0, 8.0]:
		# With the numbers of the game the regime takes minutes: the start is compared instead.
		_slope_case(deep, usual, 1200, false)
		_slope_case(deep, 0.02, 3000, true)


func _slope_case(deep: float, damping: float, steps: int, regime: bool) -> void:
	_air.settings.damping = damping
	_air.refresh_settings()
	_pour(func(_x: float, _z: float, _y: float) -> float: return deep)
	_steps(steps)
	var speed := _air.get_speeds(Air.Level.NEAR)[_texel(0, 0) * 2]
	var h := _air.get_layer(Air.Level.NEAR)[_texel(0, 0) * 2]
	# du/dt = gravity x slope - damping u - drag u^2 / h
	var a := _air.settings.drag / h
	var c := _air.settings.gravity * 0.02
	var wanted := (-damping + sqrt(damping * damping + 4.0 * a * c)) / (2.0 * a)
	if not regime:
		wanted = 0.0
		for i in steps:
			wanted += (c - damping * wanted - a * wanted * wanted) / 15.0
	_check(
		"pendio del 2%%, %.0f m, %s" % [deep, "a regime" if regime else "primi 80 s"],
		absf(speed / wanted - 1.0) < 0.05,
		"%.3f m/s contro %.3f" % [speed, wanted]
	)


func _window() -> void:
	_air.use_far = true
	_land(_bowl)
	_pour(
		func(x: float, z: float, _y: float) -> float: return 6.0 * exp(-(x * x + z * z) / 20000.0)
	)
	_air.conditions(Vector2(1.5, -1.0), 0.0)
	_steps(200)
	var hq := _air.get_layer(Air.Level.NEAR).to_byte_array()
	var uv := _air.get_speeds(Air.Level.NEAR).to_byte_array()
	var old := _air.origin(Air.Level.NEAR)
	_air.follow(Vector3(47.0, 0.0, -31.0))
	var now := _air.origin(Air.Level.NEAR)
	var hq_after := _air.get_layer(Air.Level.NEAR).to_byte_array()
	var uv_after := _air.get_speeds(Air.Level.NEAR).to_byte_array()
	var kept := 0
	var changed := 0
	for j in range(maxi(old.y, now.y), mini(old.y, now.y) + SIDE):
		for i in range(maxi(old.x, now.x), mini(old.x, now.x) + SIDE):
			var k := _texel(i, j)
			kept += 1
			if hq.decode_u64(k * 8) != hq_after.decode_u64(k * 8):
				changed += 1
			elif uv.decode_u64(k * 8) != uv_after.decode_u64(k * 8):
				changed += 1
	_check(
		"finestra: le celle rimaste sono identiche al bit",
		changed == 0 and now != old,
		"spostata di %s celle, %d confrontate, %d diverse" % [now - old, kept, changed]
	)
	# The same fog again, never moving: the middle must not know that the window moved.
	var moved := _run_moving(true)
	var fixed := _run_moving(false)
	var worst := 0.0
	for j in range(-60, 60):
		for i in range(-60, 60):
			var k := _texel(i, j) * 2
			worst = maxf(worst, absf(moved[k] - fixed[k]))
	_check("finestra: il centro non se ne accorge", worst < 1e-4, "scarto massimo %s m" % _e(worst))
	_air.follow(Vector3(5000.0, 0.0, 0.0))
	_air.follow(Vector3.ZERO)
	var after := _totals()
	_check("teletrasporto", after.broken == 0 and after.h == 0.0, "nebbia rimasta %.1f" % after.h)


func _run_moving(moving: bool) -> PackedFloat32Array:
	_air.follow(Vector3.ZERO)
	_pour(func(x: float, z: float, _y: float) -> float: return 5.0 * exp(-(x * x + z * z) / 2500.0))
	for i in 10:
		if moving:
			_air.follow(Vector3(i * 9.0, 0.0, i * -5.0))
		_steps(30)
	return _air.get_layer(Air.Level.NEAR)


func _storm() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var heights := PackedFloat32Array()
	for i in 1024:
		heights.append(rng.randf() * 30.0)
	_land(
		func(x: float, z: float) -> Vector2:
			var y := heights[(int(x + 256.0) / 16) + 32 * (int(z + 256.0) / 16)]
			return Vector2(y, y)
	)
	_pour(func(_x: float, _z: float, _y: float) -> float: return 6.0)
	var first := _totals()
	_air.conditions(Vector2(16.0, -9.0), 0.0)
	_steps(3000)
	var last := _totals()
	_check(
		"vento a 18 m/s su gradini di 30 m",
		last.broken == 0 and last.least >= 0.0 and absf(last.h / first.h - 1.0) < 1e-4,
		(
			"non numeri %d, massa %s, spessore massimo %.1f m, velocita' massima %.2f m/s"
			% [last.broken, _e(last.h / first.h - 1.0), last.most, _fastest()]
		)
	)


## With the far level, sources and losses: what appears is what the formula says.
func _budget() -> void:
	_land(func(_x: float, _z: float) -> Vector2: return Vector2.ZERO)
	_air.sources = true
	_air.conditions(Vector2.ZERO, 1.0)
	_steps(1500)
	var s := _air.settings
	var h := _air.get_layer(Air.Level.NEAR)[0]
	var rate := s.cooling / s.cool_depth + s.loss_night
	var wanted := s.cooling / rate * (1.0 - exp(-rate * 100.0))
	_check(
		"notte in piano: 100 s", absf(h / wanted - 1.0) < 0.01, "%.4f m, attesi %.4f" % [h, wanted]
	)
	_air.conditions(Vector2.ZERO, 0.0)
	_steps(4000)
	var left := _air.get_layer(Air.Level.NEAR)
	_check("giorno: svanisce in 4 minuti e mezzo", left[1] == 0.0, "acqua rimasta %s" % left[1])


## The regular spots on the right bank of the valley: the same land turned by 30 degrees over the
## cells must give the same spots, turned. If they came from the cells they would not follow.
func _spots() -> void:
	_air.sources = true
	_air.conditions(Vector2.ZERO, 1.0)
	var turned: Array[PackedFloat32Array] = []
	for angle: float in [0.0, PI / 6.0]:
		_land(
			func(x: float, z: float) -> Vector2:
				var at := Vector2(x, z).rotated(-angle)
				var y := Valle.height(at.x, at.y)
				return Vector2(y, y)
		)
		_steps(1800)
		var layer := _air.get_layer(Air.Level.NEAR)
		var seen := PackedFloat32Array()
		for j in range(-25, 26):
			for i in range(14, 32):
				seen.append(_depth_at(layer, (Vector2(i, j) * 3.0).rotated(angle)))
		turned.append(seen)
	var a := turned[0]
	var b := turned[1]
	var mean := Vector2.ZERO
	for k in a.size():
		mean += Vector2(a[k], b[k]) / a.size()
	var both := 0.0
	var square := Vector2.ZERO
	var deepest := 0
	for k in a.size():
		var d := Vector2(a[k], b[k]) - mean
		both += d.x * d.y
		square += d * d
		deepest = k if a[k] > a[deepest] else deepest
	var alike := both / sqrt(square.x * square.y)
	_check(
		"macchie sulla costa: seguono il terreno, non le celle",
		alike > 0.95 and absf(a[deepest] - b[deepest]) < 0.15,
		(
			"somiglianza %.3f; la piu' fonda a (%d, %d) m: %.2f m, ruotata %.2f m"
			% [alike, (14 + deepest % 18) * 3, (deepest / 18 - 25) * 3, a[deepest], b[deepest]]
		)
	)


func _depth_at(layer: PackedFloat32Array, at: Vector2) -> float:
	var place := at / DX - Vector2(0.5, 0.5)
	var low := place.floor()
	var f := place - low
	var sum := 0.0
	for n in 4:
		var w := (f.x if n & 1 else 1.0 - f.x) * (f.y if n >> 1 else 1.0 - f.y)
		sum += w * layer[_texel(int(low.x) + (n & 1), int(low.y) + (n >> 1)) * 2]
	return sum


## The profile of aria_pesante.glslinc, run on the card: numeric sum against the closed formula.
func _profile() -> void:
	var text := FileAccess.get_file_as_string("res://flusso/aria_pesante.glslinc")
	var code := "#version 450\nlayout(local_size_x = 1) in;\n"
	for i in 6:
		var kind := "sampler3D" if i == 5 else "sampler2D"
		code += "layout(set = 0, binding = %d) uniform %s map%d;\n" % [i + 1, kind, i]
	var names := ["NEAR", "FAR", "NEAR_GROUND", "FAR_GROUND", "WAKE", "NOISE"]
	for i in 6:
		code += "#define HEAVY_%s map%d\n" % [names[i], i]
	code += (
		"layout(set = 0, binding = 0, std430) buffer Out { float data[]; };\n"
		+ "#define HEAVY_NEAR_WINDOW vec4(0, 0, 512, 0)\n#define HEAVY_FAR_WINDOW vec4(0)\n"
		+ "#define HEAVY_WAKE_WINDOW vec4(0)\n#define HEAVY_WIND vec2(1, 0)\n"
		+ "#define HEAVY_TIME 3.0\n"
	)
	code += text
	code += """
void main() {
	HeavyColumn c = HeavyColumn(2.0, 7.0, 0.05, vec2(0.3, 0.1), vec4(0.0));
	float sum = 0.0;
	float part = 0.0;
	for (int i = 0; i < 4000; i++) {
		float s = (float(i) + 0.5) / 4000.0;
		float here = c.density * 2.0 * (1.0 - 3.0 * s * s + 2.0 * s * s * s) * c.thick / 4000.0;
		sum += here;
		part += s > 0.35 ? here : 0.0;
	}
	data[0] = sum;
	data[1] = heavy_above(c, 2.0);
	data[2] = part;
	data[3] = heavy_above(c, 2.0 + 0.35 * 7.0);
	data[4] = heavy_above(c, 9.0);
	data[5] = heavy_between(c, 2.0, 2.0 + 0.35 * 7.0);
	// Detail: the average column must weigh as much as the plain one, for deep and thin layers.
	for (int k = 0; k < 3; k++) {
		c.thick = k == 0 ? 1.0 : (k == 1 ? 3.0 : 8.0);
		float with = 0.0;
		for (int n = 0; n < 900; n++) {
			vec2 xz = vec2(n % 30, n / 30) * 3.7;
			for (int i = 0; i < 48; i++) {
				float y = c.ground + (float(i) + 0.5) / 48.0 * c.thick * 1.4;
				with += heavy_sigma_in(c, vec3(xz.x, y, xz.y)) * c.thick * 1.4 / 48.0;
			}
		}
		data[6 + k] = with / 900.0 / (c.density * c.thick);
	}
	// The sun takes water: same mean, fewer places with fog, each of them as thick as before.
	c.thick = 5.0;
	float whole = 0.85 * (HEAVY_FULL.x + HEAVY_FULL.y * c.thick);
	for (int k = 0; k < 4; k++) {
		float wet = k == 0 ? 1.0 : (k == 1 ? 0.6 : (k == 2 ? 0.35 : 0.2));
		c.density = whole * wet;
		float with = 0.0;
		float covered = 0.0;
		float peak = 0.0;
		for (int n = 0; n < 900; n++) {
			vec2 xz = vec2(n % 30, n / 30) * 3.7;
			float column = 0.0;
			for (int i = 0; i < 48; i++) {
				float y = c.ground + (float(i) + 0.5) / 48.0 * c.thick * 1.4;
				float here = heavy_sigma_in(c, vec3(xz.x, y, xz.y));
				peak = max(peak, here);
				column += here * c.thick * 1.4 / 48.0;
			}
			with += column;
			covered += column > 0.25 * whole * c.thick ? 1.0 : 0.0;
		}
		data[9 + k * 3] = with / 900.0 / (whole * c.thick * wet);
		data[10 + k * 3] = covered / 900.0;
		data[11 + k * 3] = peak / whole;
	}
}"""
	var source := RDShaderSource.new()
	source.source_compute = code
	var spirv := _rd.shader_compile_spirv_from_source(source)
	if spirv.compile_error_compute != "":
		_check("profilo", false, spirv.compile_error_compute)
		return
	var shader := _rd.shader_create_from_spirv(spirv)
	var pipe := _rd.compute_pipeline_create(shader)
	var out := _rd.storage_buffer_create(128)
	var state := RDSamplerState.new()
	state.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	state.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	state.repeat_w = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT
	var smooth := _rd.sampler_create(state)
	var parts: Array[RDUniform] = []
	parts.append(Air._buffer(0, out, RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER))
	var maps: Array[RID] = [
		_air.near_map,
		_air.far_map,
		_air.near_ground,
		_air.far_ground,
		_air.wake_map(),
		_air.noise_map
	]
	for i in 6:
		parts.append(Air._sampled(i + 1, smooth, maps[i]))
	var group := _rd.uniform_set_create(parts, shader, 0)
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, pipe)
	_rd.compute_list_bind_uniform_set(list, group, 0)
	_rd.compute_list_dispatch(list, 1, 1, 1)
	_rd.compute_list_end()
	var d := _rd.buffer_get_data(out).to_float32_array()
	_check(
		"profilo: tutta la colonna = densita' x spessore",
		absf(d[0] / 0.35 - 1.0) < 1e-3 and absf(d[1] / 0.35 - 1.0) < 1e-5,
		"somma %.6f, formula %.6f, atteso 0.350000" % [d[0], d[1]]
	)
	_check(
		"profilo: sopra una quota",
		absf(d[2] / d[3] - 1.0) < 1e-3 and absf(d[4]) < 1e-6 and absf(d[5] + d[3] - d[1]) < 1e-6,
		"somma %.6f, formula %.6f, in cima %s" % [d[2], d[3], _e(d[4])]
	)
	_check(
		"dettaglio: peso medio della colonna (8 m, 3 m)",
		absf(d[8] - 1.0) < 0.12 and d[7] < 1.1 and d[7] > 0.6,
		"spessore 1 m: %.2f, 3 m: %.2f, 8 m: %.2f" % [d[6], d[7], d[8]]
	)
	var words := ""
	var kept := true
	for k in 4:
		words += (
			" %d%%: media %.2f, coperto %.0f%%, picco %.2f;"
			% [[100, 60, 35, 20][k], d[9 + k * 3], d[10 + k * 3] * 100.0, d[11 + k * 3]]
		)
		kept = kept and absf(d[9 + k * 3] - 1.0) < 0.2
	_check(
		"sole: la nebbia si strappa, non sbiadisce",
		kept and d[16] < 0.6 * d[10] and d[17] > 0.6 * d[11],
		"acqua rimasta" + words
	)
	for one: RID in [group, smooth, out, pipe, shader]:
		_rd.free_rid(one)


func _wake() -> void:
	_land(func(_x: float, _z: float) -> Vector2: return Vector2.ZERO)
	_pour(func(_x: float, _z: float, _y: float) -> float: return 2.0)
	for i in 60:
		var at := Vector3(i * 0.1, 0.0, 0.0)
		_air.follow(at)
		_air.step(
			1.0 / 30.0, Vector2.ZERO, 0.0, [Vector4(at.x, 0, 0, 0.6), Vector4(3.0, 0, 1.8, 0)]
		)
	var here := _wake_at(5.9, 0.0)
	var older := _wake_at(1.0, 0.0)
	var away := _wake_at(5.9, 6.0)
	_check(
		"scia: aperta sotto il corpo, si richiude dietro",
		here > 0.8 and older < here and older > 0.3 and away < 0.01,
		"corpo %.2f, un secondo e mezzo dietro %.2f, a 6 m %.2f" % [here, older, away]
	)


func _wake_at(x: float, z: float) -> float:
	var image := Image.create_from_data(
		128, 128, false, Image.FORMAT_RGBAH, _rd.texture_get_data(_air.wake_map(), 0)
	)
	return image.get_pixel(floori(x / 0.5) & 127, floori(z / 0.5) & 127).r


## Made and freed ten times: the memory of the card goes back to where it was.
func _memory() -> void:
	var kind := RenderingDevice.MEMORY_TEXTURES
	for k in 3:
		RenderingServer.force_draw()
	var with_one := _rd.get_memory_usage(kind)
	_air.release()
	RenderingServer.force_draw()
	RenderingServer.force_draw()
	RenderingServer.force_draw()
	var bare := _rd.get_memory_usage(kind)
	for i in 10:
		var one := Air.new()
		one.setup(_rd)
		one.release()
		for k in 3:
			RenderingServer.force_draw()
	var after := _rd.get_memory_usage(kind)
	_check(
		"memoria: torna alla base dopo 10 giri",
		after <= bare and with_one > bare,
		"texture %.2f MB, rimasti %d byte" % [(with_one - bare) / 1048576.0, after - bare]
	)
	_begin()
