## PROTOTYPE - NOT FOR PRODUCTION
## Numeric tests of nubi.glslinc and lontano.glslinc on the GPU (software is fine):
## `./scatto.sh nubi/prova.gd`. Exits 1 if a test fails.
extends SceneTree

const Common := preload("res://nubi/comune.gd")
const NubiMap := preload("res://nubi/nubi_map.gd")
const SKY_FILE := "../../assets/art/shaders/storybook_sky.gdshader"
const CODE := """
layout(local_size_x = 8) in;
layout(set = 0, binding = 0) uniform sampler2D nubi_noise;
layout(set = 0, binding = 1) uniform sampler2D nubi_map;
layout(set = 0, binding = 2, std140) uniform U {
	vec4 sun; vec4 layer; vec4 wind; vec4 window; vec4 shift;
	vec4 low; vec4 high; vec4 low_ext; vec4 high_ext; vec4 low_alb; vec4 high_alb;
	vec4 fsun; vec4 fsky; vec4 clear_at;
} cfg;
#define nubi_sun cfg.sun.xyz
#define nubi_layer cfg.layer
#define nubi_wind cfg.wind
#define nubi_window cfg.window
#define nubi_shift cfg.shift
#define far_low cfg.low
#define far_high cfg.high
#define far_low_ext cfg.low_ext.xyz
#define far_high_ext cfg.high_ext.xyz
#define far_low_albedo cfg.low_alb.xyz
#define far_high_albedo cfg.high_alb.xyz
#define far_sun cfg.fsun.xyz
#define far_sky cfg.fsky.xyz
#define far_clear cfg.clear_at.xy
//#NUBI
//#LONTANO
// The function of the game's sky, copied from its file at run time.
#define cloud_noise nubi_noise
#define cloud_place cfg.shift.zw
#define cloud_speed 0.0063
#define brush_strength 0.6
#define cloud_coverage cfg.layer.z
#define cloud_softness 0.18
//#SKY
struct Query { vec4 a; vec4 b; };
struct Answer { vec4 c; vec4 d; };
layout(set = 0, binding = 3, std430) restrict readonly buffer In { Query q[]; } queries;
layout(set = 0, binding = 4, std430) restrict writeonly buffer Out { Answer r[]; } answers;
layout(push_constant, std430) uniform P { int mode; int count; int steps; float local_sigma; } p;

const float SCENE_SHADOW = 0.3;

// Brute force over [t0, t1] of the same medium, one cloud read per step. With `near` the
// cell volume is imitated: local air and a scene shadow that fade out before FAR_END.
FarAir brute(vec3 ro, vec3 rd, float t0, float t1, bool near, bool fade) {
	FarAir air;
	air.light = vec3(0.0);
	air.trans = vec3(1.0);
	float dt = (t1 - t0) / float(p.steps);
	float phase = far_phase(dot(rd, nubi_sun));
	vec3 carry = vec3(0.0);
	vec3 depth = vec3(0.0);
	vec3 depth_carry = vec3(0.0);
	for (int i = 0; i < p.steps; i++) {
		float t = t0 + (float(i) + 0.5) * dt;
		vec3 at = ro + rd * t;
		float ramp = far_ramp(t);
		float low = far_density(far_low, at.y) * ramp * dt;
		float high = far_density(far_high, at.y) * ramp * dt;
		float local = near ? p.local_sigma * (fade ? far_near_weight(t) : 1.0) * dt : 0.0;
		float seen = sun_through(at);
		if (near) {
			seen *= mix(1.0, SCENE_SHADOW, fade ? far_near_weight(t) : 1.0);
		}
		vec3 ext = low * far_low_ext + high * far_high_ext + vec3(local);
		vec3 sca = low * far_low_ext * far_low_albedo + high * far_high_ext * far_high_albedo
				+ vec3(local);
		vec3 source = far_sun * phase * seen + far_sky;
		vec3 share = vec3(far_expm(ext.r), far_expm(ext.g), far_expm(ext.b));
		// Kahan: thousands of small terms in float32.
		vec3 term = air.trans * sca * share * source - carry;
		vec3 sum = air.light + term;
		carry = (sum - air.light) - term;
		air.light = sum;
		// The depth is summed, not the transmittance multiplied: 8192 products round one way.
		term = ext - depth_carry;
		sum = depth + term;
		depth_carry = (sum - depth) - term;
		depth = sum;
		air.trans = exp(-depth);
	}
	return air;
}

void main() {
	int i = int(gl_GlobalInvocationID.x);
	if (i >= p.count) {
		return;
	}
	vec4 a = queries.q[i].a;
	vec4 b = queries.q[i].b;
	vec4 c = vec4(0.0);
	vec4 d = vec4(0.0);
	if (p.mode == 0) {
		// Point: sun_through, and the cloud evaluated directly where its sun ray meets it.
		float slope = max(nubi_sun.y, 0.1);
		vec2 X = a.xz + nubi_sun.xz * ((nubi_layer.x - a.y) / slope);
		float lod = log2(nubi_window.z / nubi_window.w / (nubi_layer.y / 512.0));
		c = vec4(sun_through(a.xyz), nubi_beer(X, lod), 0.0, 0.0);
	} else if (p.mode == 1) {
		FarAir air = far_air(a.xyz, b.xyz, a.w, b.w);
		c.rgb = air.light;
		d.rgb = air.trans;
	} else if (p.mode == 2) {
		FarAir air = brute(a.xyz, b.xyz, a.w, b.w, false, false);
		c.rgb = air.light;
		d.rgb = air.trans;
	} else if (p.mode == 3 || p.mode == 4) {
		// Composite up to distance b.w: volume to FAR_END, then the closed formula.
		bool fade = p.mode == 3;
		FarAir air = brute(a.xyz, b.xyz, 0.0, min(b.w, FAR_END), true, fade);
		if (b.w > FAR_END) {
			FarAir far_part = far_air(a.xyz, b.xyz, FAR_END, b.w);
			air.light += air.trans * far_part.light;
			air.trans *= far_part.trans;
		}
		c.rgb = air.light;
		d.rgb = air.trans;
	} else {
		// Sky function against ours, at uv = a.xy, time a.z.
		vec2 wind = nubi_wind.xy;
		c = vec4(cloud_density(a.xy, wind, a.z), nubi_sky_density(a.xy, wind, a.z, -8.0), 0.0, 0.0);
	}
	answers.r[i].c = c;
	answers.r[i].d = d;
}
"""

var _rd: RenderingDevice
var _map: NubiMap
var _programs := {}
var _ubo: RID
var _failed := 0
var _rng := RandomNumberGenerator.new()


func _initialize() -> void:
	_rng.seed = 5
	_rd = RenderingServer.create_local_rendering_device()
	_map = NubiMap.new(_rd)
	_test_sky()
	_test_shadow()
	_test_touch()
	_test_formula()
	_test_extremes()
	_test_handover()
	print("\nbytes: map %d, noise %d" % [NubiMap.bytes(), 512 * 512 * 4 * 4 / 3])
	for entry: Array in _programs.values():
		_rd.free_rid(entry[1])
		_rd.free_rid(entry[0])
	_rd.free_rid(_ubo)
	_map.release()
	_rd.free()
	print("FALLITE: %d" % _failed)
	quit(1 if _failed > 0 else 0)


func _check(name: String, ok: bool, detail: String) -> void:
	if not ok:
		_failed += 1
	print("%s  %s: %s" % ["ok  " if ok else "FAIL", name, detail])


## Bakes the map and writes the uniform block for a sun, a coverage and a penumbra.
func _setup(sun: Vector3, coverage: float, penumbra: float) -> void:
	var params := Common.cloud_params(sun, Vector3(0, 14, 0), coverage, penumbra)
	_map.bake(params)
	var light := Common.air_light(Common.HOURS["basso"])
	var block := params.duplicate()
	for key: String in [
		"far_low", "far_high", "far_low_ext", "far_high_ext", "far_low_albedo", "far_high_albedo"
	]:
		var value: Variant = Common.HAZE[key]
		if value is Vector4:
			block.append(value)
		else:
			block.append(_wide(value))
	block.append(_wide(light.far_sun))
	block.append(_wide(light.far_sky))
	var clear: Vector2 = Common.HAZE.far_clear
	block.append(Vector4(clear.x, clear.y, 0.0, 0.0))
	var bytes := PackedVector4Array(block).to_byte_array()
	if _ubo.is_valid():
		_rd.free_rid(_ubo)
	_ubo = _rd.uniform_buffer_create(bytes.size(), bytes)


func _wide(v: Vector3) -> Vector4:
	return Vector4(v.x, v.y, v.z, 0.0)


func _program(far_steps: int) -> Array:
	if not _programs.has(far_steps):
		var sky := FileAccess.get_file_as_string(
			ProjectSettings.globalize_path("res://") + SKY_FILE
		)
		var from := sky.find("float cloud_density(")
		var body := sky.substr(from, sky.find("\n}\n", from) - from + 3)
		var code := (
			("#version 450\n#define FAR_STEPS %d\n" % far_steps)
			+ (
				CODE
				. replace("//#NUBI", NubiMap.source("nubi.glslinc"))
				. replace("//#LONTANO", NubiMap.source("lontano.glslinc"))
				. replace("//#SKY", body)
			)
		)
		var shader := NubiMap.compile(_rd, code)
		_programs[far_steps] = [shader, _rd.compute_pipeline_create(shader)]
	return _programs[far_steps]


## Runs one mode over queries (pairs of Vector4); returns the pairs of answers.
func _run(
	mode: int, queries: Array[Vector4], steps := 4096, local := 0.0, far_steps := 12
) -> PackedVector4Array:
	var program := _program(far_steps)
	var data := PackedVector4Array(queries).to_byte_array()
	var count := queries.size() / 2
	var input := _rd.storage_buffer_create(data.size(), data)
	var output := _rd.storage_buffer_create(data.size())
	var buffer := RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER
	var sampled := RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	var set0: Array[RDUniform] = [
		NubiMap.uniform(sampled, 0, [_map.repeat_sampler, _map.noise]),
		NubiMap.uniform(sampled, 1, [_map.clamp_sampler, _map.map]),
		NubiMap.uniform(RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, 2, [_ubo]),
		NubiMap.uniform(buffer, 3, [input]),
		NubiMap.uniform(buffer, 4, [output]),
	]
	var group := _rd.uniform_set_create(set0, program[0], 0)
	var push := PackedInt32Array([mode, count, steps]).to_byte_array()
	push.append_array(PackedFloat32Array([local]).to_byte_array())
	var list := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(list, program[1])
	_rd.compute_list_bind_uniform_set(list, group, 0)
	_rd.compute_list_set_push_constant(list, push, push.size())
	_rd.compute_list_dispatch(list, ceili(count / 8.0), 1, 1)
	_rd.compute_list_end()
	_rd.submit()
	_rd.sync()
	var bytes := _rd.buffer_get_data(output)
	for rid: RID in [group, input, output]:
		_rd.free_rid(rid)
	return bytes.to_vector4_array()


func _test_sky() -> void:
	_setup(Common.to_sun(30.0, 150.0), Common.COVERAGE, 0.0)
	var queries: Array[Vector4] = []
	for i in 2000:
		queries.append(Vector4(_rng.randf_range(-2, 2), _rng.randf_range(-2, 2), 40.0, 0))
		queries.append(Vector4.ZERO)
	var out := _run(5, queries)
	var worst := 0.0
	var spread := Vector2(1, 0)
	for i in 2000:
		var v := out[i * 2]
		worst = maxf(worst, absf(v.x - v.y))
		spread = Vector2(minf(spread.x, v.x), maxf(spread.y, v.x))
	_check(
		"same drawing as storybook_sky",
		worst < 1e-5 and spread.y - spread.x > 0.9,
		"2000 points, worst difference %.7f, cloud from %.2f to %.2f" % [worst, spread.x, spread.y]
	)


## Ground points and air points on the same sun ray must get the same shadow.
func _test_shadow() -> void:
	for elevation: float in [14.0, 52.0]:
		var sun := Common.to_sun(elevation, 150.0)
		for penumbra: float in [0.0, Common.PENUMBRA]:
			_setup(sun, Common.COVERAGE, penumbra)
			var queries: Array[Vector4] = []
			for i in 1500:
				var ground := Vector3(
					_rng.randf_range(-400, 400),
					_rng.randf_range(-4, 20),
					_rng.randf_range(-500, 100)
				)
				var air := ground + sun * (_rng.randf_range(20.0, 120.0) / sun.y)
				for at: Vector3 in [ground, air]:
					queries.append(Vector4(at.x, at.y, at.z, 0))
					queries.append(Vector4.ZERO)
			var out := _run(0, queries)
			var worst := 0.0
			var mean := 0.0
			var square := 0.0
			var lit := Vector2(1, 0)
			for i in 1500:
				var g := out[i * 4]
				var a := out[i * 4 + 2]
				worst = maxf(worst, absf(g.x - a.x))
				mean += absf(g.x - a.x) / 1500.0
				square += (g.x - g.y) * (g.x - g.y) / 1500.0
				lit = Vector2(minf(lit.x, g.x), maxf(lit.y, g.x))
			var label := "sun %d deg, penumbra %.3f" % [int(elevation), penumbra]
			var limit := 0.01 if penumbra == 0.0 else 0.2
			_check(
				"ground = air on the sun ray, " + label,
				worst < limit,
				"worst %.4f, mean %.4f; light from %.2f to %.2f" % [worst, mean, lit.x, lit.y]
			)
			if penumbra == 0.0:
				_check(
					"map against the direct cloud, " + label,
					sqrt(square) < 0.02 and lit.y - lit.x > 0.6,
					"rms %.4f" % sqrt(square)
				)


## Down on the ground the air has the shadow of the ground itself, whatever the penumbra; over
## the clouds there is none.
func _test_touch() -> void:
	var worst: Array[float] = [0.0, 0.0]
	var above := 1.0
	for elevation: float in [6.0, 14.0, 52.0]:
		_setup(Common.to_sun(elevation, 150.0), Common.COVERAGE, Common.PENUMBRA)
		var queries: Array[Vector4] = []
		for i in 500:
			var at := Vector3(_rng.randf_range(-400, 400), 3.0, _rng.randf_range(-500, 100))
			for lift: float in [0.0, 0.01, 1.0, 400.0]:
				queries.append(Vector4(at.x, at.y + lift, at.z, 0))
				queries.append(Vector4.ZERO)
		var out := _run(0, queries)
		for i in 500:
			for k in 2:
				worst[k] = maxf(worst[k], absf(out[i * 8].x - out[i * 8 + 2 + k * 2].x))
			above = minf(above, out[i * 8 + 6].x)
	_check(
		"the air meets the ground in the same shadow",
		worst[0] < 0.004 and worst[1] < 0.06 and above == 1.0,
		"worst %.5f at 1 cm, %.4f at 1 m; over the clouds %.2f" % [worst[0], worst[1], above]
	)


## Rays for the formula: up, down, level, toward the sun, high eye, below the base.
func _rays(sun: Vector3) -> Array[Vector4]:
	var queries: Array[Vector4] = []
	var fixed: Array = [
		[Vector3(0, 14, 85), Vector3(0, 0, -1), 600.0],
		[Vector3(0, 14, 85), Vector3(0, 1, 0), 2000.0],
		[Vector3(0, 80, 0), Vector3(0, -1, 0), 80.0],
		[Vector3(0, 14, 85), Vector3(sun.x, sun.y, sun.z), 1500.0],
		[Vector3(0, 300, 0), Vector3(0.6, -0.4, -0.69), 700.0],
		[Vector3(0, -20, 0), Vector3(1, 0.001, 0), 500.0],
	]
	for one: Array in fixed:
		var eye: Vector3 = one[0]
		var dir: Vector3 = (one[1] as Vector3).normalized()
		queries.append(Vector4(eye.x, eye.y, eye.z, 0))
		queries.append(Vector4(dir.x, dir.y, dir.z, one[2]))
	for i in 250:
		var eye := Vector3(
			_rng.randf_range(-100, 100), _rng.randf_range(2, 40), _rng.randf_range(-100, 100)
		)
		var turn := _rng.randf() * TAU
		var dir := Vector3(cos(turn), _rng.randf_range(-0.05, 0.25), sin(turn)).normalized()
		queries.append(Vector4(eye.x, eye.y, eye.z, 0))
		queries.append(Vector4(dir.x, dir.y, dir.z, _rng.randf_range(100, 900)))
	return queries


## Worst and mean error of light (relative to the reference, floor 0.02) and of transmittance.
func _errors(out: PackedVector4Array, ref: PackedVector4Array) -> Array[float]:
	var worst := 0.0
	var mean := 0.0
	var trans := 0.0
	var count := out.size() / 2
	for i in count:
		var a := out[i * 2]
		var b := ref[i * 2]
		var scale := maxf(Vector3(b.x, b.y, b.z).length(), 0.02)
		var error := Vector3(a.x - b.x, a.y - b.y, a.z - b.z).length() / scale
		worst = maxf(worst, error)
		mean += error / count
		var d := out[i * 2 + 1] - ref[i * 2 + 1]
		trans = maxf(trans, maxf(absf(d.x), maxf(absf(d.y), absf(d.z))))
	return [worst, mean, trans]


func _test_formula() -> void:
	for elevation: float in [14.0, 52.0]:
		var sun := Common.to_sun(elevation, 150.0)
		for coverage: float in [0.0, Common.COVERAGE]:
			_setup(sun, coverage, Common.PENUMBRA)
			var rays := _rays(sun)
			var ref := _run(2, rays)
			var label := (
				"sun %d deg, %s" % [int(elevation), "clear" if coverage == 0.0 else "clouds"]
			)
			for steps: int in [8, 12]:
				var e := _errors(_run(1, rays, 4096, 0.0, steps), ref)
				var text := (
					"light mean %.2f%% worst %.1f%%, trans worst %.4f"
					% [e[1] * 100.0, e[0] * 100.0, e[2]]
				)
				if steps == 8:
					print("      %d segments, %s: %s" % [steps, label, text])
					continue
				var limit := 0.03 if coverage == 0.0 else 0.15
				_check(
					"formula against 4096 steps, " + label,
					e[0] < limit and e[1] < limit / 3.0 and e[2] < 0.01,
					text
				)


## Nothing infinite or negative: vertical, level, far, from very low and very high, sun at
## and under the horizon.
func _test_extremes() -> void:
	var bad := 0
	var total := 0
	for sun: Vector3 in [
		Common.to_sun(0.0, 150.0),
		Common.to_sun(-10.0, 150.0),
		Common.to_sun(90.0, 0.0),
		Common.to_sun(3.0, 150.0)
	]:
		_setup(sun, Common.COVERAGE, Common.PENUMBRA)
		var rays: Array[Vector4] = []
		for y: float in [-500.0, -4.0, 0.0, 14.0, 300.0, 301.0, 5000.0]:
			for dir: Vector3 in [
				Vector3.UP,
				Vector3.DOWN,
				Vector3.RIGHT,
				Vector3(1, 1e-7, 0),
				Vector3(1, -1e-7, 0),
				Vector3(0.7, -0.7, 0),
				sun
			]:
				for reach: float in [0.0, 0.001, 160.0, 100000.0]:
					var d := dir.normalized()
					rays.append(Vector4(0, y, 0, 0))
					rays.append(Vector4(d.x, d.y, d.z, reach))
		var out := _run(1, rays)
		for i in out.size() / 2:
			var light := out[i * 2]
			var trans := out[i * 2 + 1]
			total += 1
			for k in 3:
				if not is_finite(light[k]) or not is_finite(trans[k]) or light[k] < 0.0:
					bad += 1
				elif trans[k] < 0.0 or trans[k] > 1.0001:
					bad += 1
	_check("extremes", bad == 0, "%d rays, %d bad values" % [total, bad])


## Value and slope of the composite radiance at FAR_END.
func _test_handover() -> void:
	var h := 1.0
	for coverage: float in [0.0, Common.COVERAGE]:
		var sun := Common.to_sun(14.0, 150.0)
		_setup(sun, coverage, Common.PENUMBRA)
		for fade: bool in [true, false]:
			var rays: Array[Vector4] = []
			for i in 64:
				var turn := TAU * i / 64.0
				var dir := Vector3(cos(turn), 0.03, sin(turn)).normalized()
				for d: float in [160.0 - 2.0 * h, 160.0 - h, 160.0, 160.0 + h, 160.0 + 2.0 * h]:
					rays.append(Vector4(0, 14, 0, 0))
					rays.append(Vector4(dir.x, dir.y, dir.z, d))
			var out := _run(3 if fade else 4, rays, 8192, 0.004)
			var jump := 0.0
			var kink := 0.0
			var slope := 0.0
			var share := 0.0
			for i in 64:
				var v: Array[float] = []
				for k in 5:
					var c := out[(i * 5 + k) * 2]
					v.append(c.x * 0.2126 + c.y * 0.7152 + c.z * 0.0722)
				var left := (v[2] - v[0]) / (2.0 * h)
				var right := (v[4] - v[2]) / (2.0 * h)
				slope += absf(left) / 64.0
				kink = maxf(kink, absf(right - left))
				share = maxf(share, absf(right - left) / maxf(absf(left), 1e-6))
				# Value step: what the two sides predict for 160 m.
				jump = maxf(jump, absf((v[1] + left * h) - (v[3] - right * h)))
			var label := "clear" if coverage == 0.0 else "clouds"
			var text := (
				"value step %.6f, worst slope change %.0f%% of the ray's own slope (mean %.7f/m)"
				% [jump, share * 100.0, slope]
			)
			if fade:
				_check("handover at 160 m, " + label, jump < 0.0005 and share < 0.25, text)
			else:
				_check("control: a hard cut is seen, " + label, kink > slope * 0.5, text)
