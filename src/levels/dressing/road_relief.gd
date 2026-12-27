## Roads with a thickness, drawn by the ground shader where RoadMap says a road runs: the turf ends
## in a cut edge, water has dug a gutter under it, cart wheels have pressed their ruts, and the sun
## throws the shadow of the edge on the earth. The look goes down into the ground along the eye
## (parallax), so no triangle is added and nothing pops in; the crown of the road stays at the
## height where the feet are. Read "Strade con spessore" in docs/TECNICHE.md.
class_name RoadRelief
extends RefCounted

## Look of a road: every value may be changed by the `roads` block of a dressing file.
const DEFAULTS := {
	"depth": 0.13,  # the gutter under the turf (m)
	"rut": 0.05,  # the cart ruts (m)
	"metres": 3.0,  # one repeat of the earth
	"tint": Vector3.ONE,  # of the earth
	"wall": Vector3(0.42, 0.36, 0.34),  # the cut soil under the turf, over the earth
	"turf": Vector3(1.0, 1.0, 1.0),  # the bare turf at the edge, over layer 0
	"pools": 0.0,  # rain left in the low places (0-1)
	"sky": Vector3(0.42, 0.52, 0.60),  # what the pools mirror
	"shade": Vector3(0.58, 0.53, 0.72),  # sunlight left in the shadow of the edge
}

const HEAD := """
uniform float road_depth = 0.13;
uniform float road_rut = 0.05;
uniform float road_metres = 3.0;
uniform vec3 road_tint = vec3(1.0);
uniform vec3 road_wall = vec3(0.4);
uniform vec3 road_turf = vec3(1.0);
uniform float road_pools = 0.0;
uniform vec3 road_sky = vec3(0.5);
uniform vec3 road_shade = vec3(0.6);
uniform int road_layer = 1;
uniform int road_crust = 1;
uniform uint road_over = 3u;          // the layers a road may cover, one bit each

uniform sampler2D road_noise : filter_linear, repeat_enable;

// Four random washes for one read.
vec4 road_wash(vec2 p) {
	vec2 f = fract(p);
	return textureLod(road_noise, (floor(p) + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0.0);
}

// What changes slowly along a road, the same for every point the eye passes over in a pixel.
struct RoadWay {
	float dug;      // depth of the gutter (m)
	float wheel;    // where the wheels passed, metres from the middle
	float worn;     // how deep they pressed there, 0..1
	float side;     // and where those that kept aside did
	float side_worn;
};

RoadWay road_way(vec2 at) {
	vec4 slow = road_wash(at * 0.11 + 5.0);
	vec4 quick = road_wash(at * 0.6 + 40.0);
	RoadWay way;
	way.dug = road_depth * (0.45 + 0.75 * quick.x);
	// The wheels never follow quite the same line.
	way.wheel = 0.82 - (slow.x - 0.5) * 0.7 - (quick.y - 0.5) * 0.22;
	way.worn = (0.25 + 0.9 * quick.z) * (0.3 + 0.7 * smoothstep(0.22, 0.55, slow.y));
	// On a wide road some carts have kept to the side, to pass another one.
	way.side = 1.62 - (slow.z - 0.5) * 0.9;
	way.side_worn = 0.8 * smoothstep(0.35, 0.75, slow.w);
	return way;
}

// How deep the road lies under the turf at a point (m, 0 on the turf and about 0 on the crown).
// `edge`: metres from its edge, negative on the road.
float road_low(vec2 at, RoadWay way, out float edge) {
	vec2 road = textureLod(road_map, at / land_size + 0.5, 0.0).rg * 8.0;
	edge = road.x - road.y + (road_wash(at * 0.9 + 3.0).x - 0.5) * 0.75;
	edge += (road_wash(at * 3.1).y - 0.5) * 0.34;
	edge += (road_wash(at * 9.0).z - 0.5) * 0.11;
	if (edge > 0.02) {
		return 0.0;
	}
	float low = way.dug * exp(min(edge, 0.0) / 0.42) * smoothstep(0.02, -0.035, edge);
	float trodden = smoothstep(-0.45, -0.95, edge);
	if (trodden > 0.0) {
		float aside = road.x - way.wheel;
		float beside = road.x - way.side;
		float rut = exp(-aside * aside / 0.024) * way.worn;
		rut += exp(-beside * beside / 0.016) * way.side_worn;
		// The rims scrape the crust along the way.
		vec2 along = vec2((road.x + aside) * 4.5, dot(at, vec2(0.26, 0.47)));
		low += road_rut * (rut + 0.38 * road_wash(along).w) * trodden;
	}
	return low;
}
"""
const PAINT_AT := "	float eye = length(VERTEX);\n"
const PAINT := """
	vec2 ground_at = v_vertex.xz;
	float road_on = 0.0;
	float road_rough = -1.0;
	vec3 road_slope = vec3(0.0);
	float road_away = length(VERTEX);
	vec2 road_seen = texture(road_map, ground_at / land_size + 0.5).rg * 8.0;
	if (road_seen.x < road_seen.y + 1.6 && road_away < 80.0) {
		uvec4 free_0 = (uvec4(road_over) >> uvec4(t_id[0])) & uvec4(1u);
		uvec4 free_1 = (uvec4(road_over) >> uvec4(t_id[1])) & uvec4(1u);
		float open = bilerp ? dot(vec4(free_0) * weights_id_0 + vec4(free_1) * weights_id_1, vec4(1.0))
				: float(free_0[3]) * weights_id_0[3] + float(free_1[3]) * weights_id_1[3];
		road_on = smoothstep(0.6, 0.9, open) * smoothstep(side_view - 0.05, side_view + 0.05, w_normal.y)
				* (1.0 - smoothstep(45.0, 80.0, road_away)) * smoothstep(1.6, 1.0, road_seen.x - road_seen.y);
	}
	if (road_on > 0.0) {
		float edge;
		RoadWay way = road_way(ground_at);
		float low = road_low(ground_at, way, edge);
		// The thickness goes away before its steps would show.
		float deep = road_on * (1.0 - smoothstep(13.0, 24.0, road_away));
		float over_wall = 0.0;
		float under_turf = 0.0;
		vec3 ray = v_vertex - v_camera_pos;
		vec2 along = ray.xz / max(-ray.y, 0.12 * length(ray)) * deep;
		if (deep > 0.0 && low > 0.0) {
			// Down along the eye until the ground is met: the far edge shows its cut soil.
			// The crown is almost flat: fewer steps find it.
			int steps = edge < -0.9 ? 3 : 6;
			float most = road_depth * 1.2 + road_rut;
			float above = 0.0;
			float t = most;
			for (int i = 1; i <= steps; i++) {
				t = most * float(i) / float(steps);
				if (road_low(ground_at + along * t, way, edge) <= t) {
					break;
				}
				above = t;
			}
			// Halved until no step of the search shows on the cut.
			for (int i = 0; i < 4; i++) {
				float half_way = (above + t) * 0.5;
				bool open_there = road_low(ground_at + along * half_way, way, edge) > half_way;
				above = open_there ? half_way : above;
				t = open_there ? t : half_way;
			}
			ground_at += along * t;
			low = road_low(ground_at, way, edge);
			over_wall = smoothstep(-0.10, -0.015, edge) * smoothstep(0.0, 0.03, t);
			under_turf = smoothstep(0.006, 0.022, t);
		}
		float ruled = clamp(fwidth(v_vertex.x) + fwidth(v_vertex.z), 0.02, 0.6);
		float lane = max(smoothstep(ruled, -ruled, edge), under_turf);
		vec2 dx = dFdxCoarse(v_vertex.xz) / road_metres;
		vec2 dy = dFdyCoarse(v_vertex.xz) / road_metres;
		vec2 earth_at = ground_at / road_metres;
		vec4 near_earth = textureGrad(_texture_array_albedo, vec3(earth_at, float(road_layer)), dx, dy);
		// The same earth turned and wider, or the crust that dries on it in patches: the two never
		// repeat together.
		vec2 wide_at = vec2(earth_at.x * 0.31 - earth_at.y * 0.42, earth_at.x * 0.42 + earth_at.y * 0.31);
		wide_at *= road_crust == road_layer ? 1.0 : 2.1;
		float wider = road_crust == road_layer ? 0.52 : 1.09;
		vec4 wide_earth = textureGrad(_texture_array_albedo, vec3(wide_at, float(road_crust)),
				dx * wider, dy * wider);
		float crusted = 0.35;
		if (road_crust != road_layer) {
			crusted = patch_wash(ground_at * 0.37 + 51.0) * 0.7 + patch_wash(ground_at * 1.7) * 0.3;
			crusted = smoothstep(0.42, 0.62, crusted) * 0.8;
		}
		vec4 earth = mix(near_earth, wide_earth, crusted);
		vec3 soil = earth.rgb * _texture_color_array[road_layer].rgb * road_tint;
		// Trodden pale in the middle, damp under the edge, and drawn along by feet and wheels.
		float stroke = patch_wash(vec2(road_seen.x * 9.0, dot(ground_at, vec2(0.42, 0.75))));
		stroke = mix(stroke, patch_wash(vec2(road_seen.x * 23.0, dot(ground_at, vec2(0.9, 0.5)))), 0.4);
		soil *= 0.76 + 0.48 * mix(0.5, stroke, 1.0 - smoothstep(18.0, 45.0, road_away));
		soil *= mix(vec3(1.12), road_shade * 1.05, 0.85 * smoothstep(0.0, 0.13, low));
		// Its own stones and clods, in the light as well.
		vec4 bumps = textureGrad(_texture_array_normal, vec3(earth_at, float(road_layer)), dx, dy);
		vec3 lumps = normalize(bumps.xzy * 2.0 - 1.0);
		float turf_here = smoothstep(1.0, 0.6, edge);
		vec3 turf = ALBEDO;
		if (edge > -ruled && turf_here > 0.0) {
			float turf_scale = _texture_uv_scale_array[0];
			vec4 blades = textureGrad(_texture_array_albedo, vec3(ground_at * turf_scale, 0.0),
					dx * road_metres * turf_scale, dy * road_metres * turf_scale);
			turf = blades.rgb * _texture_color_array[0].rgb * road_turf;
			// The trodden rim of the turf, and the dark line where it breaks off.
			turf = mix(turf, soil * 0.9, 0.55 * smoothstep(0.30, 0.0, edge));
			turf *= 1.0 - 0.45 * smoothstep(0.05, 0.0, edge) * deep;
			turf = mix(ALBEDO, turf, turf_here);
		}
		vec3 cut = earth.rgb * _texture_color_array[road_layer].rgb * road_wall;
		cut *= 0.7 + 0.8 * patch_wash(vec2(dot(ground_at, vec2(5.0, 5.0)), low * 22.0));
		soil = mix(soil, cut, over_wall);
		float pool = 0.0;
		if (road_pools > 0.0) {
			float wet = low / (road_depth * 0.9) + (patch_wash(ground_at * 0.31 + 71.0) - 0.5) * 1.5;
			wet += (patch_wash(ground_at * 2.3) - 0.5) * 0.25;
			soil *= 1.0 - 0.35 * road_pools * smoothstep(0.55, 0.95, wet);
			pool = smoothstep(0.98, 1.01, wet) * lane * (1.0 - over_wall) * road_pools;
			float gleam = smoothstep(0.3, 0.75, patch_wash(ground_at * vec2(1.1, 2.7)));
			// Clear at the rim, where the bottom shows; the sky lies on the deep middle.
			float sheet = smoothstep(1.02, 1.30, wet) * (0.35 + 0.65 * gleam);
			soil = mix(soil, mix(soil * 0.55, road_sky, 0.25 + 0.75 * sheet), pool);
		}
		// The sun behind the edge: from the bottom of the road back towards it.
		if (deep > 0.0 && low > 0.012 && sun_glint.y > 0.0) {
			vec2 toward = sun_glint.xz / max(sun_glint.y, 0.18);
			float shut = 0.0;
			float edge_there;
			for (int i = 1; i <= 2; i++) {
				float rise = low * (float(i) - 0.4) / 2.0;
				float stands = low - rise - road_low(ground_at + toward * rise, way, edge_there);
				shut = max(shut, smoothstep(0.0, 0.02, stands));
			}
			soil *= mix(vec3(1.0), road_shade, shut * deep * lane);
		}
		ALBEDO = mix(ALBEDO, mix(turf, soil, lane), road_on);
		mat.normal_rough.xyz = mix(mat.normal_rough.xyz, lumps * (1.0 - pool * 0.9), lane * road_on);
		mat.albedo_height.rgb = mix(mat.albedo_height.rgb, earth.rgb, lane * road_on);
		straw = mix(straw, 1.0 - lane, road_on * turf_here);
		road_rough = mix(roughness, 0.30, pool * road_on);
		if (deep > 0.0) {
			// The slopes of the ground that was met, a hand apart, and the grain of the earth.
			float e_x;
			float low_x = road_low(ground_at + vec2(0.05, 0.0), way, e_x);
			float low_z = road_low(ground_at + vec2(0.0, 0.05), way, e_x);
			vec2 lean = clamp((vec2(low_x, low_z) - low) / 0.05, vec2(-1.2), vec2(1.2));
			road_slope = vec3(lean.x, 0.0, lean.y) * deep * (1.0 - pool);
			// The three tones of the light are wide: a side that faces the sun must also be told.
			float faces = dot(lean, sun_glint.xz) / max(sun_glint.y + 0.35, 0.35);
			ALBEDO *= 1.0 + clamp(faces * 0.9, -0.45, 0.40) * deep * lane;
		}
	}
"""
const NOISE_SIDE := 256
const CART_AT := "float cart = smoothstep(1.5, 2.0, road.y) * near;"
const SLOPE_AT := "	ALBEDO = ground_pigment(ALBEDO);\n"
## `lean` is how fast the ground falls: its normal leans the way it falls.
const SLOPE := """	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * road_slope);
	roughness = road_rough < 0.0 ? roughness : min(roughness, road_rough);
"""
const SUN := "global uniform vec4 sun_glint;\n"
const SUN_FILE := "meadow_light.gdshaderinc"

static var _noise: ImageTexture


## Gives the roads of a painted land their relief. `spec` is the `roads` block of its dressing file:
## any of DEFAULTS (colours and tints as [r, g, b]), `over`, the layers a road may cover besides
## its own, `earth`, the layer it is made of when it is not the painted one (`layer`), and `crust`,
## the layer that dries on it in patches. Call once, after the other changes to the shader.
static func apply(terrain: Terrain3D, spec: Dictionary, layer: int) -> void:
	var mat := terrain.material
	if spec.is_empty() or mat.shader_override == null:
		return
	var code := patched(mat.shader_override.code)
	if code == mat.shader_override.code:
		return
	mat.shader_override.code = code
	for key: String in DEFAULTS:
		var value: Variant = spec.get(key, DEFAULTS[key])
		if value is Array:
			value = Vector3(float(value[0]), float(value[1]), float(value[2]))
		mat.set_shader_param("road_" + key, value)
	mat.set_shader_param("road_noise", noise_texture())
	mat.set_shader_param("road_layer", int(spec.get("earth", layer)))
	mat.set_shader_param("road_crust", int(spec.get("crust", spec.get("earth", layer))))
	mat.set_shader_param("road_over", cover_bits(spec.get("over", []), layer))


## Random values, four to a texel and one texel to a step of the noise.
static func noise_texture() -> ImageTexture:
	if _noise == null:
		var rng := RandomNumberGenerator.new()
		rng.seed = 77
		var bytes := PackedByteArray()
		bytes.resize(NOISE_SIDE * NOISE_SIDE * 4)
		for i in bytes.size():
			bytes[i] = rng.randi_range(0, 255)
		_noise = ImageTexture.create_from_image(
			Image.create_from_data(NOISE_SIDE, NOISE_SIDE, false, Image.FORMAT_RGBA8, bytes)
		)
	return _noise


## The layers a road may cover, one bit each: the turf (0), its own earth and those of `over`.
static func cover_bits(over: Array, layer: int) -> int:
	var bits := 1 | (1 << layer)
	for id: Variant in over:
		bits |= 1 << int(id)
	return bits


## The storybook ground shader with the roads, or the same code if it has changed.
static func patched(code: String) -> String:
	for needed: String in [PAINT_AT, CART_AT, SLOPE_AT, TerrainQuality.STORYBOOK_HEAD]:
		if code.count(needed) != 1:
			push_warning("RoadRelief: the ground shader changed, the roads stay flat")
			return code
	var head := HEAD if code.contains(SUN_FILE) else SUN + HEAD
	code = code.replace(
		TerrainQuality.YARD_PAINT, TerrainQuality.YARD_PAINT.replace("v_vertex.xz", "ground_at")
	)
	code = code.replace(TerrainQuality.STORYBOOK_HEAD, TerrainQuality.STORYBOOK_HEAD + head)
	code = code.replace(PAINT_AT, PAINT + PAINT_AT)
	code = code.replace(CART_AT, CART_AT.replace("near;", "near * (1.0 - road_on);"))
	return code.replace(SLOPE_AT, SLOPE + SLOPE_AT)
