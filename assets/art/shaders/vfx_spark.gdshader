// A spark off a fire (src/vfx/hearth_fire.gd): a short streak of light that follows its flight,
// white-gold at the head when it leaves the wood and cooling to a dull red as it dies.
// The particle node aligns the card to the velocity. Additive, no texture read.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 hot_color : source_color = vec3(1.0, 0.86, 0.50);
uniform vec3 cold_color : source_color = vec3(0.90, 0.22, 0.03);
uniform float energy : hint_range(0.0, 8.0) = 3.2;

varying flat float v_life;
varying flat float v_seed;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = fract(float(INSTANCE_ID) * 0.6180339) * 6.283;
}

void fragment() {
	// x across -1..1, y from the head (0) to the end of the tail (1).
	float x = UV.x * 2.0 - 1.0;
	float y = UV.y;
	float width = mix(0.75, 0.15, y);
	float streak = smoothstep(1.0, 0.2, abs(x) / width) * smoothstep(0.0, 0.14, y) * (1.0 - y * y);
	float head = smoothstep(1.0, 0.0, length(vec2(x, (y - 0.18) * 4.0)));
	float crackle = 0.75 + 0.25 * sin(TIME * 17.0 + v_seed);
	float heat = 1.0 - smoothstep(0.15, 0.9, v_life);
	vec3 col = mix(cold_color, hot_color, heat * (0.35 + 0.65 * head));
	ALBEDO = col * (streak * 0.6 + head) * energy * crackle * (1.0 - smoothstep(0.55, 1.0, v_life));
	ALPHA = 1.0;
}
