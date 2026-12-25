# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Formulas of light_path_v2 against the stored Monte Carlo truth (data/riferimento.json).
## godot --headless --path <this folder> -s res://test_light_path.gd    exit code 0 = all good.
## With a display (or xvfb) and `-- gpu` it also runs the shader itself and compares it to the port.

const M := preload("res://light_path_math.gd")

var _failed: int = 0
var _checks: int = 0


func _initialize() -> void:
	var file := FileAccess.open("res://data/riferimento.json", FileAccess.READ)
	if file == null:
		push_error("data/riferimento.json is missing: run measure.py")
		quit(2)
		return
	var truth: Dictionary = JSON.parse_string(file.get_as_text())
	_slab(truth["slab"])
	_leaf(truth["leaf"])
	_sphere(truth["sphere"])
	_crown(truth["crown"])
	_limits()
	_chord()
	if "gpu" in OS.get_cmdline_user_args():
		await _gpu()
	print("%d checks, %d failed" % [_checks, _failed])
	quit(1 if _failed > 0 or _checks == 0 else 0)


func _check(what: String, value: float, limit: float) -> void:
	_checks += 1
	var good: bool = value <= limit # false for NaN too
	if not good:
		_failed += 1
	print("%s  %-52s %.5f  (limit %.5f)" % ["ok  " if good else "FAIL", what, value, limit])


func _slab(t: Dictionary) -> void:
	var worst: float = 0.0
	var sum: float = 0.0
	var n: int = 0
	for i in t["depth"].size():
		for j in t["albedo"].size():
			var e: float = M.body_transmittance(t["albedo"][j], 1.0, t["depth"][i], 1e6) - float(t["T"][i][j])
			worst = maxf(worst, absf(e))
			sum += e * e
			n += 1
	_check("thick slab, worst error", worst, 0.03)
	_check("thick slab, rms error", sqrt(sum / n), 0.008)


func _leaf(t: Dictionary) -> void:
	var trip: float = 0.0
	var seen: float = 0.0
	for i in 3:
		for j in 3:
			var sx: float = t["sx"][i][j]
			trip = maxf(trip, absf(M.sheet_transmittance(t["pile"][i][j], sx) - float(t["T"][i][j])))
			trip = maxf(trip, absf(M.sheet_reflectance(t["pile"][i][j], sx) - float(t["R"][i][j])))
			seen = maxf(seen, absf(M.sheet_transmittance_seen(t["R"][i][j], sx) - float(t["T"][i][j])))
	_check("leaf, Kubelka-Munk there and back", trip, 0.0005)
	_check("leaf, transmittance from its own colour", seen, 0.025)


func _sphere(t: Dictionary) -> void:
	var sum: float = 0.0
	var n: int = 0
	for i in t["radius"].size():
		for x in t["cosine"].size():
			for j in t["albedo"].size():
				var wrap: float = M.wrap_from_radius(t["albedo"][j], 1.0, t["radius"][i])
				var e: float = M.wrapped_cosine(t["cosine"][x], wrap) - float(t["shape"][i][x][j])
				sum += e * e
				n += 1
	_check("ball, shape of the wrap, rms error", sqrt(sum / n), 0.03)


func _crown(t: Dictionary) -> void:
	var worst: float = 0.0
	var sum: float = 0.0
	var n: int = 0
	for row: Array in t["rows"]:
		for j in 9:
			var e: float = M.path_glow(Vector2(row[0], row[1]), t["element"][j]) - float(row[2 + j])
			worst = maxf(worst, absf(e))
			sum += e * e
			n += 1
	_check("crown of leaves, worst error", worst, 0.08)
	_check("crown of leaves, rms error", sqrt(sum / n), 0.01)


func _limits() -> void:
	var over: float = 0.0
	var under: float = 0.0
	var zero: float = 0.0
	var far: float = 0.0
	var rise: float = 0.0
	for ia in 101:
		var a: float = ia / 100.0
		var last: float = 1.0
		for id in 200:
			var d: float = id * 0.1
			var body: float = M.body_transmittance(a, 1.0, d, 1e6)
			var ball: float = M.body_transmittance(a, 1.0, d, 2.0)
			var sheet: float = M.sheet_transmittance(a, d)
			var whole: float = sheet + M.sheet_reflectance(a, d)
			over = maxf(over, maxf(maxf(body, ball), whole))
			if id > 0:
				over = maxf(over, M.sheet_transmittance_seen(a, d) + clampf(a, 0.005, 0.95))
			under = minf(under, minf(body, M.path_glow(Vector2(d, 3.0), a)))
			rise = maxf(rise, body - last)
			last = body
		zero = maxf(zero, absf(M.body_transmittance(a, 1.0, 0.0, 1e6) - 1.0))
		zero = maxf(zero, absf(M.sheet_transmittance(a, 0.0) - 1.0))
		far = maxf(far, M.path_glow(Vector2(200.0, 1.0), minf(a, 0.98)))
		far = maxf(far, M.body_transmittance(minf(a, 0.9), 1.0, 500.0, 1e6))
	_check("energy, never above", over, 1.00001)
	_check("energy, never negative", -under, 0.0)
	_check("zero depth lets everything through", zero, 0.0001)
	_check("endless depth lets nothing through", far, 0.0001)
	_check("more matter never gives more light", rise, 0.0)
	# A crown cannot swallow more than it is given. Per unit of depth the beam strikes exp(-d) and the
	# scattered light 4 * glow (two sides, and tilted leaves show half their area), and each strike
	# loses 1 - s. (Beam plus glow alone may pass 1: light that turns back is met twice.)
	var taken: float = 0.0
	for ia in 100:
		var s: float = ia / 100.0
		var sum: float = 0.0
		for i in 4000:
			var d: float = (i + 0.5) * 0.01
			sum += (exp(-d) + 4.0 * M.path_glow(Vector2(d, 60.0), s)) * (1.0 - s) * 0.01
		taken = maxf(taken, sum)
	_check("crown, light absorbed over light received", taken, 1.001)
	for wrap: float in [0.0, 0.3, 1.0, 2.5]:
		var sum: float = 0.0
		for i in 2000:
			sum += M.wrapped_cosine(-1.0 + (i + 0.5) / 1000.0, wrap) / 1000.0
		_check("wrap %.1f gives back the same light" % wrap, absf(sum - 0.5), 0.001)


## In a uniform ball the chord field is exact; after 8 bit packing it must stay close.
func _chord() -> void:
	var exact: float = 0.0
	var packed: float = 0.0
	var density: float = 1.5
	var radius: float = 2.0
	for i in 40:
		var p := Vector3(sin(i * 1.7), cos(i * 2.3), sin(i * 0.9 + 1.0)).normalized() * radius * i / 40.0
		var field := Vector4(-p.x, -p.y, -p.z, sqrt(radius * radius - p.length_squared())) * density
		var bytes: PackedByteArray = M.path_chord_pack(field, 8.0)
		var back: Vector4 = M.path_chord_unpack(Vector4(bytes[0], bytes[1], bytes[2], bytes[3]) / 255.0, 8.0)
		for j in 40:
			var w := Vector3(cos(j * 1.1), sin(j * 2.9), cos(j * 0.7 + 2.0)).normalized()
			var b: float = p.dot(w)
			var truth: float = density * (-b + sqrt(b * b - p.length_squared() + radius * radius))
			exact = maxf(exact, absf(M.path_chord(field, w).x - truth))
			packed = maxf(packed, absf(exp(-M.path_chord(back, w).x) - exp(-truth)))
	_check("chord field in a ball, depth error", exact, 0.0001)
	_check("chord field in 4 bytes, light error", packed, 0.03)


## The include itself, on the graphics card: eight cells of a small picture, one function each.
func _gpu() -> void:
	var shader := Shader.new()
	shader.code = """shader_type canvas_item;
#include "res://light_path_v2.gdshaderinc"
void fragment() {
	int cell = int(UV.x * 8.0);
	vec3 c = vec3(0.15, 0.5, 0.9);
	vec3 v = path_glow(path_chord(vec4(0.3, 0.2, -0.4, 1.5), vec3(0.0, 0.6, 0.8)), c).yzw * 3.0;
	if (cell == 1) { v = sheet_transmittance(c, 0.7); }
	if (cell == 2) { v = sheet_reflectance(c, 0.7); }
	if (cell == 3) { v = sheet_transmittance_seen(vec3(0.1, 0.22, 0.4), 0.8); }
	if (cell == 4) { v = body_transmittance(c, vec3(1.0, 2.0, 3.0), 2.5, 20.0); }
	if (cell == 5) { v = wrapped_cosine(0.2, wrap_from_radius(c, vec3(1.0, 3.0, 5.0), 9.0)); }
	if (cell == 6) { v = slab_transmittance(c, vec3(1.0), 1.0); }
	if (cell == 7) { v = path_split(1.0, c).yzw * 3.0 + 0.0 * (path_glow_net(vec2(1.0), c) + per_albedo(c, c)); }
	COLOR = vec4(v, 1.0);
}
"""
	var rect := ColorRect.new()
	rect.size = Vector2(320.0, 80.0)
	rect.material = ShaderMaterial.new()
	(rect.material as ShaderMaterial).shader = shader
	root.add_child(rect)
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var image: Image = root.get_texture().get_image()
	var worst: float = 0.0
	var c: Array[float] = [0.15, 0.5, 0.9]
	var seen: Array[float] = [0.1, 0.22, 0.4]
	var chord: Vector2 = M.path_chord(Vector4(0.3, 0.2, -0.4, 1.5), Vector3(0.0, 0.6, 0.8))
	for j in 3:
		var want: Array[float] = [
			M.path_glow(chord, c[j]) * 3.0, M.sheet_transmittance(c[j], 0.7), M.sheet_reflectance(c[j], 0.7),
			M.sheet_transmittance_seen(seen[j], 0.8), M.body_transmittance(c[j], 1.0 + j, 2.5, 20.0),
			M.wrapped_cosine(0.2, M.wrap_from_radius(c[j], 1.0 + 2.0 * j, 9.0)),
			M.body_transmittance(c[j], 1.0, 1.0, 1e6), M.path_glow(Vector2(1.0, 2.0), c[j]) * 3.0]
		for cell in 8:
			worst = maxf(worst, absf(image.get_pixel(int((cell + 0.5) * image.get_width() / 8.0), image.get_height() / 2)[j] - want[cell]))
	_check("shader on the card against its port", worst, 0.004)
