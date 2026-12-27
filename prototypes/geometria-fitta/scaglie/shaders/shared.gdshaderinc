// PROTOTYPE - NOT FOR PRODUCTION
// The light on an element is the same whether it stands as geometry or lies in the map of the host.

uniform sampler2D host_colour : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float base_roughness = 0.55;
uniform float cavity = 0.55;

#include "res://shaders/flat_form.gdshaderinc"

float widen(float rough, float size) {
	float spread = clamp((1.0 - size) / size, 0.0, 0.5);
	return sqrt(clamp(rough * rough + spread, 0.0, 1.0));
}
