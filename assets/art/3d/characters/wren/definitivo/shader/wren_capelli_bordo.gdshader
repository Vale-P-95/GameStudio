/* Seconda passata delle ciocche: solo i bordi sfumati, sopra i capelli pieni gia' disegnati. */
shader_type spatial;
render_mode cull_disabled, blend_mix, depth_draw_never, shadows_disabled;
#define BORDO
#define SOGLIA 0.8
#include "wren_capelli.gdshaderinc"
