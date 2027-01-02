shader_type spatial;
render_mode blend_mix, depth_prepass_alpha;
// La terra che passa da un suolo all'altro e sale ai piedi di muri e rocce, stesa sul mondo come il prato: dove copre il
// prato coincide con lui. Colore dei vertici: rosso = battuto, verde = quanto e' verde, blu = quanto copre, alfa = quanto e' verde prato e non polvere d'ardesia.
// Dove copre del tutto (metà della sua superficie) scrive prima la profondità: il suolo sotto non si colora due volte. Chi la indossa
// non deve fare ombra (HarbourShore.NO_SHADOW), altrimenti con questa passata la farebbe.
#include "res://assets/art/environments/narrows_riva/prato.gdshaderinc"

void fragment() {
	vec4 m1, m2;
	vec3 feltro, colore, nel_mondo;
	float ombra;
	float alto = grana(m1, m2, feltro);
	float copre = smoothstep(0.34, 0.62, COLOR.b + alto * 0.5 * smoothstep(0.0, 0.2, COLOR.b) * (1.0 - smoothstep(0.85, 1.0, COLOR.b)));
	// un pixel su cinque e' trasparente: si ferma qui, senza altre letture e senza luci
	if (copre < 0.004) {
		discard;
	}
	zolla(COLOR.r, COLOR.g, 0.0, m1, m2, feltro, colore, nel_mondo, ombra);
	float polvere = 1.0 - COLOR.a;
	float luce = dot(colore, vec3(0.3, 0.5, 0.2));
	ALBEDO = mix(colore, vec3(1.06, 1.0, 0.91) * luce * 1.15, polvere);
	// quasi pieno vale pieno: la passata della profondità parte da 0,99 e lì sotto non c'è più niente da mescolare
	ALPHA = copre > 0.99 ? 1.0 : copre;
	NORMAL = normalize((VIEW_MATRIX * vec4(nel_mondo, 0.0)).xyz);
	ROUGHNESS = 0.94;
	SPECULAR = 0.3;
	AO = ombra;
	AO_LIGHT_AFFECT = 0.35;
}
