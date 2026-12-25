# PROTOTYPE - NOT FOR PRODUCTION
## Numbers of the real GLSL: the ramped layer against a plain sum, the clouds in one read against
## nubi.glslinc. Exits 1 on failure. ./scatto.sh aria/prova.gd
extends SceneTree

const Kit := preload("gpu_kit.gd")
const Clouds := preload("cloud_map.gd")
const Settings := preload("living_air_settings.gd")
const COUNT := 512
const LAYER_TEST := """
layout(set = 0, binding = 0, std430) restrict writeonly buffer Out { float v[]; } o;
float rnd(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void main() {
	uint id = gl_GlobalInvocationID.x + gl_GlobalInvocationID.y * 64u;
	float s = float(id) + 1.0;
	float tall = 4.0 + 220.0 * rnd(s + 0.1) * rnd(s + 0.9);
	vec4 layer = vec4(0.002 + 0.05 * rnd(s), 1.0 / tall, 60.0 * rnd(s + 0.2), 0.0);
	layer.w = layer.z + 1.0 + 300.0 * rnd(s + 0.3) * rnd(s + 0.8);
	float eye_h = -3.0 + 60.0 * rnd(s + 0.4);
	uint kind = id % 8u;
	float dy = kind == 0u ? 0.0 : kind == 1u ? 1e-6 : kind == 2u ? -1e-6 : rnd(s + 0.5) * 2.0 - 1.0;
	float t = 1.0 + 1400.0 * rnd(s + 0.6) * rnd(s + 0.7);
	if (dy < 0.0) t = min(t, (eye_h + 8.0) / -dy);
	float sum = 0.0;
	float err = 0.0;
	float ds = t / 8192.0;
	for (int i = 0; i < 8192; i++) {
		float at = (float(i) + 0.5) * ds;
		float grown = clamp((at - layer.z) / (layer.w - layer.z), 0.0, 1.0);
		float add = layer.x * exp(-layer.y * (eye_h + dy * at)) * grown * ds - err;
		float next = sum + add;
		err = (next - sum) - add;
		sum = next;
	}
	o.v[id * 2] = air_layer_tau(air_layer(layer, eye_h, dy), t);
	o.v[id * 2 + 1] = min(sum, 60.0);
}
"""
const CLOUD_TEST := """
layout(set = 0, binding = 1, std430) restrict writeonly buffer Out { float v[]; } o;
layout(set = 0, binding = 2) uniform sampler2D shadow_atlas;
layout(set = 0, binding = 7) uniform sampler2D cloud_map;
#define nubi_noise cloud_map
#define nubi_map cloud_map
#define nubi_sun u.sunward.xyz
#define nubi_layer vec4(u.cloud.x, 1400.0, 0.4, 1.2)
#define nubi_wind vec4(0.0, 0.0, 0.0, u.cloud.z)
#define nubi_window u.cloud_window
#define nubi_shift vec4(0.0)
//SEEN
//NUBI
float rnd(float n) { return fract(sin(n * 91.3458) * 47453.5453); }
void main() {
	uint id = gl_GlobalInvocationID.x + gl_GlobalInvocationID.y * 64u;
	float s = float(id);
	vec3 p = vec3(rnd(s) - 0.5, 0.25 * rnd(s + 0.3), rnd(s + 0.6) - 0.5) * 900.0;
	o.v[id * 2] = cloud_through(p, 0.0);
	o.v[id * 2 + 1] = sun_through(p);
}
"""

var _kit: Kit
var _failed := 0


func _initialize() -> void:
	_kit = Kit.new(RenderingServer.get_rendering_device(), "res://aria")
	_layers()
	_cloud_reads()
	_kit.release()
	print("ESITO: ", "tutto torna" if _failed == 0 else "%d prove fallite" % _failed)
	quit(1 if _failed > 0 else 0)


func _layers() -> void:
	var out := _kit.keep(_kit.rd.storage_buffer_create(COUNT * 8))
	var shader := _kit.shader(
		_kit.text("../frazione/air_math.glslinc") + _kit.text("air_ramp.glslinc") + LAYER_TEST
	)
	var given: Array[RDUniform] = [Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, out)]
	_kit.run(shader, _kit.rd.compute_pipeline_create(shader), given, Vector2i(64, COUNT / 64))
	var v := _kit.rd.buffer_get_data(out).to_float32_array()
	var worst := 0.0
	for i in COUNT:
		worst = maxf(worst, absf(v[i * 2] - v[i * 2 + 1]) / maxf(v[i * 2 + 1], 1e-3))
	_check("strato che cresce con la distanza, contro 8192 passi (errore relativo)", worst, 2e-3)


func _cloud_reads() -> void:
	var clouds := Clouds.new(_kit)
	var s := Settings.new()
	for height: float in [0.25, 0.7]:
		var to_sun := Vector3(sqrt(1.0 - height * height), height, 0.0)
		clouds.follow(s, to_sun, Vector3(height, 0, 0) * 1e4)
		clouds.follow(s, to_sun, Vector3.ZERO)
		var f := PackedFloat32Array()
		f.resize(24 * 4 + 28 * 4)
		var rows := {
			3: Vector4(to_sun.x, to_sun.y, to_sun.z, to_sun.y),
			20: Vector4(s.cloud_height, 1.0, s.cloud_penumbra, s.cloud_window / Clouds.SIZE),
			21: clouds.window,
		}
		for row: int in rows:
			for axis in 4:
				f[96 + row * 4 + axis] = rows[row][axis]
		var data := f.to_byte_array()
		var numbers := _kit.keep(_kit.rd.storage_buffer_create(data.size(), data))
		var out := _kit.keep(_kit.rd.storage_buffer_create(COUNT * 8))
		var body := _kit.text("air_data.glslinc") + CLOUD_TEST
		body = body.replace("//SEEN", _kit.text("air_seen.glslinc"))
		body = body.replace("//NUBI", _kit.text("../nubi/nubi.glslinc"))
		var shader := _kit.shader(body)
		var smooth := _kit.sampler(true, false)
		var given: Array[RDUniform] = [
			Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 0, numbers),
			Kit.single(RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER, 1, out),
			Kit.sampled(7, smooth, clouds.map),
			Kit.sampled(2, smooth, clouds.map),
		]
		_kit.run(shader, _kit.rd.compute_pipeline_create(shader), given, Vector2i(64, COUNT / 64))
		var v := _kit.rd.buffer_get_data(out).to_float32_array()
		var mean := 0.0
		var worst := 0.0
		var low := 1.0
		var high := 0.0
		for i in COUNT:
			var off := absf(v[i * 2] - v[i * 2 + 1])
			mean += off / COUNT
			worst = maxf(worst, off)
			low = minf(low, v[i * 2 + 1])
			high = maxf(high, v[i * 2 + 1])
		print("--- sole %.0f gradi, nuvole da %.2f a %.2f" % [rad_to_deg(asin(height)), low, high])
		_check("la prova vede davvero le nuvole (1 - escursione)", 1.0 - (high - low), 0.9)
		_check("nuvole con 1 lettura contro nubi.glslinc, media", mean, 0.02)
		_check("  e nel punto peggiore", worst, 0.08)


func _check(what: String, value: float, limit: float) -> void:
	var ok := value <= limit and not is_nan(value)
	_failed += 0 if ok else 1
	print("%s %s: %.6f (limite %.6f)" % ["ok     " if ok else "FALLITA", what, value, limit])
