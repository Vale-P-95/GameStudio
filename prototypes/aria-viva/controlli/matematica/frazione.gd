## ./scatto.sh controlli/matematica/frazione.gd : inverse of tau, tau from high eyes, the 12-sample
## estimator with the heavy air in it. Everything runs the real air_math/air_march.
extends SceneTree

const Bench := preload("banco.gd")
const RND := "float rnd(float n){uint x=uint(n*1000.0)*747796405u+2891336453u;x=((x>>((x>>28u)+4u))^x)*277803737u;x^=x>>22u;return float(x>>8u)/16777216.0;}\n"


func _initialize() -> void:
	var b := Bench.new()
	var math := Bench.text("frazione/air_math.glslinc")
	_inverse(b, math)
	_high_eye(b, math)
	_estimator(b, math)
	_deep(b, math)
	quit()


## Default layers of air_fraction.gd; eye height over y_ref, slope of the ray, end on the ground.
func _inverse(b: Bench, math: String) -> void:
	print("INVERSE eye_h dir_y steps(n=12): worst |t-t_exact| (m) and worst error of 1-T, 7 passes")
	for low: float in [4.0, 8.0, 14.0]:
		for h: float in [10.0, 30.0, 60.0, 100.0, 200.0]:
			for dy: float in [-0.7, -0.2, -0.05, 0.2, 0.7]:
				var body := RND + math + """
void main() {
	int id = int(gl_GlobalInvocationID.x);
	vec4 l = vec4(0.022, 1.0 / %f, 0.0008, 1.0 / 130.0);
	float oh = %f; float dy = %f;
	float t_max = dy < 0.0 ? oh / -dy : 1500.0;
	if (dy > 0.0) oh = 0.0;
	float total = min(air_tau(l, oh, dy, t_max), 9.0);
	float share = 1.0 - exp(-total);
	float goal = -log(1.0 - share * (float(id) + 0.5) / 256.0);
	float t = air_distance(l, oh, dy, goal, t_max);
	float a = 0.0; float z = t_max;
	for (int i = 0; i < 40; i++) { float m = 0.5 * (a + z); if (air_tau(l, oh, dy, m) < goal) a = m; else z = m; }
	o.v[id*3] = abs(t - a); o.v[id*3+1] = abs(exp(-air_tau(l, oh, dy, t)) - exp(-goal)); o.v[id*3+2] = a;
}""" % [low, h, dy]
				var v := b.run(body, 256, 3)
				var w := 0.0
				var e := 0.0
				for i in 256:
					w = maxf(w, v[i * 3])
					e = maxf(e, v[i * 3 + 1])
				if e > 0.002 or w > 1.0:
					print("  H %.0f eye %.0f dy %.2f: %.1f m, %.4f" % [low, h, dy, w, e])


func _high_eye(b: Bench, math: String) -> void:
	print("TAU straight down from high eyes to y_ref (exact = 0.022*8 + 0.0008*130*(1-e))")
	for h: float in [100.0, 400.0, 470.0, 490.0, 520.0, 600.0, 700.0]:
		var v := b.run(math + "void main(){ vec4 l=vec4(0.022,0.125,0.0008,1.0/130.0); o.v[0]=air_tau(l,%f,-1.0,%f);}" % [h, h], 1, 1)
		# Proposed: write the depth from the denser end, as far_depth of nubi/lontano.glslinc does.
		var cured := b.run(math + """void main(){ vec4 l=vec4(0.022,0.125,0.0008,1.0/130.0); float t=%f;
	vec2 a = air_layers(l, min(t, 0.0)); vec2 x = abs(l.yw * t);
	o.v[0] = t * (a.x * air_expm1_over(x.x) + a.y * air_expm1_over(x.y)); }""" % h, 1, 1)
		print("  %.0f m: %.4f, from the denser end %.4f, exact %.4f" % [h, v[0], cured[0], 0.176 * (1 - exp(-h / 8)) + 0.104 * (1 - exp(-h / 130))])
	print("TAU level ray below y_ref: 80, 96, 120, 160 m under")
	for h: float in [80.0, 96.0, 120.0, 160.0]:
		var v := b.run(math + "void main(){ vec4 l=vec4(0.022,0.125,0.0008,1.0/130.0); o.v[0]=air_tau(l,%f,0.0,1.0);}" % [-h], 1, 1)
		print("  %.0f m: sigma %.1f 1/m" % [h, v[0]])


## A real bank of heavy air: ground at y=-4+slope, thick 3..7 m, sigma as heavy_sigma's profile.
func _estimator(b: Bench, math: String) -> void:
	print("ESTIMATOR 12 samples, mean of 64 jitters; bank over the ground, default layers")
	for bank: Vector2 in [Vector2(3, 0.02), Vector2(1.5, 0.05), Vector2(3, 0.3)]:
		for mode: int in [0, 1]:
			var body := RND + math + """
float air_sun_seen(vec3 p, float t) { return step(0.0, sin(p.x * 0.12 + 1.0) + 0.3); }
float air_noise(vec3 p) { return 0.0; }
float heavy_sigma(vec3 p) { float s = clamp((p.y + 4.0) / max(%f, 0.01), 0.0, 1.0); return %f * 2.0 * (1.0 - s*s*(3.0-2.0*s)) * step(p.y, %f - 4.0); }
""" % [bank.x, bank.y, bank.x] + Bench.text("frazione/air_march.glslinc") + """
void main() {
	int id = int(gl_GlobalInvocationID.x); float s = float(id) * 7.0 + 3.0;
	AirRay r; r.layers = vec4(0.022, 0.125, 0.0008, 1.0/130.0); r.y_ref = -4.0; r.start = 8.0; r.sin_sun = 0.4; r.sun_fade = 1.0;
	r.noise_strength = 0.0; r.noise_period = 5.0;
	float turn = 6.2831 * rnd(s);
	bool down = %d == 0;
	r.eye = vec3(0.0, down ? 5.0 + 30.0 * rnd(s + 1.0) : -4.0 + 1.7, 0.0);
	float dy = down ? -0.03 - 0.6 * rnd(s + 2.0) : -0.002 + 0.3 * rnd(s + 2.0);
	r.dir = normalize(vec3(cos(turn), dy, sin(turn)));
	r.end = down ? (r.eye.y + 4.0) / -r.dir.y : (r.dir.y < 0.0 ? 1.7 / -r.dir.y : 1500.0);
	r.end = max(r.end, 9.0);
	int n = 20000; float a = 0.0; float z = r.end - r.start; float tau = 0.0; float lit = 0.0; float thr = 1.0; float inn = 0.0;
	for (int i = 0; i < n; i++) {
		float u0 = float(i) / float(n); float u1 = float(i + 1) / float(n);
		float t0 = z * u0 * u0; float t1 = z * u1 * u1; float t = 0.5 * (t0 + t1) + r.start; vec3 p = r.eye + r.dir * t;
		vec2 h = air_layers(r.layers, p.y - r.y_ref); float x = (h.x + h.y + heavy_sigma(p)) * (t1 - t0);
		float w = thr * (1.0 - exp(-x)); inn += w; lit += w * air_sun_seen(p, t) * air_sun_left(r.layers, p.y - r.y_ref, r.sin_sun); thr *= exp(-x);
	}
	float closed = air_tau(r.layers, r.eye.y + r.dir.y * r.start - r.y_ref, r.dir.y, z);
	float mx = 0.0; float my = 0.0; float sq = 0.0;
	for (int k = 0; k < 64; k++) { vec3 m = air_march(r, 12, fract(rnd(s + 3.0) + 0.618034 * float(k))); mx += m.x / 64.0; my += m.y / 64.0; sq += m.y * m.y / 64.0; }
	// what the screen gets: 1-T from the averaged extra (compose), light = that * fraction
	float shown = 1.0 - exp(-max(closed + my, 0.0));
	o.v[id*6] = inn; o.v[id*6+1] = shown; o.v[id*6+2] = lit; o.v[id*6+3] = shown * mx; o.v[id*6+4] = sqrt(max(sq - my*my, 0.0)); o.v[id*6+5] = r.end;
}""" % mode
			var n := 200
			var v := b.run(body, n, 6)
			var me := 0.0
			var ma := 0.0
			var wo := 0.0
			var li := 0.0
			var ref := 0.0
			var sd := 0.0
			for i in n:
				var d := v[i * 6 + 1] - v[i * 6]
				me += d / n
				ma += absf(d) / n
				if absf(d) > absf(wo):
					wo = d
				li += (v[i * 6 + 3] - v[i * 6 + 2]) / n
				ref += v[i * 6] / n
				sd += v[i * 6 + 4] / n
			print("  bank %s %s: true 1-T %.3f; error mean %+.3f abs %.3f worst %+.3f; light mean %+.3f; sd of extra per frame %.3f" % [bank, "down" if mode == 0 else "in it", ref, me, ma, wo, li, sd])


## Rays that end far below y_ref (sky under the horizon, a valley), and denser air than the default.
func _deep(b: Bench, math: String) -> void:
	print("INVERSE, hard cases: worst error of T over 256 goals; the goals reached wrong by > 0.01 in T")
	# Proposed start of the walk going down: each layer alone, inverted, is already an upper bound.
	var cured := math.replace(
		"float t = dy >= 0.0 ? 0.0 : t_max;",
		"""float t = 0.0;
	if (dy < 0.0) {
		vec2 k = max(-layers.yw * dy, 1e-9);
		vec2 alone = log(1.0 + goal * k / max(air_layers(layers, oh), 1e-30)) / k;
		t = min(t_max, min(alone.x, alone.y));
	}"""
	)
	assert(cured != math)
	for one: Array in [
		[0.022, 8.0, 0.0008, 10.0, -0.02, 1500.0], [0.022, 8.0, 0.0008, 10.0, -0.05, 1500.0],
		[0.022, 8.0, 0.0008, 10.0, -0.1, 1500.0], [0.022, 8.0, 0.0008, 10.0, -0.3, 1500.0], [0.022, 8.0, 0.0008, 10.0, -1.0, 1500.0],
		[0.022, 8.0, 0.0008, 60.0, -0.1, 1500.0], [0.022, 8.0, 0.0008, 30.0, -0.7, 130.0],
		[0.1, 8.0, 0.0003, 40.0, -0.3, 133.0], [0.3, 4.0, 0.0002, 40.0, -0.3, 133.0],
		[0.3, 4.0, 0.0002, 80.0, -0.7, 114.0], [0.5, 3.0, 0.0001, 60.0, -0.5, 120.0],
		[0.3, 4.0, 0.0002, 1.0, 0.1, 1500.0], [0.022, 8.0, 0.0, 60.0, -0.5, 120.0], [0.022, 8.0, 0.0, 100.0, -0.5, 200.0],
	]:
		for cure: bool in [false, true]:
			var body: String = (cured if cure else math) + """
void main() {
	int id = int(gl_GlobalInvocationID.x);
	vec4 l = vec4(%f, 1.0 / %f, %f, 1.0 / 130.0);
	float oh = %f; float dy = %f; float t_max = %f;
	float total = min(air_tau(l, oh, dy, t_max), 9.0);
	float goal = -log(1.0 - (1.0 - exp(-total)) * (float(id) + 0.5) / 256.0);
	float t = air_distance(l, oh, dy, goal, t_max);
	o.v[id*3] = air_tau(l, oh, dy, t_max); o.v[id*3+1] = abs(exp(-air_tau(l, oh, dy, t)) - exp(-goal)); o.v[id*3+2] = t;
}""" % one
			var v := b.run(body, 256, 3)
			var e := 0.0
			var many := 0
			var odd := 0
			for i in 256:
				e = maxf(e, v[i * 3 + 1])
				many += int(v[i * 3 + 1] > 0.01)
				odd += int(not is_finite(v[i * 3 + 2]))
			print(("  CURED" if cure else "  as is") + " low %.3f H %.0f haze %.4f, eye %.0f, dy %.2f, to %.0f m: tau %s, worst %.3f, wrong %d of 256, NaN %d" % (one + [v[0], e, many, odd]))
