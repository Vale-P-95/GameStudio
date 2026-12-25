// Thin sepia line around an animal: the same motion, grown along the normal.
shader_type spatial;
render_mode unshaded, cull_front;

#include "res://src/levels/wildlife/critter_motion.gdshaderinc"

uniform vec3 ink : source_color = vec3(0.16, 0.1, 0.06);
uniform float width = 0.004;

void vertex() {
	VERTEX = critter_move(VERTEX + NORMAL * width, UV, INSTANCE_CUSTOM, TIME);
}

void fragment() {
	ALBEDO = ink;
}
