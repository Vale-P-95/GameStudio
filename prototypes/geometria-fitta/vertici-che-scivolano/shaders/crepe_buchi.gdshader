// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
shader_type spatial;
render_mode cull_back, unshaded, shadows_disabled;

// Come nel gioco: i retri non si disegnano. Dove crepe.gdshader copre e questo no, si vede attraverso: buco vero.
#include "scivola.gdshaderinc"

void vertex() {
	scivola(VERTEX, NORMAL, TANGENT, BINORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	ALBEDO = vec3(0.1);
}
