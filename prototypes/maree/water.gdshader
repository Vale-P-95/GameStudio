shader_type spatial;
render_mode cull_disabled, depth_draw_never;
// Plain water for reading depths: pale where one can wade, dark where one cannot, white at the edge.
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float raw = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	vec3 bed = (INV_VIEW_MATRIX * vec4(behind.xyz / behind.w, 1.0)).xyz;
	float deep = max(world.y - bed.y, 0.0);
	vec3 colour = mix(vec3(0.33, 0.55, 0.75), vec3(0.05, 0.16, 0.32), smoothstep(0.1, 2.0, deep));
	float edge = 1.0 - smoothstep(0.015, 0.05, deep);
	ALBEDO = mix(colour, vec3(0.95), edge);
	ALPHA = mix(0.5, 0.93, smoothstep(0.0, 1.6, deep));
	ROUGHNESS = 0.6;
	SPECULAR = 0.05;
}
