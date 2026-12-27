// PROTOTYPE - NOT FOR PRODUCTION
// Relief of the building atlas: which strip a pixel reads, how deep it is, its own light.
// The strips are those of uscita/ibrido/*_h.json (pixels of the 4096 atlas).
#ifndef KIT_RELIEF_INC
#define KIT_RELIEF_INC

const float KIT_PX = 4096.0;

struct KitStrip {
	vec4 rect;  // corner and size, atlas pixels
	float wrap;  // 1 = repeats along U
	float depth;  // metres
	vec2 metres;  // metres per atlas pixel the horizons were computed with (u, v)
	vec2 across;  // which axis tells the size of the grooves: V for boards, U for straw
	float stride;  // metres between two steps of the march
};

KitStrip kit_strip(vec2 p) {
	KitStrip s;
	s.wrap = 1.0;
	s.across = vec2(0.5);
	if (p.y < 1024.0) {
		s.rect = vec4(floor(p.x / 2048.0) * 2048.0, floor(p.y / 256.0) * 256.0, 2048.0, 256.0);
		s.wrap = p.y < 512.0 ? 1.0 : 0.0;
		s.depth = p.y < 512.0 ? 0.022 : 0.010;
		s.metres = vec2(0.00108, 0.00125);
		s.across = vec2(0.0, 1.0);
		s.stride = 0.006;
	} else if (p.y < 2048.0) {
		s.rect = vec4(floor(p / 512.0) * 512.0, 512.0, 512.0);
		s.wrap = 0.0;
		s.depth = 0.045;
		s.metres = vec2(0.00176, 0.00195);
		s.stride = 0.016;
	} else if (p.y < 3072.0) {
		bool turf = p.x >= 2048.0;
		s.rect = vec4(turf ? 2048.0 : 0.0, 2048.0, 2048.0, 1024.0);
		s.depth = turf ? 0.06 : 0.006;
		s.metres = turf ? vec2(0.00188, 0.00312) : vec2(0.00196);
		s.stride = turf ? 0.02 : 0.02;
	} else if (p.x < 2048.0) {
		s.rect = vec4(0.0, 3072.0, 2048.0, 1024.0);
		s.depth = 0.08;
		s.metres = vec2(0.00114, 0.00312);
		s.across = vec2(1.0, 0.0);
		s.stride = 0.012;
	} else {
		s.rect = vec4(floor(p / 512.0) * 512.0, 512.0, 512.0);
		s.wrap = 0.0;
		s.depth = 0.0;
		s.metres = vec2(0.002);
		s.stride = 0.01;
		if (p.y < 3584.0) {
			if (p.x < 3072.0) {
				s.depth = 0.003;
				s.metres = vec2(0.0004);
			} else if (p.x < 3584.0) {
				s.depth = 0.002;
				s.metres = vec2(0.00188, 0.00144);
			} else {
				s.depth = 0.015;
				s.metres = vec2(0.00144, 0.00205);
				s.wrap = 1.0;
				s.stride = 0.005;
			}
		}
	}
	return s;
}

// The horizons know the relief at the size of `metres`; a stretched piece has gentler slopes.
// `rate` = atlas pixels per metre along the light, in the plane of the surface; `deep` = depth in
// use over the nominal one.
float kit_sun(vec4 lo, vec4 hi, vec2 rate, float up, float flat_len, vec2 metres, float deep, float softness) {
	float t = relief_tangent(lo, hi, rate) * deep * length(rate * metres) / max(flat_len, 1e-4);
	float d = (up - t * flat_len) * inversesqrt(1.0 + t * t);
	return smoothstep(-softness, softness, d);
}

#endif
