// Specks of ink that lift off the thread, drift and go out (I-26).
shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec3 glow : source_color = vec3(0.5, 0.66, 1.0);
uniform float rise = 0.7;
uniform float life_seconds = 2.4;

varying float life;

void vertex() {
	float seed = INSTANCE_CUSTOM.r;
	life = fract(TIME / life_seconds + seed);
	float size = (1.0 - life) * (0.5 + 0.5 * seed);
	vec3 drift = vec3(sin(TIME * 1.3 + seed * 30.0) * 0.12, life * rise,
			cos(TIME * 1.1 + seed * 17.0) * 0.12);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1],
			INV_VIEW_MATRIX[2], vec4(MODEL_MATRIX[3].xyz + drift, 1.0));
	VERTEX *= size;
}

void fragment() {
	float d = length(UV - vec2(0.5)) * 2.0;
	ALBEDO = glow;
	ALPHA = (1.0 - smoothstep(0.2, 1.0, d)) * smoothstep(0.0, 0.15, life) * (1.0 - life);
}
