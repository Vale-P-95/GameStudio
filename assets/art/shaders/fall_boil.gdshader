// Foam that boils at the foot of a waterfall and drifts away in broken rings (waterfall.gd).
// UV runs over the disc, its centre is the foot of the fall.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, shadows_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 foam_color : source_color = vec3(0.95, 0.99, 0.99);
uniform float metres = 9.0;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
// Metres over which the foam thins out against stones and banks: 0 leaves a cut edge.
uniform float soft_foot = 0.0;

void fragment() {
	vec2 at = (UV - 0.5) * metres;
	float away = length(at) / (metres * 0.5);
	vec2 way = at / max(length(at), 0.01);
	float turn = texture(flow_noise, at * 0.07 + 0.4).r;
	// Two drifts half a cycle apart, so the rings never stretch into spokes as TIME grows.
	float first = fract(TIME * 0.125);
	float second = fract(first + 0.5);
	float blend = abs(first * 2.0 - 1.0);
	vec2 one = at - way * first * 4.0;
	vec2 two = at - way * second * 4.0 + vec2(3.7, 1.9);
	float cells = mix(texture(flow_noise, one * 0.16 + turn * 0.2).r, texture(flow_noise, two * 0.16 + turn * 0.2).r, blend);
	float small = mix(texture(flow_noise, one * 0.47 - turn * 0.3).r, texture(flow_noise, two * 0.47 - turn * 0.3).r, blend);
	float net = 1.0 - smoothstep(0.0, 0.07, abs(cells * 0.6 + small * 0.4 - 0.5));
	float full = smoothstep(0.75, 0.10, away + (cells - 0.5) * 0.7);
	ALBEDO = foam_color;
	ROUGHNESS = 1.0;
	ALPHA = clamp(full * 0.95 + net * 0.75 * smoothstep(1.0, 0.35, away), 0.0, 1.0) * smoothstep(1.0, 0.8, away);
	if (soft_foot > 0.0) {
		// The boil also tears into tongues on its rim, never one round outline.
		ALPHA *= smoothstep(0.98, 0.55, away + (small - 0.5) * 0.9);
		vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
		ALPHA *= smoothstep(0.0, soft_foot, VERTEX.z - behind.z / behind.w);
	}
}
