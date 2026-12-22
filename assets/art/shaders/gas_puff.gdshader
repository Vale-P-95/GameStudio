// One puff of a thick, hand-painted gas cloud (src/vfx/gas_cloud.gd).
// Camera-facing card with an eroded billow lit from above in two tones, a slow roll of its
// own, soft contact with the ground and a fade near the camera. No texture, so it works in
// Forward+ and Compatibility alike.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

uniform vec3 light_color : source_color = vec3(0.86, 0.80, 0.42);
uniform vec3 shade_color : source_color = vec3(0.42, 0.38, 0.16);
uniform float opacity : hint_range(0.0, 1.0) = 0.5;
// 0 = no cloud, 1 = whole cloud: driven by GasCloud when the cloud comes and goes.
uniform float presence : hint_range(0.0, 1.0) = 1.0;
// Metres over which a puff fades where it meets something solid.
uniform float soft_distance = 0.9;
// Metres from the camera under which a puff fades out, so the view stays readable inside.
uniform float near_fade = 1.2;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

varying float v_life;
varying float v_seed;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float low = mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x);
	float high = mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x);
	return mix(low, high, f.y);
}

float billow(vec2 p) {
	float sum = 0.0;
	float weight = 0.5;
	for (int i = 0; i < 3; i++) {
		sum += (1.0 - abs(noise2(p) * 2.0 - 1.0)) * weight;
		p = p * 2.07 + vec2(1.7, 9.2);
		weight *= 0.5;
	}
	return sum / 0.875;
}

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = fract(float(INSTANCE_ID) * 0.6180339) * 40.0;
	mat4 facing = mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	float size = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * facing * mat4(size);
	MODELVIEW_MATRIX[3] = VIEW_MATRIX * MODEL_MATRIX[3];
}

void fragment() {
	vec2 at = (UV - 0.5) * 2.0;
	float turn = v_seed + TIME * (0.05 + 0.05 * fract(v_seed)) * (fract(v_seed * 3.0) > 0.5 ? 1.0 : -1.0);
	vec2 rolled = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * at;
	float puffs = billow(rolled * 1.3 + v_seed);
	float body = 1.0 - length(at) + (puffs - 0.55) * 0.75;
	float cover = smoothstep(0.05, 0.55, body);
	cover *= smoothstep(1.0, 0.8, length(at));
	cover *= smoothstep(0.0, 0.25, v_life) * smoothstep(1.0, 0.65, v_life);

	float raw = texture(depth_texture, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 behind = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, raw) * 2.0 - 1.0, 1.0);
#else
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
#endif
	behind.xyz /= behind.w;
	cover *= clamp((VERTEX.z - behind.z) / soft_distance, 0.0, 1.0);
	cover *= smoothstep(near_fade, near_fade * 3.0, -VERTEX.z);

	// Lit from above: the crown of each billow is light, its belly dark.
	float lit = clamp(0.5 - at.y * 0.45 + (puffs - 0.5) * 0.9, 0.0, 1.0);
	ALBEDO = mix(shade_color, light_color, smoothstep(0.28, 0.8, lit));
	ALPHA = cover * opacity * presence;
}
