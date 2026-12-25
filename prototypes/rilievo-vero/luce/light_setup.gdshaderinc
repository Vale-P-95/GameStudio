// PROTOTYPE - NOT FOR PRODUCTION
// What fragment() hands over to light(). Included by light_pbr and light_storybook.
#ifndef RELIEF_LIGHT_SETUP_INC
#define RELIEF_LIGHT_SETUP_INC
#include "relief_light.gdshaderinc"

varying vec4 relief_lo;
varying vec4 relief_hi;
varying vec3 relief_tx; // view space, +U of the image
varying vec3 relief_ty; // view space, +V of the image (down)
varying vec3 relief_n; // MACRO normal, view space
varying vec3 relief_cavity; // the occlusion that is inside ALBEDO; light() takes it back out
varying float relief_soft;

// Sky left at the bottom of the deepest joint. Our painted colours are already dark in the joints:
// with 0 they go black. #define it before the include to change it.
#ifndef RELIEF_SKY_LEAST
#define RELIEF_SKY_LEAST 0.45
#endif

// Last line of fragment(), once ALBEDO and SPECULAR are final. The occlusion goes into ALBEDO and
// not into AO, so that SkyShade cannot undo it; direct light divides it out. Dielectrics only.
// (A macro, because Godot forbids writing varyings inside functions.)
#define RELIEF_SETUP(LO, HI, TX, TY, N, SOFTNESS) { \
	relief_lo = LO; relief_hi = HI; relief_tx = TX; relief_ty = TY; relief_n = N; \
	relief_soft = SOFTNESS; \
	float relief_open = mix(RELIEF_SKY_LEAST, 1.0, relief_sky(LO, HI)); \
	relief_cavity = max(relief_bounce(relief_open, ALBEDO), vec3(0.05)); \
	ALBEDO *= relief_cavity; SPECULAR *= relief_open; AO = 1.0; }

// Share of the light that passes the relief, joined with the shadow map without counting twice.
float relief_attenuation(vec3 light, float attenuation, bool directional, float least,
		vec4 lo, vec4 hi, vec3 tx, vec3 ty, vec3 n, float softness) {
	float v = relief_sun(lo, hi, relief_to_texture(light, tx, ty, n), softness);
	v = mix(least, 1.0, v);
	return directional ? min(attenuation, v) : attenuation * v;
}

#endif
