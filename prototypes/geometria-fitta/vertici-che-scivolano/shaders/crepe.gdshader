// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;

// Prova delle crepe: magenta = retro in vista, cioè un buco oppure una piega (li distingue crepe_buchi.gdshader).
#include "scivola.gdshaderinc"

void vertex() {
	scivola(VERTEX, NORMAL, TANGENT, BINORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	ALBEDO = FRONT_FACING ? vec3(0.1) : vec3(1.0, 0.0, 1.0);
}
