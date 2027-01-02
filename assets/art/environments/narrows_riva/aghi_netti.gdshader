shader_type spatial;
render_mode world_vertex_coords, cull_disabled;
// Chiome dei pini con FSR 2: ritaglio netto, fuori dai trasparenti. I bordi li rifa' FSR 2.
#define AGHI
#include "res://assets/art/environments/narrows_riva/foglie_porto.gdshaderinc"
