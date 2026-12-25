// PROTOTYPE - NOT FOR PRODUCTION
// Plain ground of the test scenes, under the three-tone light of the lands.
shader_type spatial;
#include "res://assets/art/shaders/storybook_ramp.gdshaderinc"
uniform vec3 paint : source_color = vec3(0.72, 0.60, 0.33);
void fragment() {
	ALBEDO = paint;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
