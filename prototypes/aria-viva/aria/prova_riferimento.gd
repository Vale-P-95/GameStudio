# PROTOTYPE - NOT FOR PRODUCTION
## The effect against riferimento/ (512 plain steps, code written by others) with the same air:
## base layers that grow in, flowing fog with its own shadow, shafts. Writes
## out/aria/rif_<view>_aria.bin and rif_<view>_q<n>_aria.bin, to be judged with
##   python3 metro/confronta.py out/aria/rif_muro_aria.bin out/aria/rif_muro_q0_aria.bin --severo
## ./scatto.sh aria/prova_riferimento.gd -- [muro]
extends SceneTree

const Scena := preload("scena.gd")
const Reference := preload("res://riferimento/riferimento.gd")
const Kit := preload("gpu_kit.gd")
const OUT := "res://out/aria/rif_%s"
const REACH := 400.0
const LOBES := Vector3(0.7, -0.2, 0.35)
## The reference knows one light for all and no colour in the extinction: the air is set to that.
## What each medium does with the light goes into the shares of sun and sky it gives back.
const AIR := """
layout(set = 1, binding = 0) uniform sampler2D near_map;
layout(set = 1, binding = 1) uniform sampler2D far_map;
layout(set = 1, binding = 2) uniform sampler2D near_ground;
layout(set = 1, binding = 3) uniform sampler2D far_ground;
layout(set = 1, binding = 4) uniform sampler2D wake_map;
layout(set = 1, binding = 5) uniform sampler3D heavy_noise;
#define HEAVY_NEAR near_map
#define HEAVY_FAR far_map
#define HEAVY_NEAR_GROUND near_ground
#define HEAVY_FAR_GROUND far_ground
#define HEAVY_WAKE wake_map
#define HEAVY_NOISE heavy_noise
#define HEAVY_NEAR_WINDOW @NEAR_W@
#define HEAVY_FAR_WINDOW @FAR_W@
#define HEAVY_WAKE_WINDOW @WAKE_W@
#define HEAVY_WIND @WIND_W@
#define HEAVY_TIME @TIME_W@
//PASTE
float grown(vec3 p, float from, float to) {
	return clamp((distance(p, g.cam[3].xyz) - from) / (to - from), 0.0, 1.0);
}
float base_sigma(vec3 p) {
	vec4 a = @LOW_W@;
	vec4 b = @HIGH_W@;
	return a.x * exp((@BASE_Y@ - p.y) / a.y) * grown(p, a.z, a.w)
			+ b.x * exp((@BASE_Y@ - p.y) / b.y) * grown(p, b.z, b.w);
}
vec2 fog_sigma(vec3 p) { return @FOG_GAIN@ * heavy_sigma_depth(heavy_column(p.xz), p); }
float sun_over(vec3 p) {
	vec4 a = @LOW_W@;
	vec4 b = @HIGH_W@;
	float above = a.x * a.y * exp((@BASE_Y@ - p.y) / a.y) + b.x * b.y * exp((@BASE_Y@ - p.y) / b.y);
	return mix(1.0, exp(-above / SUNWARD.y), @SUN_FADE@);
}
float sun_through(vec3 p) {
	vec2 fog = fog_sigma(p);
	float base = base_sigma(p);
	float way = fog.y / SUNWARD.y;
	float own = exp(-way) + @DEEP_SHARE@ * exp(-@DEEP_REACH@ * way);
	return sun_over(p) * (base + fog.x * own) / max(base + fog.x, 1e-9);
}
#define HAS_SKY_THROUGH
float sky_through(vec3 p) {
	vec2 fog = fog_sigma(p);
	float base = base_sigma(p);
	float own = @SKY_FLOOR@ + (1.0 - @SKY_FLOOR@) * exp(-@SKY_DIMS@ * fog.y);
	return (base + fog.x * own) / max(base + fog.x, 1e-9);
}
// Last: from here on `heavy_sigma` is all the air there is.
#define heavy_sigma all_sigma
float all_sigma(vec3 p) { return base_sigma(p) + fog_sigma(p).x; }
vec4 local_air(vec3 p) { return vec4(1.0, 1.0, 1.0, 0.0); }
"""

var _scene: Scena
var _kit: Kit


func _initialize() -> void:
	var views := OS.get_cmdline_user_args()
	if views.is_empty():
		views = PackedStringArray(["muro"])
	_scene = Scena.new(root, views[0])
	_kit = Kit.new(RenderingServer.get_rendering_device(), "res://aria")
	var truth := Reference.new()
	truth.attach(_scene.land)
	truth.reach = REACH
	truth.lobes = LOBES
	var given := _given(truth)
	var numbers := Scena.Settings.new()
	numbers.take(given)
	truth.air = _text(numbers)
	truth.air_uniforms = _uniforms.bind(_kit.sampler(true, true))
	for view in views:
		_scene.look(view)
		truth.restart()
		while not truth.finished:
			await RenderingServer.frame_post_draw
		if truth.problem != "":
			quit(1)
			return
		truth.save(OUT % view)
		root.get_texture().get_image().save_png(OUT % view + ".png")
	truth.detach()
	await RenderingServer.frame_post_draw
	for quality in 3:
		_scene.hang(quality, 0, true)
		for view in views:
			_scene.look(view, given)
			for i in 24:
				await RenderingServer.frame_post_draw
			var path := OUT % view + "_q%d" % quality
			FileAccess.open(path + "_aria.bin", FileAccess.WRITE).store_buffer(
				_scene.air.read_air()
			)
			DirAccess.copy_absolute(OUT % view + ".json", path + ".json")
			print(path)
	_kit.release()
	await _scene.close()
	quit()


## The settings that both ways can draw.
func _given(truth: Reference) -> Dictionary:
	var one := Vector3.ONE
	return {
		"low_extinction": one,
		"high_extinction": one,
		"low_albedo": one,
		"high_albedo": one,
		"noise_strength": 0.0,
		"sky_distance": REACH,
		"fog_reach": REACH,
		"lobes": LOBES,
		"fog_lobes": LOBES,
		"sun_gain": 1.0,
		"fog_sun_gain": 1.0,
		"lit_ambient": truth.sky_light,
		"shade_ambient": truth.sky_light,
		"fog_sky": truth.sky_light,
		"clouds_on": false,
		"cloud_on_ground": 0.0,
		"base_y": -4.0,
		"wind": Scena.WIND,
		"time": Scena.FOG_SECONDS,
	}


func _text(s: Scena.Settings) -> String:
	var windows := _scene.heavy.windows()
	var text := AIR
	var named := {
		"NEAR_W": windows["near"],
		"FAR_W": windows["far"],
		"WAKE_W": windows["wake"],
		"WIND_W": s.wind,
		"TIME_W": s.time,
		"LOW_W": Vector4(s.low_sigma, s.low_height, s.low_ramp.x, s.low_ramp.y),
		"HIGH_W": Vector4(s.high_sigma, s.high_height, s.high_ramp.x, s.high_ramp.y),
		"BASE_Y": s.base_y,
		"FOG_GAIN": s.fog_gain,
		"SUN_FADE": s.sun_fade,
		"DEEP_SHARE": s.fog_deep_share,
		"DEEP_REACH": s.fog_deep_reach,
		"SKY_FLOOR": s.fog_sky_floor,
		"SKY_DIMS": s.fog_sky_dims,
	}
	for name: String in named:
		text = text.replace("@%s@" % name, _glsl(named[name]))
	return text.replace("//PASTE", _kit.text("../flusso/aria_pesante.glslinc"))


func _glsl(value: Variant) -> String:
	if value is Vector4:
		return "vec4(%.8f, %.8f, %.8f, %.8f)" % [value.x, value.y, value.z, value.w]
	if value is Vector2:
		return "vec2(%.8f, %.8f)" % [value.x, value.y]
	return "(%.8f)" % value


func _uniforms(smooth: RID) -> Array[RDUniform]:
	var heavy := _scene.heavy
	var out: Array[RDUniform] = []
	for map: RID in [
		heavy.near_map,
		heavy.far_map,
		heavy.near_ground,
		heavy.far_ground,
		heavy.wake_map(),
		heavy.noise_map
	]:
		out.append(Kit.sampled(out.size(), smooth, map))
	return out
