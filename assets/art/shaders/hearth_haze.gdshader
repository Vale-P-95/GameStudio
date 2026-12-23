// Hot air above a fire: bends what is behind it. Drawn before the flames, so they stay crisp.
shader_type spatial;
render_mode skip_vertex_transform, blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D screen_texture : hint_screen_texture, filter_linear;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform float strength : hint_range(0.0, 0.05) = 0.010;

void vertex() {
	vec3 center = MODEL_MATRIX[3].xyz;
	vec3 look = INV_VIEW_MATRIX[3].xyz - center;
	look.y = 0.0;
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look + vec3(0.0001, 0.0, 0.0)));
	float wide = length(MODEL_MATRIX[0].xyz);
	float tall = length(MODEL_MATRIX[1].xyz);
	vec3 world = center + side * VERTEX.x * wide + vec3(0.0, VERTEX.y * tall, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
}

void fragment() {
	vec2 a = texture(flow_noise, UV * vec2(0.55, 0.40) + vec2(0.0, TIME * 0.32)).rg - 0.5;
	vec2 b = texture(flow_noise, UV * vec2(0.90, 0.60) + vec2(0.4, TIME * 0.47)).rg - 0.5;
	float mask = smoothstep(0.5, 0.15, abs(UV.x - 0.5)) * smoothstep(0.0, 0.35, UV.y) * smoothstep(1.0, 0.75, UV.y);
	vec2 shift = (a + b) * strength * mask / max(1.0, -VERTEX.z * 0.5);
	float depth = texture(depth_texture, SCREEN_UV + shift).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	// Never drags in something that stands in front of the fire.
	shift *= step(behind.z / behind.w, VERTEX.z);
	ALBEDO = texture(screen_texture, SCREEN_UV + shift).rgb;
	ALPHA = mask;
}
