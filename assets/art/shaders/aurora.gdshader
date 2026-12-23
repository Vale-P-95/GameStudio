// Curtains of the aurora (src/levels/dressing/aurora.gd): light only, no shape of its own.
// UV.x runs along the curtain in metres / 1000, UV.y from the hem (0) to the top (1).
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 hem_color : source_color = vec3(0.26, 0.86, 0.55);
uniform vec3 top_color : source_color = vec3(0.30, 0.36, 0.78);
uniform float strength = 0.0;
uniform float speed = 0.010;

void fragment() {
	float drift = TIME * speed;
	// Folds that wander, and fine rays that stand on the hem.
	float fold = texture(flow_noise, vec2(UV.x * 0.42 + drift, 0.23)).r;
	float broad = texture(flow_noise, vec2(UV.x * 0.31 - drift * 0.6, 0.71)).r;
	float ray = texture(flow_noise, vec2(UV.x * 7.0 + drift * 2.0, 0.47 + UV.y * 0.015)).r;
	float hem = 0.10 + 0.22 * fold;
	float reach = mix(0.30, 0.90, ray) * mix(0.55, 1.15, broad);
	float up = (UV.y - hem) / max(reach, 0.05);
	float body = smoothstep(-0.10, 0.06, up) * exp(-max(up, 0.0) * 3.2);
	body *= smoothstep(1.0, 0.75, UV.y);
	float shown = smoothstep(0.34, 0.62, broad) * mix(0.55, 1.25, ray);
	vec3 light = mix(hem_color, top_color, smoothstep(0.15, 0.95, up));
	ALBEDO = light * body * shown * strength * COLOR.a;
}
