// Skin, eyes and lids of the squonk: the baked textures, wet under the tears, turning to
// clear water as `melt` goes to 1 (SquonkBody drives it).
shader_type spatial;
// Both sides: the hollow of the ears is open, and its inside shows when it lifts its head.
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;

#include "squonk_skin.gdshaderinc"
