// interior_ink for what may stand between the camera and Wren in a room (see lens_fade.gdshaderinc).
shader_type spatial;
render_mode cull_front, unshaded, fog_disabled, shadows_disabled;

#define LENS_FADE
#include "res://assets/art/shaders/lens_fade.gdshaderinc"
#include "res://assets/art/shaders/interior_ink_body.gdshaderinc"
