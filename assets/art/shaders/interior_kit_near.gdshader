// interior_kit for what may stand between the camera and Wren in a room (see lens_fade.gdshaderinc).
shader_type spatial;
render_mode ambient_light_disabled, diffuse_burley, specular_schlick_ggx;

#define LENS_FADE
#include "res://assets/art/shaders/lens_fade.gdshaderinc"
#include "res://assets/art/shaders/interior_kit_body.gdshaderinc"
