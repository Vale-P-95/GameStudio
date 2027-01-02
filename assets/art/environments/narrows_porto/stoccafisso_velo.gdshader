shader_type spatial;
render_mode cull_back, depth_draw_never;
// La parte di pesce che copre Wren, in trasparenza vera: una grana di pixel con FSR 2 si vedrebbe.
#define VELO
#include "res://assets/art/environments/narrows_porto/stoccafisso.gdshaderinc"
