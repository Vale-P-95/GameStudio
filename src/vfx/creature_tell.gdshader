// Attack tell: a glow along the outline of the creature that gathers through
// the windup (`charge`), and the short flash of a blow (`flash`). A flat wash
// over the whole body hid the model and read as a rendering fault, so the
// steady tell stays on the rim.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;

#include "res://src/vfx/creature_tell.gdshaderinc"
