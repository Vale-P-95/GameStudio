// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Writes which page each pixel wants: R = x, G = y, B = level | (id + 1) << 4. Black = nothing.

#include "res://virtual_texture.gdshaderinc"

uniform float pages_side = 128.0;
uniform float shrink = 8.0; // Main height / height of this picture.
uniform int vt_id = 0;
uniform vec2 uv_scale = vec2(1.0);

vec3 to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec2 texels = vec2(pages_side * VT_PAYLOAD / shrink);
	float wanted = vt_level(dFdx(uv) * texels, dFdy(uv) * texels);
	int level = clamp(int(floor(wanted)), 0, findMSB(int(pages_side)));
	ivec2 page = ivec2(fract(uv) * float(int(pages_side) >> level));
	ALBEDO = to_linear(vec3(vec2(page), float(level | ((vt_id + 1) << 4))) / 255.0);
}
