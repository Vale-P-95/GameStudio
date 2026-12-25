// creature_tell for a body with pose memory.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

#define LIVING
#include "res://src/vfx/creature_tell.gdshaderinc"
