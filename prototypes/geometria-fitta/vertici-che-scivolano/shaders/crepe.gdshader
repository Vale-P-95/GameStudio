shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;

// Prova delle crepe: da fuori, in una superficie chiusa non si vede mai un retro. Ogni pixel magenta è un buco.
#include "scivola.gdshaderinc"

void vertex() {
	scivola(VERTEX, NORMAL, UV, CUSTOM0, CUSTOM1, MODEL_MATRIX, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	ALBEDO = FRONT_FACING ? vec3(0.1) : vec3(1.0, 0.0, 1.0);
}
