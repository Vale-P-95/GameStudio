shader_type spatial;
// The shapes alone, without light. Red how far what stands in each pixel is, its
// logarithm so that near and far edges show alike; the sky is black. Green and blue which way the
// surface faces, from the distance alone: the bumps of the stone do not count.
render_mode unshaded, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 there = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float far = -there.z / there.w;
	vec3 at = mat3(INV_VIEW_MATRIX) * (there.xyz / there.w);
	vec3 facing = abs(normalize(cross(dFdx(at), dFdy(at)) + vec3(0.0, 1e-9, 0.0)));
	float red = clamp(1.0 - log(max(far, 0.3) / 0.3) / 8.0, 0.02, 1.0);
	ALBEDO = depth <= 0.000001 ? vec3(0.0) : vec3(red, facing.x, facing.z);
	ALPHA = 1.0;
}
