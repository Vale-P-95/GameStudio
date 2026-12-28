/* Ciocche di Wren, pareggiate con Cycles. Il colore e' gia' finito nell'atlante; nei vertici ci sono la tinta della ciocca (rgb)
   e la luce che le arriva da un cielo uniforme, rimbalzi compresi (alfa, radice quadrata), calcolata in Blender. */
shader_type spatial;
render_mode cull_disabled;
#define SOGLIA 0.8
#include "wren_capelli.gdshaderinc"
