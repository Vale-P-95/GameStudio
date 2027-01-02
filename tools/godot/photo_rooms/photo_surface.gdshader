shader_type spatial;
// The same surface, unlit, with one of its ingredients in place of the picture (photo_rooms.gd).
render_mode unshaded, ambient_light_disabled, cull_back;

#define PHOTO
#include "res://src/levels/narrows_porto/room_surface.gdshaderinc"
