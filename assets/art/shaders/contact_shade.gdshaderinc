// The small shadows of the sun computed by `ContactShadows`, for the light() of a shader:
//
//	#include "res://assets/art/shaders/contact_shade.gdshaderinc"
//	void light() {
//		float seen = ATTENUATION * contact_shade(FRAGCOORD.xy, VIEWPORT_SIZE, LIGHT_IS_DIRECTIONAL);
//
// and `seen` in the place of ATTENUATION. Without the effect the picture is one of another size
// and the answer is 1. Only for opaque things: glass and water would read what is behind them.
global uniform sampler2D contact_shade_map : filter_linear, repeat_disable, hint_default_white;
// Less than 1 where the shape already darkens itself, as grass does.
uniform float contact_strength : hint_range(0.0, 1.0) = 1.0;

float contact_shade(vec2 pixel, vec2 viewport, bool from_the_sun) {
	if (!from_the_sun || textureSize(contact_shade_map, 0) != ivec2(viewport + 0.5)) {
		return 1.0;
	}
	// Read at the corner of the pixel: one reading, the mean of four. Calms the finest blades.
	return mix(1.0, textureLod(contact_shade_map, (floor(pixel) + 1.0) / viewport, 0.0).r, contact_strength);
}
