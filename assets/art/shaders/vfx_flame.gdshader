// Stylized painted flame card for GPUParticles3D (src/vfx/fire.tscn).
// Camera-facing billboard; a teardrop silhouette is eroded by scrolling noise and coloured
// in two painted bands (hot core, warm rim). Additive and unshaded: no lighting cost.
// Over the particle life the flame shrinks toward its tip and cools to the rim colour.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 core_color : source_color = vec3(1.0, 0.78, 0.36);
uniform vec3 rim_color : source_color = vec3(0.92, 0.34, 0.08);
uniform vec3 tip_color : source_color = vec3(0.6, 0.14, 0.06);
// Multiplier on the output, raise it to feed glow.
uniform float energy : hint_range(0.0, 8.0) = 0.8;
uniform float noise_scale = 4.0;
// Upward scroll of the erosion noise (UV/s).
uniform float scroll_speed = 1.8;
// Width of the soft painted edge between bands.
uniform float band_softness : hint_range(0.001, 0.3) = 0.06;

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

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = float(INSTANCE_ID) * 7.31;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(INV_VIEW_MATRIX[0].xyz * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[1].xyz * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[2].xyz * length(MODEL_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]
	);
}

void fragment() {
	// h: 0 at the base, 1 at the tip.
	float h = 1.0 - UV.y;
	float x = UV.x - 0.5;
	float n = noise2(vec2(UV.x * noise_scale + v_seed, h * noise_scale - TIME * scroll_speed));
	float n2 = noise2(vec2(UV.x * noise_scale * 2.1 - v_seed, h * noise_scale * 2.0 - TIME * scroll_speed * 1.6));
	float wobble = (n - 0.5) * 0.18 * h;
	// Teardrop: round belly near the base, narrowing to a point.
	float width = 0.42 * pow(clamp(1.0 - h, 0.0, 1.0), 0.8) * smoothstep(0.0, 0.25, h + 0.1);
	float d = abs(x + wobble) / max(width, 0.001);
	float heat = (1.0 - d) - h * 0.35 + (n2 - 0.5) * 0.35;
	heat *= 1.0 - v_life * 0.6;
	float outer = smoothstep(0.0, band_softness, heat);
	float inner = smoothstep(0.42, 0.42 + band_softness, heat);
	vec3 col = mix(tip_color, rim_color, smoothstep(0.0, 0.25, heat));
	col = mix(col, core_color, inner);
	float fade = smoothstep(0.0, 0.1, v_life) * (1.0 - smoothstep(0.6, 1.0, v_life));
	ALBEDO = col * energy * outer * fade;
	ALPHA = 1.0;
}
