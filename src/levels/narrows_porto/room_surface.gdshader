shader_type spatial;
// A surface of a room lit by what bounces around in it. Sun and flame shine for real, with their
// shadows; what comes after the first bounce was worked out in Blender (cuoci_luce.py), one layer
// for the sky, one for the fire and one for each place of the sun, and is weighed here.
// Alpha of the vertex colour: 0 soaked, 1 dry.
render_mode ambient_light_disabled, diffuse_burley, specular_schlick_ggx, cull_back;

#include "res://src/levels/narrows_porto/room_surface.gdshaderinc"
