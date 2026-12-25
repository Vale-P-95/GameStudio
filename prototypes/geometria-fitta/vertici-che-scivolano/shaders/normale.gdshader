// PROTOTIPO - NON PER LA PRODUZIONE (PROTOTYPE - NOT FOR PRODUCTION)
shader_type spatial;

// Mesh normale del gioco: serve per il modello denso (la verita) e per i LOD automatici di Godot.
#include "aspetto.gdshaderinc"

void fragment() {
	if (con_texture) {
		vec3 r = texture(orm, UV).rgb;
		ALBEDO = texture(colore, UV).rgb;
		NORMAL_MAP = texture(normale, UV).rgb;
		AO = r.r;
		ROUGHNESS = r.g;
	} else {
		ALBEDO = mix(scuro, chiaro, texture(grana, UV * vec2(3.0, 2.0) * ripeti).r);
		ROUGHNESS = ruvido;
	}
}
