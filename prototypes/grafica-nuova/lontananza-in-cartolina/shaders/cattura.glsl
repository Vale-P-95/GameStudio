#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Copia colore (HDR lineare, prima del tonemapping, nebbia gia' applicata) e distanza
// di un settore nello strato `layer` della cache.
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D in_colore;
layout(set = 0, binding = 1) uniform sampler2D in_prof;
layout(set = 0, binding = 2, rgba16f) uniform writeonly image2DArray out_colore;
layout(set = 0, binding = 3, r16f) uniform writeonly image2DArray out_dist;
layout(push_constant) uniform P { float vicino; float lontano; int layer; int pad; } p;

const float CIELO = 60000.0;

float distanza(float d) {
	// Reverse-Z: 1 sul piano vicino, 0 sul lontano. Ritorna la profondita' di vista (metri).
	return d <= 0.0 ? CIELO : p.vicino * p.lontano / (p.vicino + d * (p.lontano - p.vicino));
}

void main() {
	ivec2 size = textureSize(in_prof, 0);
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= size.x || px.y >= size.y) return;
	float z = distanza(texelFetch(in_prof, px, 0).r);
	vec4 c = vec4(0.0);
	if (z < CIELO) {
		c = vec4(texelFetch(in_colore, px, 0).rgb, 1.0); // premoltiplicato
	} else {
		// Dilata la distanza sul cielo accanto alle sagome: il filtro bicubico del
		// colore puo' cosi' sfumare il bordo invece di tagliarlo.
		for (int y = -2; y <= 2; y++)
			for (int x = -2; x <= 2; x++)
				z = min(z, distanza(texelFetch(in_prof, clamp(px + ivec2(x, y), ivec2(0), size - 1), 0).r));
	}
	imageStore(out_colore, ivec3(px, p.layer), c);
	imageStore(out_dist, ivec3(px, p.layer), vec4(z));
}
