shader_type spatial;
// A splash of clay or pigment on a creature: a blot with a torn edge and a
// ring of droplets, thrown on the skin along the ball's flight. Laid as an
// extra pass over the model, so it follows the skin in every pose.
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley;

#include "res://src/shaders/pigment_stain.gdshaderinc"
