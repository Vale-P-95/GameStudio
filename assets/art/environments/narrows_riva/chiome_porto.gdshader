shader_type spatial;
render_mode cull_disabled, depth_draw_always, alpha_to_coverage;
// Chiome dei pini: bordi sfumati contro il cielo. Ogni pianta costa una chiamata sua: solo per gli alberi, che sono pochi.
#define BORDI_SFUMATI
#include "res://assets/art/environments/narrows_riva/foglie_porto.gdshaderinc"
