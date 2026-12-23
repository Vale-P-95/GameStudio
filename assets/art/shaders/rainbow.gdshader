// A soft arc of colours that stands in the spray of a waterfall (waterfall.gd). UV spans the
// card; the arc is centred on the middle of its lower edge.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform float strength : hint_range(0.0, 1.0) = 0.24;
uniform float inner = 0.72;

void fragment() {
	vec2 at = vec2((UV.x - 0.5) * 2.0, 1.0 - UV.y);
	float band = (length(at) - inner) / 0.20;
	vec3 hue = clamp(abs(fract(vec3(0.0, 0.667, 0.333) + (1.0 - band) * 0.76) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
	float shape = smoothstep(0.0, 0.25, band) * smoothstep(1.0, 0.75, band);
	float spray = texture(flow_noise, UV * 0.4 + vec2(TIME * 0.02, TIME * 0.035)).r;
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float soft = clamp((VERTEX.z - behind.z / behind.w) / 0.8, 0.0, 1.0);
	ALBEDO = pow(hue, vec3(1.4));
	ALPHA = shape * strength * soft * smoothstep(0.15, 0.65, spray + 0.15) * smoothstep(0.0, 0.16, at.y) * smoothstep(-0.35, 0.45, at.x);  // only the arc against the shade
}
