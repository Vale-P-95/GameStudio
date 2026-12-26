// Painted still water (design/art/stillmere-bibbia-visiva.md section 7).
// Depth fade from shallow to deep colour, slow waves from two scrolling normal maps, thin
// painted foam bands on the shore, rings where feet step in. No refraction. Banks, houses and
// trees mirror in screen space; what is off screen comes from the sky and any ReflectionProbe.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

#define WATER_MIRROR
#include "res://assets/art/shaders/storybook_water.gdshaderinc"
