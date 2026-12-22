// Shadows of the painted clouds, sliding over the land with the wind. One full screen pass
// that darkens what is already drawn, so terrain, trees and houses get the same shadow
// without touching their shaders. Water and other transparent surfaces are not shaded.
shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, depth_test_disabled, cull_disabled, fog_disabled;

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler2D cloud_noise : filter_linear_mipmap, repeat_enable;
uniform vec4 shadow_tint : source_color = vec4(0.62, 0.64, 0.76, 1.0);
uniform float strength : hint_range(0.0, 1.0) = 0.6;
// 0 = clear sky, 1 = fully overcast (same value as the painted sky).
uniform float cloud_coverage : hint_range(0.0, 1.0) = 0.45;
// Cloud size: one repeat of the noise every 1 / world_scale metres.
uniform float world_scale = 0.0022;
// Metres per second.
uniform float drift_speed = 6.0;
// The haze already veils the far land: the shadows fade out inside it.
uniform float fade_start = 250.0;
uniform float fade_end = 650.0;

global uniform vec4 wind_field;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	float depth = texture(depth_texture, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(SCREEN_UV, depth) * 2.0 - 1.0;
	bool is_sky = depth >= 0.999999;
#else
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, depth);
	bool is_sky = depth <= 0.000001;
#endif
	vec4 view = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	view.xyz /= view.w;
	vec3 world = (INV_VIEW_MATRIX * vec4(view.xyz, 1.0)).xyz;
	vec2 wind = dot(wind_field.xy, wind_field.xy) > 0.0 ? normalize(wind_field.xy) : vec2(1.0, 0.0);
	vec2 uv = (world.xz - wind * drift_speed * TIME) * world_scale;
	float n = texture(cloud_noise, uv).r;
	float edge = 1.0 - cloud_coverage;
	float shade = smoothstep(edge - 0.08, edge + 0.12, n);
	shade *= 1.0 - smoothstep(fade_start, fade_end, length(view.xyz));
	ALBEDO = is_sky ? vec3(1.0) : mix(vec3(1.0), shadow_tint.rgb, shade * strength);
}
