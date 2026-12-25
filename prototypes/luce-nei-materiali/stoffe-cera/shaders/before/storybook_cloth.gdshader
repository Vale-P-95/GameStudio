// PROTOTYPE - NOT FOR PRODUCTION
// Cloth in the wind for flags, banners and washing lines. No simulation: the vertices wave
// with the shared wind, so it costs almost nothing. The mesh needs some subdivisions, and
// UV tells where it is held: with `held_top` off, the left edge (UV.x = 0) is the pole side;
// with it on, the top edge (UV.y = 0) hangs from the line.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;

#include "res://shaders/before/wind.gdshaderinc"

uniform sampler2D albedo_texture : source_color, hint_default_white, filter_linear_mipmap;
uniform vec4 albedo_color : source_color = vec4(0.91, 0.87, 0.78, 1.0);
uniform bool held_top = false;
// Metres of swing of the free edge at wind strength 1.
uniform float amplitude = 0.22;
// Light that comes through the cloth when the sun is behind it.
uniform vec4 backlight_color : source_color = vec4(0.45, 0.38, 0.26, 1.0);

void vertex() {
	float free = held_top ? UV.y : UV.x;
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float phase = dot(world.xz, vec2(1.7, 2.3)) + world.y * 1.3 - TIME * (3.0 + wind_field.w * 2.0);
	float wave = sin(phase) * 0.7 + sin(phase * 2.3 + 1.7) * 0.3;
	float push = amplitude * wind_field.z * (1.0 + wind_field.w);
	VERTEX += NORMAL * wave * push * free;
	// The wind also lifts what hangs.
	VERTEX.y += (held_top ? push * 0.35 * free * free : wave * push * 0.2 * free);
}

void fragment() {
	vec4 tex = texture(albedo_texture, UV) * albedo_color;
	ALBEDO = tex.rgb;
	ROUGHNESS = 0.95;
	BACKLIGHT = backlight_color.rgb;
}
