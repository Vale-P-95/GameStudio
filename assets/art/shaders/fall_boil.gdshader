// Foam that boils at the foot of a waterfall and drifts away in broken rings (waterfall.gd).
// UV runs over the disc, its centre is the foot of the fall.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, shadows_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 foam_color : source_color = vec3(0.95, 0.99, 0.99);
uniform float metres = 9.0;

void fragment() {
	vec2 at = (UV - 0.5) * metres;
	float away = length(at) / (metres * 0.5);
	vec2 way = at / max(length(at), 0.01);
	float turn = texture(flow_noise, at * 0.07 + 0.4).r;
	vec2 drift = at - way * TIME * 0.5;
	float cells = texture(flow_noise, drift * 0.16 + turn * 0.2).r;
	float small = texture(flow_noise, drift * 0.47 - turn * 0.3).r;
	float net = 1.0 - smoothstep(0.0, 0.07, abs(cells * 0.6 + small * 0.4 - 0.5));
	float full = smoothstep(0.75, 0.10, away + (cells - 0.5) * 0.7);
	ALBEDO = foam_color;
	ROUGHNESS = 1.0;
	ALPHA = clamp(full * 0.95 + net * 0.75 * smoothstep(1.0, 0.35, away), 0.0, 1.0) * smoothstep(1.0, 0.8, away);
}
