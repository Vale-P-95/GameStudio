// PROTOTYPE - NOT FOR PRODUCTION
// Lettura della mappa d'ombra d'orizzonte. hs_lit() rende 1 = al sole, 0 = in ombra.
uniform sampler2D hs_field : filter_linear, repeat_disable;
uniform sampler2D hs_new : filter_linear, repeat_disable;
uniform sampler2D hs_new_dist : filter_linear, repeat_disable;
uniform sampler2D hs_old : filter_linear, repeat_disable;
uniform sampler2D hs_old_dist : filter_linear, repeat_disable;
uniform vec3 hs_sun_new; // xz verso il sole, z = tangente dell'elevazione
uniform vec3 hs_sun_old;
uniform float hs_blend = 1.0;
uniform float hs_world = 1024.0;
uniform float hs_penumbra = 0.012;
uniform bool hs_enabled = false;
// Fusione con l'ombra vicina di Godot: per distanza dalla camera e per distanza dall'occlusore.
uniform vec2 hs_view_fade = vec2(40.0, 58.0);
uniform vec2 hs_occluder_fade = vec2(25.0, 55.0);
uniform float hs_canopy_density = 0.96;

// pos = punto nel mondo; skip = metri di marcia da saltare (auto-ombra di case e chiome);
// far_only = quota del risultato riservata agli occlusori lontani.
float hs_one(sampler2D map, sampler2D cdist, vec3 sun, vec3 pos, float skip, float view_w) {
	// Saltare i primi metri = leggere la stessa retta un po' piu' avanti verso il sole.
	vec2 xz = pos.xz + sun.xy * skip;
	float y = pos.y + skip * sun.z;
	vec2 uv = xz / hs_world + 0.5;
	float ground = textureLod(hs_field, uv, 0.0).r;
	float agl = y - ground + 0.35;
	vec4 m = textureLod(map, uv, 0.0);
	float cd = textureLod(cdist, uv, 0.0).r;
	float ws = clamp(m.g * hs_penumbra, 0.3, 8.0);
	float wc = clamp(cd * hs_penumbra, 0.5, 8.0);
	float solid = 1.0 - smoothstep(-ws, ws, agl - m.r);
	float canopy = smoothstep(-wc, wc, agl - m.a) * (1.0 - smoothstep(-wc, wc, agl - m.b));
	// Intervallo vuoto (cima sotto il suolo): nessuna chioma.
	canopy *= smoothstep(-1.0, 0.5, m.b) * hs_canopy_density;
	solid *= max(view_w, smoothstep(hs_occluder_fade.x, hs_occluder_fade.y, m.g + skip));
	canopy *= max(view_w, smoothstep(hs_occluder_fade.x, hs_occluder_fade.y, cd + skip));
	return (1.0 - solid) * (1.0 - canopy);
}

float hs_lit(vec3 pos, float skip, float view_dist) {
	if (!hs_enabled) {
		return 1.0;
	}
	float view_w = smoothstep(hs_view_fade.x, hs_view_fade.y, view_dist);
	float lit = hs_one(hs_new, hs_new_dist, hs_sun_new, pos, skip, view_w);
	if (hs_blend < 1.0) {
		lit = mix(hs_one(hs_old, hs_old_dist, hs_sun_old, pos, skip, view_w), lit, hs_blend);
	}
	return lit;
}
