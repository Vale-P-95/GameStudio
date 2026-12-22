// Daylight falling through a window: soft additive ribbons from the pane to the floor.
// UV.x across the ribbon, UV.y from the pane (0) to the floor (1). Replaces volumetric fog.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 tint : source_color = vec3(1.0, 0.93, 0.80);
uniform float intensity : hint_range(0.0, 1.0) = 0.065;
uniform sampler2D wear_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);

void fragment() {
	float across = smoothstep(0.0, 0.30, UV.x) * smoothstep(1.0, 0.70, UV.x);
	float along = smoothstep(0.0, 0.04, UV.y) * pow(clamp(1.0 - UV.y, 0.0, 1.0), 2.0);
	float streaks = texture(wear_noise, vec2(UV.x * 0.55 + COLOR.r, TIME * 0.008 + UV.y * 0.05)).r;
	float smoke = texture(wear_noise, vec2(UV.x * 0.4 - TIME * 0.011, UV.y * 0.6 + TIME * 0.006)).g;
	// Soft where it meets furniture, and gone when the camera is inside it.
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float gap = clamp((VERTEX.z - behind.z / behind.w) / 0.35, 0.0, 1.0);
	float near = smoothstep(0.4, 1.6, -VERTEX.z);
	ALBEDO = tint * day_tint * intensity * across * along * (0.35 + streaks * 1.1) * (0.6 + smoke * 0.7) * gap * near;
}
