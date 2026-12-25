// pigment_stain for a body with pose memory.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley;

#define LIVING
#include "res://src/shaders/pigment_stain.gdshaderinc"
