// Small glowing mote for GPUParticles3D: fire embers and fireflies.
// Camera-facing billboard with a hard painted core and a soft halo, additive and unshaded.
// Optional blinking (fireflies) and fade over the particle life (embers).
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 glow_color : source_color = vec3(0.85, 1.0, 0.45);
uniform vec3 core_color : source_color = vec3(1.0, 1.0, 0.85);
uniform float energy : hint_range(0.0, 8.0) = 2.0;
// Radius of the solid core relative to the card (0..0.5).
uniform float core_radius : hint_range(0.0, 0.5) = 0.08;
uniform float halo_power : hint_range(0.5, 8.0) = 2.5;
// 0 = steady; 1 = fully off at the bottom of each blink.
uniform float blink_amount : hint_range(0.0, 1.0) = 0.0;
uniform float blink_speed = 1.2;
// When on, the mote fades out over its life (embers cooling).
uniform bool fade_over_life = false;

varying float v_life;
varying float v_phase;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_phase = fract(sin(float(INSTANCE_ID) * 91.7) * 43758.5453) * 6.283;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(INV_VIEW_MATRIX[0].xyz * length(MODEL_MATRIX[0].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[1].xyz * length(MODEL_MATRIX[1].xyz), 0.0),
		vec4(INV_VIEW_MATRIX[2].xyz * length(MODEL_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]
	);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float halo = pow(clamp(1.0 - d, 0.0, 1.0), halo_power);
	float core = 1.0 - smoothstep(core_radius * 2.0, core_radius * 2.0 + 0.06, d);
	vec3 col = glow_color * halo + core_color * core;
	float blink = 1.0 - blink_amount * smoothstep(0.2, 1.0, sin(TIME * blink_speed + v_phase) * 0.5 + 0.5);
	float life = fade_over_life ? (1.0 - smoothstep(0.4, 1.0, v_life)) : 1.0;
	ALBEDO = col * energy * blink * life;
	ALPHA = 1.0;
}
