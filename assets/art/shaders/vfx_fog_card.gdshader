// Ground-fog card for GPUParticles3D (src/vfx/drifting_fog.tscn).
// Camera-facing (Y-locked) billboard holding a low bank of fog: a ragged, billowing crest over
// a dense foot, wisps that are torn downwind, a lit top and a shaded base. The sun and the
// ambient light it (per vertex, to stay cheap over a wide area), so it dims at night. It drifts
// with the shared wind, fades over the particle life and where it touches geometry. No texture.
// Works in Forward+ and Compatibility (FogVolume would be invisible in Compatibility).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, vertex_lighting, specular_disabled, shadows_disabled, fog_disabled;

uniform vec3 fog_color : source_color = vec3(0.74, 0.76, 0.82);
uniform float opacity : hint_range(0.0, 1.0) = 0.35;
// Scroll speed of the wisps (noise cells/s at wind strength 1).
uniform float drift_speed = 0.16;
uniform float noise_scale = 3.0;
// Share of its colour the fog keeps without any light, so it still reads in the dark.
uniform float self_glow : hint_range(0.0, 1.0) = 0.11;
// Metres a bank slides downwind over its whole life at wind strength 1.
uniform float wind_slide = 2.0;
// Metres over which the card fades where it meets the ground.
uniform float soft_distance = 0.55;
// Distance from the camera where cards start to show (m), to limit overdraw close up.
uniform float near_fade = 1.5;
// Fraction of the particle life used to fade in and out.
uniform float life_fade : hint_range(0.0, 0.5) = 0.25;
uniform sampler2D depth_texture : hint_depth_texture, filter_linear;

varying float v_life;
varying flat float v_seed;
varying flat float v_side;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

#include "res://assets/art/shaders/wind.gdshaderinc"

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = float(INSTANCE_ID) * 3.17;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz));
	vec3 fwd = normalize(cross(right, vec3(0.0, 1.0, 0.0)));
	vec3 downwind = vec3(wind_field.x, 0.0, wind_field.y);
	// Which way the wind crosses the card, so the wisps run along it.
	v_side = dot(downwind, right) < 0.0 ? -1.0 : 1.0;
	vec4 centre = MODEL_MATRIX[3];
	centre.xyz += downwind * wind_field.z * wind_slide * (v_life - 0.5);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(right * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(vec3(0.0, 1.0, 0.0) * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(fwd * length(MODEL_MATRIX[2].xyz), 0.0),
		centre
	);
	// Lit as a flat layer seen from the sky, whichever way the card turns.
	NORMAL = (vec4(0.0, 1.0, 0.0, 0.0) * MODEL_MATRIX).xyz / max(length(MODEL_MATRIX[1].xyz), 0.001);
	NORMAL = normalize(NORMAL);
}

void fragment() {
	vec2 c = UV - 0.5;
	float flow = TIME * drift_speed * v_side;
	vec2 p = UV * vec2(noise_scale * 1.6, noise_scale * 0.8) + vec2(v_seed, v_seed * 0.5);
	// Three noise reads: a slow warp, then two octaves stretched along the wind.
	float warp = noise2(p * 0.55 - vec2(flow * 0.5, 0.0));
	vec2 q = p + vec2(-flow, (warp - 0.5) * 1.8);
	float big = noise2(q);
	float fine = noise2(q * vec2(2.1, 3.0) + vec2(warp * 2.0, 1.7));
	float n = big * 0.68 + fine * 0.32;

	// The crest billows: its height follows the noise; the foot stays full.
	float crest = 0.36 + 0.62 * big + 0.24 * (fine - 0.5);
	float height = (1.0 - UV.y) / crest;
	float ends = 1.0 - smoothstep(0.18, 0.5, abs(c.x));
	float bank = (1.0 - smoothstep(0.45, 1.05, height + (1.0 - ends) * 0.7)) * ends;
	bank *= smoothstep(0.0, 0.16, 1.0 - UV.y);
	float a = bank * mix(smoothstep(0.18, 0.66, n), 1.0, 0.3 * (1.0 - clamp(height, 0.0, 1.0)));
	a *= smoothstep(0.0, life_fade, v_life) * smoothstep(1.0, 1.0 - life_fade, v_life);

	float raw = texture(depth_texture, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 view = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, raw) * 2.0 - 1.0, 1.0);
#else
	vec4 view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
#endif
	view.xyz /= view.w;
	a *= clamp((VERTEX.z - view.z) / soft_distance, 0.0, 1.0);
	a *= smoothstep(near_fade, near_fade * 2.0, -VERTEX.z);

	// Painted form: the curls of the crest catch the light, the foot sits in shade.
	float top = clamp(height * 0.85 + (fine - 0.5) * 0.9, 0.0, 1.0);
	vec3 paint = fog_color * mix(vec3(0.68, 0.7, 0.82), vec3(1.18, 1.12, 1.03), smoothstep(0.15, 0.85, top));
	ALBEDO = paint;
	EMISSION = paint * self_glow;
	ALPHA = a * opacity;
}
