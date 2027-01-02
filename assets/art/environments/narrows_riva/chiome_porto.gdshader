shader_type spatial;
// La profondita' la scrive solo la passata che il motore fa prima, sulla parte piena degli aghi: cosi'
// le foglie nascoste si scartano senza colorarle. Con depth_draw_always si coloravano tutte (6-10 ms).
render_mode world_vertex_coords, cull_disabled, depth_draw_opaque, alpha_to_coverage;
// Chiome dei pini: bordi sfumati contro il cielo. Ogni pianta costa una chiamata sua: solo per gli alberi, che sono pochi.
#define BORDI_SFUMATI
#include "res://assets/art/environments/narrows_riva/foglie_porto.gdshaderinc"
