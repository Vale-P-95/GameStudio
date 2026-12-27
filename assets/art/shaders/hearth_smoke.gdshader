// Thin smoke that climbs from a fire into the hood. One soft puff per particle, lit from below.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 lit_color : source_color = vec3(0.78, 0.48, 0.28);
uniform vec3 cool_color : source_color = vec3(0.36, 0.33, 0.33);
// Metres over which a puff fades against what stands behind it.
uniform float soft_depth = 0.20;
uniform float density : hint_range(0.0, 1.0) = 0.10;

varying float life;
varying float puff;

void vertex() {
	life = INSTANCE_CUSTOM.y;
	puff = float(INSTANCE_ID) * 0.37;
	float size = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = UV - 0.5;
	float n = texture(flow_noise, UV * 0.35 + vec2(puff, puff * 0.6 - TIME * 0.03)).r;
	float shape = smoothstep(0.5, 0.05, length(p) + (n - 0.5) * 0.35);
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float soft = clamp((VERTEX.z - behind.z / behind.w) / soft_depth, 0.0, 1.0);
	ALBEDO = mix(lit_color, cool_color, smoothstep(0.0, 0.6, life));
	ALPHA = shape * density * soft * smoothstep(0.0, 0.18, life) * smoothstep(1.0, 0.45, life);
}
