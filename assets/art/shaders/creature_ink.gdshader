// creature_ink.gdshader
// Sepia line of the creatures: an inverted hull drawn as the next pass of the body's material.
// Unlike ink_outline.gdshader it takes the light of the scene and never gets brighter than half
// the colour of the skin next to it, so on a dark body in a dark wood it stays a line of ink
// instead of a pale glowing thread.
shader_type spatial;
render_mode cull_front, specular_disabled;


#include "res://assets/art/shaders/creature_ink.gdshaderinc"
