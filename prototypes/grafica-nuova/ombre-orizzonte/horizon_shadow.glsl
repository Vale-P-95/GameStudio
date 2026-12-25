#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Mappa d'ombra in pianta da campo di altezze: per ogni cella marcia verso il sole e
// conserva, RELATIVA al suolo, la quota del piano d'ombra dei pieni (terreno, case)
// e l'intervallo base-cima dell'ombra delle chiome.
layout(local_size_x = 8, local_size_y = 8) in;

// R suolo, G pieno (suolo o tetto), B cima chioma, A base chioma.
layout(set = 0, binding = 0) uniform sampler2D field_linear;
layout(set = 0, binding = 1) uniform sampler2D field_nearest;
layout(set = 0, binding = 2, rgba16f) uniform restrict writeonly image2D out_shadow;
layout(set = 0, binding = 3, r16f) uniform restrict writeonly image2D out_canopy_dist;

layout(push_constant, std430) uniform Params {
	vec2 sun_dir;      // direzione orizzontale verso il sole
	float tan_elev;    // tangente dell'elevazione
	float cell;        // metri per cella
	float growth;      // crescita del passo con la distanza
	float max_height;  // quota massima del campo
	int row_from;
	int size;
} p;

void main() {
	ivec2 c = ivec2(gl_GlobalInvocationID.xy) + ivec2(0, p.row_from);
	if (c.x >= p.size || c.y >= p.size) return;
	float inv_world = 1.0 / (float(p.size) * p.cell);
	vec2 uv0 = (vec2(c) + 0.5) / float(p.size);
	float h0 = textureLod(field_linear, uv0, 0.0).r;

	float solid = -4.0;
	float solid_d = 0.0;
	vec2 canopy = vec2(-4.0); // (cima, base)
	float canopy_d = 0.0;
	float d = p.cell;
	for (int i = 0; i < 400; i++) {
		float stride_len = max(p.cell, d * p.growth);
		float level = floor(log2(stride_len / p.cell) + 0.5);
		vec2 uv = uv0 + p.sun_dir * d * inv_world;
		if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) break;
		float drop = d * p.tan_elev;
		// Nessun punto piu' lontano puo' ancora contare: fine.
		if (p.max_height - drop - h0 < max(solid, -1.0)) break;
		float g = textureLod(field_linear, uv, level).g;
		float v = g - drop - h0;
		if (v > solid) { solid = v; solid_d = d; }
		vec2 k = textureLod(field_nearest, uv, level).ba;
		if (k.x > k.y) {
			vec2 n = vec2(k.x, k.y) - drop - h0;
			if (n.x > 0.0) {
				if (canopy.x <= 0.0) {
					canopy = n; canopy_d = d;
				} else if (n.y <= canopy.x + 0.5 && n.x >= canopy.y - 0.5) {
					canopy = vec2(max(canopy.x, n.x), min(canopy.y, n.y)); // si toccano: si fondono
				} else {
					// Intervalli staccati: tiene quello che copre di piu' la fascia bassa (0-4 m).
					float old_cover = min(canopy.x, 4.0) - max(canopy.y, 0.0);
					float new_cover = min(n.x, 4.0) - max(n.y, 0.0);
					if (new_cover > old_cover) { canopy = n; canopy_d = d; }
				}
			}
		}
		d += stride_len;
	}
	imageStore(out_shadow, c, vec4(solid, solid_d, max(canopy.x, -4.0), clamp(canopy.y, -4.0, 500.0)));
	imageStore(out_canopy_dist, c, vec4(canopy_d));
}
