// Thin sepia outline that follows the same deformation (inverted hull).
shader_type spatial;
render_mode cull_front, unshaded;

#include "living_motion.gdshaderinc"

uniform vec3 ink_color : source_color = vec3(0.16, 0.09, 0.06);
uniform float width = 0.004;

void vertex() {
	vec3 n = NORMAL;
	living_deform(VERTEX, n, BONE_INDICES, BONE_WEIGHTS, VERTEX_ID);
	VERTEX += n * width;
}

void fragment() {
	ALBEDO = ink_color;
}
