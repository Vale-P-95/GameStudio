// Soft ground-fog card for GPUParticles3D (src/vfx/drifting_fog.tscn).
// Camera-facing (Y-locked) billboard with a procedural cloudy shape that scrolls slowly,
// fades in and out over the particle life and where it touches geometry, like
// storybook_mist.gdshader but with no texture so the effect is self-contained.
// Works in Forward+ and Compatibility (FogVolume would be invisible in Compatibility).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 fog_color : source_color = vec3(0.74, 0.76, 0.82);
uniform float opacity : hint_range(0.0, 1.0) = 0.35;
// Scroll speed of the inner noise (UV/s).
uniform float drift_speed = 0.02;
uniform float noise_scale = 3.0;
// Metres over which the card fades where it meets the ground.
uniform float soft_distance = 0.8;
// Distance from the camera where cards start to show (m), to limit overdraw close up.
uniform float near_fade = 1.5;
// Fraction of the particle life used to fade in and out.
uniform float life_fade : hint_range(0.0, 0.5) = 0.25;
uniform sampler2D depth_texture : hint_depth_texture, filter_linear;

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
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 3; i++) {
		v += noise2(p) * a;
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return v / 0.875;
}

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = float(INSTANCE_ID) * 3.17;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[2].xyz));
	vec3 fwd = normalize(cross(right, vec3(0.0, 1.0, 0.0)));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(right * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(vec3(0.0, 1.0, 0.0) * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(fwd * length(MODEL_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]
	);
}

void fragment() {
	vec2 c = UV - 0.5;
	// Soft flattened blob, heavier toward the bottom of the card.
	float shape = 1.0 - smoothstep(0.15, 0.5, length(c * vec2(1.0, 1.25) + vec2(0.0, -0.05)));
	float n = fbm(UV * noise_scale + vec2(v_seed + TIME * drift_speed, v_seed * 0.5));
	float a = shape * smoothstep(0.25, 0.75, n);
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

	ALBEDO = fog_color;
	ALPHA = a * opacity;
}
