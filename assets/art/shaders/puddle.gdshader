// Still water in the cart ruts: an uneven edge that darkens into wet mud, and the sky in it.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;

uniform sampler2D edge_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 deep_color : source_color = vec3(0.10, 0.085, 0.075);
uniform vec3 mud_color : source_color = vec3(0.16, 0.10, 0.07);
uniform float edge_scale = 0.55;
uniform float ripple_scale = 1.4;
uniform float ripple_height : hint_range(0.0, 0.2) = 0.035;

varying vec3 world_position;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 ground = world_position.xz;
	float rough_edge = texture(edge_noise, ground * edge_scale).r - 0.5;
	rough_edge += (texture(edge_noise, ground * edge_scale * 3.1 + 0.37).r - 0.5) * 0.4;
	float reach = length(UV - 0.5) * 2.0 + rough_edge * 0.75;
	float water = smoothstep(0.70, 0.62, reach);
	float wet = smoothstep(0.98, 0.60, reach);
	vec2 drift = ground * ripple_scale + vec2(TIME * 0.012, -TIME * 0.009);
	vec2 slope = vec2(texture(edge_noise, drift).r, texture(edge_noise, drift.yx + 0.5).r) - 0.5;
	vec3 up = normalize(vec3(slope.x * ripple_height * water, 1.0, slope.y * ripple_height * water));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	ALBEDO = mix(mud_color, deep_color, water);
	ROUGHNESS = mix(0.45, 0.03, water);
	SPECULAR = mix(0.4, 0.75, water);
	ALPHA = max(water * 0.94, wet * 0.6);
}
