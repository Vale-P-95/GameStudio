// PROTOTYPE - NOT FOR PRODUCTION
// light() of the painted ground: the three tones of STORYBOOK_LIGHT (terrain_quality.gd) with the
// shadow of the relief. The host shader declares ground_shadow, ground_mid and ground_light.
// End fragment() with RELIEF_SETUP(lo, hi, tx, ty, macro_normal, softness), softness about 0.06.
#include "light_setup.gdshaderinc"

// What is left of the light inside the relief shadow: 0.35 falls to the middle tone, under 0.2 to
// the violet. The main artistic knob.
uniform float relief_floor : hint_range(0.0, 1.0) = 0.25;

void light() {
	float att = relief_attenuation(LIGHT, ATTENUATION, LIGHT_IS_DIRECTIONAL, relief_floor,
			relief_lo, relief_hi, relief_tx, relief_ty, relief_n, relief_soft);
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * att;
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI) / relief_cavity;
}
