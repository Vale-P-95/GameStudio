// Glacier ice of the Floe (concept 172): the shared glacier ice from three sides over the gradient
// painted in the vertex colours, a pale rim where the eye grazes it and snow on the flat tops.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/far_fade.gdshaderinc"
#include "res://assets/art/shaders/ground_foot.gdshaderinc"
#include "res://assets/art/shaders/floe_triplanar.gdshaderinc"

uniform sampler2D ice_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ice_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.0;
// Linear mean of the albedo texture: the vertex colour keeps its value.
uniform vec3 mean = vec3(0.042, 0.22, 0.50);
uniform vec3 rim_colour : source_color = vec3(0.72, 0.90, 1.0);
uniform vec3 snow_colour : source_color = vec3(0.82, 0.89, 0.98);
uniform float inner_light = 0.16;
// The painted ground of the land (the array of the terrain, no memory of its own): with `painted`
// at 1 the flat tops are ice broken by pressure, swept clean in places and drifted over in others.
uniform sampler2DArray ground_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float painted = 0.0;
uniform float snow_layer = 0.0;
uniform float black_ice_layer = 4.0;
uniform vec3 snow_tint = vec3(1.0);
// Side of the pieces the pressure breaks a sheet into, and how far the cracks are drawn (m).
uniform float shard_metres = 1.9;
uniform vec2 cracks_fade = vec2(35.0, 80.0);
// 1 on the drifts: snow on every side, no ice to see.
uniform float drifted = 0.0;
// How much less snow lies on the tops: near a warm crack the ice stays bare.
uniform float swept = 0.0;

varying vec3 at;
varying vec3 facing;
varying float over_ground;

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	over_ground = foot_over(at, -1000.0);
}

vec2 hash2(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.xx + q.yz) * q.zy);
}

float soft_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float low = mix(hash2(i).x, hash2(i + vec2(1.0, 0.0)).x, f.x);
	float high = mix(hash2(i + vec2(0.0, 1.0)).x, hash2(i + vec2(1.0, 1.0)).x, f.x);
	return mix(low, high, f.y);
}

// Distance from the nearest side of the broken piece `p` lies in, and a number for the piece.
vec2 shard(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 home = vec2(0.0);
	vec2 to_home = vec2(0.0);
	float best = 8.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 g = vec2(float(x), float(y));
			vec2 r = g + hash2(i + g) - f;
			float d = dot(r, r);
			if (d < best) {
				best = d;
				home = g;
				to_home = r;
			}
		}
	}
	float side = 8.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 g = home + vec2(float(x), float(y));
			vec2 r = g + hash2(i + g) - f;
			vec2 across = r - to_home;
			if (dot(across, across) > 0.0001) {
				side = min(side, dot(0.5 * (r + to_home), normalize(across)));
			}
		}
	}
	return vec2(side, hash2(i + home + 7.0).x);
}

// The top of a plate: colour, and in alpha how much snow lies there.
vec4 plate_top(vec2 p, vec2 dx, vec2 dy, float reach, vec3 pale) {
	vec3 drifts = textureGrad(ground_albedo, vec3(p / 5.0, snow_layer), dx / 5.0, dy / 5.0).rgb;
	vec3 clear = textureGrad(ground_albedo, vec3(p / 2.6, black_ice_layer), dx / 2.6, dy / 2.6).rgb;
	float wander = soft_noise(p * 2.3) - 0.5;
	vec2 bent = p + vec2(wander, soft_noise(p.yx * 2.3 + 9.0) - 0.5) * 0.10;
	// The wind heaps the snow in long tongues that end on the raised side of a crack.
	float heap = soft_noise(vec2(p.x * 0.55 + p.y * 0.35, p.y * 1.25 - p.x * 0.5)) + wander * 0.35;
	float line = 0.0;
	float glow = 0.0;
	float hair = 0.0;
	if (reach > 0.01) {
		vec2 piece = shard(bent / shard_metres);
		float away = piece.x * shard_metres;
		// A crack opens and closes along its way, and here and there it is healed.
		float open = smoothstep(0.38, 0.78, soft_noise(p * 0.9 + 3.0));
		float width = open * 0.05 - 0.004;
		float blur = max(length(dx), length(dy));
		line = (1.0 - smoothstep(width, width + 0.010 + blur, away)) * reach;
		line *= smoothstep(0.0, 0.12, open);
		glow = (1.0 - smoothstep(width, width + 0.20, away)) * reach * open;
		// Hairlines between the big cracks, white with crushed ice.
		vec2 split = shard(bent.yx * 1.9 + 5.0);
		hair = (1.0 - smoothstep(0.0, 0.012 + blur * 2.0, split.x)) * reach * step(0.45, split.y);
		heap += (piece.y - 0.5) * 0.42 * reach;
	}
	float snow = max(smoothstep(0.40, 0.56, heap - swept), drifted);
	// Clear ice over deep water: blue where light gets in, with the bubbles and veils of the ground.
	float veil = dot(clear, vec3(0.30, 0.45, 0.25));
	vec3 ice = mix(vec3(0.035, 0.17, 0.36), pale, 0.25) + clear * 1.6 + vec3(0.55, 0.65, 0.72) * smoothstep(0.05, 0.35, veil);
	ice = mix(ice, vec3(0.62, 0.80, 0.92), hair * 0.6);
	ice = mix(ice, vec3(0.10, 0.42, 0.80), glow * 0.55);
	vec3 white = drifts * snow_tint;
	white = mix(white, vec3(0.42, 0.68, 0.98), glow * 0.45);
	vec3 colour = mix(ice, white, snow);
	colour = mix(colour, vec3(0.012, 0.13, 0.38), line * mix(0.95, 0.75, snow));
	return vec4(colour, snow * (1.0 - line));
}

void fragment() {
	vec3 normal = normalize(facing);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	vec3 p = -at / metres;
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	// The veins seen a little under the surface slide as the eye moves: depth inside the ice.
	vec3 eye = normalize(at - CAMERA_POSITION_WORLD);
	vec4 top = three_ways(ice_albedo, p, dx, dy, share);
	vec3 q = (-at - eye * 0.35) / (metres * 1.9) + 0.43;
	vec4 deep = three_ways(ice_albedo, q, dFdx(q), dFdy(q), share);
	vec3 bump = three_bumps(ice_normal, p, dx, dy, share);
	vec3 tex = mix(top.rgb, deep.rgb, 0.4);
	vec3 detail = clamp(tex / mean, vec3(0.3), vec3(2.6));
	vec3 base = COLOR.rgb * mix(vec3(1.0), detail, 0.55);
	base = mix(base, tex * 1.5, 0.3);
	vec3 bent = normalize(normal + bump * 1.4);
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	float grazing = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float snow = smoothstep(0.86, 0.97, normal.y + (dot(top.rgb, vec3(0.33)) - 0.35) * 0.3);
	// Wind-packed snow is never one flat white: the veins below show through where it is thin.
	float thin = dot(deep.rgb, vec3(0.33)) / dot(mean, vec3(0.33));
	vec3 cover = mix(snow_colour * vec3(0.84, 0.96, 1.16), snow_colour * vec3(1.06, 1.08, 1.18), smoothstep(0.55, 1.25, thin));
	float dry = snow;
	float flat_top = max(smoothstep(0.72, 0.86, normal.y), drifted) * painted;
	if (flat_top > 0.0) {
		float away = distance(at, CAMERA_POSITION_WORLD);
		float reach = 1.0 - smoothstep(cracks_fade.x, cracks_fade.y, away);
		if (drifted > 0.5) {
			reach = 0.0;
		}
		vec4 plate = plate_top(at.xz, dFdx(at.xz), dFdy(at.xz), reach, base);
		cover = plate.rgb * mix(vec3(1.0), COLOR.rgb * 1.15, drifted);
		plate.a = max(plate.a, drifted);
		snow = flat_top;
		dry = flat_top * plate.a;
	}
	ALBEDO = mix(mix(base, rim_colour, grazing * 0.55), cover, snow * mix(0.88, 1.0, painted));
	ROUGHNESS = mix(0.24, 0.9, dry);
	// Frost dulls the flat tops: polished, a whole plate would flash like a mirror in the low sun.
	ROUGHNESS = max(ROUGHNESS, flat_top * 0.62);
	SPECULAR = mix(0.6, 0.25, flat_top);
	EMISSION = base * inner_light * (1.0 - snow) + rim_colour * grazing * 0.06 * (1.0 - drifted);
	vec2 foot = foot_touch(at, -1000.0, over_ground, facing, 1.0, length(VERTEX));
	if (foot.x + foot.y > 0.0) {
		ALBEDO = mix(ALBEDO, foot_heaped, foot.x) * mix(vec3(1.0), foot_line, foot.y);
		ROUGHNESS = mix(ROUGHNESS, 0.9, foot.x);
		EMISSION *= 1.0 - foot.x;
		NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, foot.x * foot_land.w));
	}
}
