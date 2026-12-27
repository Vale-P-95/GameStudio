// The painted water without its mirror: rivers, springs and pools under the trees. It asks for no
// copy of the screen (see storybook_water.gdshaderinc).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/storybook_water.gdshaderinc"
