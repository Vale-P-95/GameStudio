shader_type spatial;
// Cloth of a room: seen from both sides, and the light comes through it.
// shadows; what comes after the first bounce was worked out in Blender (cuoci_luce.py), one layer
// for the sky, one for the fire and one for each place of the sun, and is weighed here.
// Alpha of the vertex colour: 0 soaked, 1 dry.
render_mode ambient_light_disabled, diffuse_burley, specular_schlick_ggx, cull_disabled;

#define CLOTH
#include "res://src/levels/narrows_porto/room_surface.gdshaderinc"
