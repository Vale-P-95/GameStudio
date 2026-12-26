## PROTOTYPE - NOT FOR PRODUCTION
## Checks the reference where the answer is known by hand; leaves with an error if one fails:
## `SIZE=320x180 ./scatto.sh riferimento/verifica.gd`
## The expected values are worked out here in GDScript, on their own geometry, not with the shader.
extends SceneTree

const Reference := preload("res://riferimento/riferimento.gd")
const EYE := Vector3(-5.0, 2.5, 9.0)
const LOOK := Vector3(-2.0, 2.2, -6.0)
const SUN := Vector3(0.75, 0.3, 0.25)
const WALL := AABB(Vector3(1.8, -0.5, -9.0), Vector3(0.4, 6.5, 25.0))
const REACH := 60.0
const PLAIN := """
float heavy_sigma(vec3 p) { return 0.05; }
float sun_through(vec3 p) { return 1.0; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }
"""
const LAYER := """
float heavy_sigma(vec3 p) { return p.y > 1.0 && p.y < 2.0 ? 0.2 : 0.0; }
float sun_through(vec3 p) { return 1.0; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }
"""
const FADING := """
float heavy_sigma(vec3 p) { return 0.08 * exp(-0.4 * p.y); }
float sun_through(vec3 p) { return 1.0; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }
"""
const LUMPY := """
float heavy_sigma(vec3 p) { return 0.06 + 0.06 * sin(p.x * 1.7) * sin(p.z * 1.3 + p.y); }
float sun_through(vec3 p) { return 0.5; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.04 + 0.04 * sin(p.z)); }
"""
const TINTED := """
float heavy_sigma(vec3 p) { return 0.0; }
float sun_through(vec3 p) { return 1.0; }
vec4 local_air(vec3 p) { return vec4(0.9, 0.5, 0.1, 0.07); }
"""
const FROM_CARD := """
layout(std430, set = 1, binding = 0) restrict readonly buffer Own { float sigma; } own;
float heavy_sigma(vec3 p) { return own.sigma; }
float sun_through(vec3 p) { return 1.0; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }
"""
const PHASE_SUM := """#version 450
layout(local_size_x = 1) in;
layout(std430, set = 0, binding = 0) buffer Out { float sums[]; } o;
//LOBES
void main() {
	vec3 lobes[4] = vec3[4](
		vec3(0.0), vec3(0.75, -0.2, 0.35), vec3(0.9, -0.5, 0.5), vec3(-0.6, 0.3, 0.2));
	for (int k = 0; k < 4; k++) {
		float sum = 0.0;
		// Even steps of the cosine: a ring of the sphere is 2 pi dc wide.
		for (int j = 0; j < 256; j++) {
			float part = 0.0;
			for (int i = 0; i < 256; i++)
				part += two_lobes((float(j * 256 + i) + 0.5) / 32768.0 - 1.0, lobes[k]);
			sum += part / 32768.0 * 6.283185307179586;
		}
		o.sums[k] = sum;
	}
	o.sums[4] = two_lobes(1.0, lobes[1]);
	o.sums[5] = two_lobes(-1.0, lobes[1]);
}"""

var _land := {}
var _truth := Reference.new()
var _failed := 0
var _rays: Array[Vector3] = []
var _ways := PackedFloat32Array()


func _initialize() -> void:
	_check_phase()
	_build()
	_truth.attach(_land)
	_truth.reach = REACH
	_truth.sun_light = Vector3(5.0, 4.0, 3.0)
	_truth.sky_light = Vector3(0.2, 0.3, 0.5)
	# Air that is the same everywhere, no shadow: L = (sun p(mu) + sky) (1 - T).
	await _picture(PLAIN, false)
	_make_rays()
	var away := _truth.distance_data()
	var worst := 0.0
	for i in _ways.size():
		if _ways[i] < 1e8:
			worst = maxf(worst, absf(away[i] / _ways[i] - 1.0))
	_say("distanza lungo il raggio, scarto relativo massimo", worst, 0.002)
	var even := func(_ray: Vector3, way: float) -> Vector2: return Vector2(0.05 * way, 0.0)
	_judge("aria omogenea senza ombre", even, 0.00005, 0.00005)
	_must_differ("  se la distanza fosse la profondita'", _off_axis(), 0.00005)
	var many := _truth.air_data()
	_truth.steps = 7
	await _picture(PLAIN, false)
	_say("  7 passi al posto di 512, differenza massima", _apart(many, _truth.air_data()), 0.00001)
	_truth.steps = 512
	var own := RenderingServer.get_rendering_device().storage_buffer_create(
		4, PackedFloat32Array([0.05]).to_byte_array()
	)
	_truth.air_uniforms = _card.bind(own)
	await _picture(FROM_CARD, false)
	_judge("la stessa aria letta da un buffer di chi la offre", even, 0.00005, 0.00005)
	_truth.air_uniforms = Callable()
	await _picture(LAYER, false)
	_judge("strato piano fra 1 e 2 m", _layer_tau, 0.001, 0.002)
	await _picture(FADING, false)
	_judge("aria che si dirada con la quota", _fading_tau, 0.00005, 0.00005)
	await _furnace()
	# The wall: the shaded stretch of every ray is known from the geometry alone.
	await _picture(PLAIN, true)
	_judge("muro che taglia la luce", _wall_tau, 0.0005, 0.002)
	_must_differ("  se il muro non facesse ombra", _no_shadow(), 0.0005)
	await _shaft()
	_truth.detach()
	await RenderingServer.frame_post_draw
	RenderingServer.get_rendering_device().free_rid(own)
	print("ESITO: ", "tutto torna" if _failed == 0 else "%d prove fallite" % _failed)
	quit(1 if _failed > 0 else 0)


func _card(own: RID) -> Array[RDUniform]:
	var one := RDUniform.new()
	one.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	one.add_id(own)
	return [one]


func _picture(air: String, shadows: bool) -> void:
	_truth.air = air
	_truth.shadows = shadows
	_truth.restart()
	while not _truth.finished:
		await RenderingServer.frame_post_draw
	if _truth.problem != "":
		quit(1)


## All albedo 1, light 1 from everywhere: whatever the density, light + transmittance must be 1.
func _furnace() -> void:
	var sun := _truth.sun_light
	var sky := _truth.sky_light
	_truth.sun_light = Vector3.ZERO
	_truth.sky_light = Vector3.ONE
	for steps: int in [4, 64, 512]:
		_truth.steps = steps
		await _picture(LUMPY, true)
		var air := _truth.air_data()
		var worst := 0.0
		for i in range(0, air.size(), 4):
			for c in 3:
				worst = maxf(worst, absf(air[i + c] + air[i + 3] - 1.0))
		_say("fornace bianca, %d passi, scarto massimo" % steps, worst, 0.00002)
	await _picture(TINTED, true)
	var dyed := _truth.air_data()
	var off := 0.0
	for i in range(0, dyed.size(), 4):
		for c in 3:
			var due: float = [0.9, 0.5, 0.1][c] * (1.0 - dyed[i + 3])
			off = maxf(off, absf(dyed[i + c] - due))
	_say("polvere tinta: luce = tinta x (1 - T), scarto massimo", off, 0.00002)
	_truth.sun_light = sun
	_truth.sky_light = sky


## Without the sky, what is left in rays that never leave the shade is light that leaks. Also counts
## the rays that the edge of the shadow cuts in two halves: the check of the wall needs them.
func _shaft() -> void:
	_truth.sky_light = Vector3.ZERO
	await _picture(PLAIN, true)
	var air := _truth.air_data()
	var dark := 0
	var leaked := 0.0
	var half := 0
	for i in _rays.size():
		var cut := _shade(_rays[i], minf(_ways[i], REACH))
		var share := cut.x / (1.0 - cut.y)
		half += int(share > 0.45 and share < 0.55)
		if share > 0.999:
			dark += 1
			leaked = maxf(leaked, air[i * 4])
	print("  raggi a meta' fra luce e ombra: %d, tutti in ombra: %d" % [half, dark])
	_say("  luce che trapela nei raggi tutti in ombra", leaked, 0.001)
	if half < 200 or dark < 200:
		_failed += 1
		print("NO   la scena non prova piu' i raggi a meta' o tutti in ombra")


func _judge(what: String, tau: Callable, most_mean: float, most_95: float) -> void:
	var off := _errors(tau)
	_say(what + ", errore medio", off.x, most_mean)
	_say(what + ", errore al 95%", off.y, most_95)


## A known wrong answer has to be seen as wrong, or the check above proves nothing.
func _must_differ(what: String, tau: Callable, limit: float) -> void:
	var off := _errors(tau).x
	var good := off > limit * 5.0
	_failed += int(not good)
	print("%s %s: %.5f (deve superare %.5f)" % ["ok" if good else "NO", what, off, limit * 5.0])


func _say(what: String, value: float, limit: float) -> void:
	var good := value <= limit and not is_nan(value)
	_failed += int(not good)
	print("%s %s: %.6f (limite %.6f)" % ["ok" if good else "NO", what, value, limit])


## `tau` gives (optical depth of the ray, share of the light lost in the shadow). Errors on light
## and T together, as a share of the brightest light expected: (mean, 95th percentile).
func _errors(tau: Callable) -> Vector2:
	var air := _truth.air_data()
	var toward := SUN.normalized()
	var all := PackedFloat32Array()
	var peak := 0.0
	for i in _rays.size():
		var got: Vector2 = tau.call(_rays[i], minf(_ways[i], REACH))
		var through := exp(-got.x)
		var sun := _phase(_rays[i].dot(toward)) * (1.0 - through - got.y)
		var off := absf(air[i * 4 + 3] - through)
		for c in 3:
			var due := _truth.sun_light[c] * sun + _truth.sky_light[c] * (1.0 - through)
			peak = maxf(peak, due)
			off = maxf(off, absf(air[i * 4 + c] - due))
		all.append(off)
	all.sort()
	var sum := 0.0
	for one in all:
		sum += one
	return Vector2(sum / all.size(), all[int(all.size() * 0.95)]) / maxf(peak, 1.0)


## The same formula of the shader, written again on its own (Henyey and Greenstein, 1941).
func _phase(c: float) -> float:
	var out := 0.0
	for lobe: Vector2 in [Vector2(0.75, 0.65), Vector2(-0.2, 0.35)]:
		var g := lobe.x
		out += lobe.y * (1.0 - g * g) / (4.0 * PI * pow(1.0 + g * g - 2.0 * g * c, 1.5))
	return out


func _off_axis() -> Callable:
	var ahead := (LOOK - EYE).normalized()
	return func(ray: Vector3, way: float) -> Vector2:
		return Vector2(0.05 * way * ray.dot(ahead), 0.0)


func _no_shadow() -> Callable:
	return func(_ray: Vector3, way: float) -> Vector2: return Vector2(0.05 * way, 0.0)


func _layer_tau(ray: Vector3, way: float) -> Vector2:
	var a := (1.0 - EYE.y) / ray.y
	var b := (2.0 - EYE.y) / ray.y
	var inside := minf(maxf(a, b), way) - maxf(minf(a, b), 0.0)
	return Vector2(0.2 * maxf(inside, 0.0), 0.0)


func _fading_tau(ray: Vector3, way: float) -> Vector2:
	var k := 0.4 * ray.y
	var there := 0.08 * exp(-0.4 * EYE.y)
	return Vector2(there * (way if absf(k * way) < 1e-6 else (1.0 - exp(-k * way)) / k), 0.0)


func _wall_tau(ray: Vector3, way: float) -> Vector2:
	return Vector2(0.05 * way, _shade(ray, way).x)


## (T at the start of the shade - T at its end, T of the whole ray). A point is in the shade when
## point + s * sun meets the wall for some s >= 0: linear bounds on s, taken two by two, bound t.
func _shade(ray: Vector3, way: float) -> Vector2:
	var toward := SUN.normalized()
	var lows: Array[Vector2] = [Vector2.ZERO]
	var highs: Array[Vector2] = []
	for i in 3:
		var a := WALL.position[i] - EYE[i]
		var b := WALL.end[i] - EYE[i]
		# s between (a - t ray) / sun and (b - t ray) / sun, kept as (constant, slope in t).
		lows.append(Vector2(a, -ray[i]) / toward[i])
		highs.append(Vector2(b, -ray[i]) / toward[i])
	var from := 0.0
	var to := way
	for low in lows:
		for high in highs:
			var gap := high - low
			if absf(gap.y) < 1e-9:
				if gap.x < 0.0:
					to = from
			elif gap.y > 0.0:
				from = maxf(from, -gap.x / gap.y)
			else:
				to = minf(to, -gap.x / gap.y)
	var lost := exp(-0.05 * from) - exp(-0.05 * to) if to > from else 0.0
	return Vector2(lost, exp(-0.05 * way))


func _make_rays() -> void:
	var size := _truth.size()
	var camera: Camera3D = _land.camera
	for j in size.y:
		for i in size.x:
			var ray := camera.project_ray_normal(Vector2(i + 0.5, j + 0.5)).normalized()
			_rays.append(ray)
			var way := -EYE.y / ray.y if ray.y < 0.0 else 1e9
			if way < 1e9:
				var at := EYE + ray * way
				way = way if maxf(absf(at.x), absf(at.z)) < 300.0 else 1e9
			var hit: Variant = WALL.intersects_segment(EYE, EYE + ray * 100.0)
			if hit != null:
				way = minf(way, EYE.distance_to(hit))
			_ways.append(way)


func _apart(a: PackedFloat32Array, b: PackedFloat32Array) -> float:
	var worst := 0.0
	for i in a.size():
		worst = maxf(worst, absf(a[i] - b[i]))
	return worst


func _build() -> void:
	var skin := StandardMaterial3D.new()
	for box: AABB in [AABB(Vector3(-300, -1, -300), Vector3(600, 1, 600)), WALL]:
		var one := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = box.size
		mesh.material = skin
		one.mesh = mesh
		one.position = box.get_center()
		root.add_child(one)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.compositor = Compositor.new()
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	sun.basis = Basis.looking_at(-SUN.normalized(), Vector3.UP)
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.far = 900.0
	camera.fov = 65.0
	camera.transform = Transform3D(Basis.looking_at(LOOK - EYE, Vector3.UP), EYE)
	root.add_child(camera)
	camera.make_current()
	_land = {"camera": camera, "sun": sun, "environment": world.environment, "world": world}


func _check_phase() -> void:
	var rd := RenderingServer.create_local_rendering_device()
	var source := RDShaderSource.new()
	source.source_compute = PHASE_SUM.replace(
		"//LOBES", FileAccess.get_file_as_string("res://riferimento/fase.glslinc")
	)
	var shader := rd.shader_create_from_spirv(rd.shader_compile_spirv_from_source(source))
	var pipe := rd.compute_pipeline_create(shader)
	var out := rd.storage_buffer_create(24)
	var bound := RDUniform.new()
	bound.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	bound.add_id(out)
	var group := rd.uniform_set_create([bound], shader, 0)
	var list := rd.compute_list_begin()
	rd.compute_list_bind_compute_pipeline(list, pipe)
	rd.compute_list_bind_uniform_set(list, group, 0)
	rd.compute_list_dispatch(list, 1, 1, 1)
	rd.compute_list_end()
	rd.submit()
	rd.sync()
	var sums := rd.buffer_get_data(out).to_float32_array()
	for i in 4:
		_say("fase %d: integrale sulla sfera meno 1" % i, absf(sums[i] - 1.0), 0.0005)
	_say("fase: contro il sole / verso il sole", sums[5] / sums[4], 0.1)
	for rid: RID in [group, out, pipe, shader]:
		rd.free_rid(rid)
	rd.free()
