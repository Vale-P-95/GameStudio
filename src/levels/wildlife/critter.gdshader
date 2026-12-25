shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;

#include "res://src/levels/wildlife/critter_motion.gdshaderinc"

varying flat vec4 drive;

void vertex() {
	drive = INSTANCE_CUSTOM;
	VERTEX = critter_move(VERTEX, UV, drive, TIME);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
