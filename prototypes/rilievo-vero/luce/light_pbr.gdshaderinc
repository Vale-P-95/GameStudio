// PROTOTYPE - NOT FOR PRODUCTION
// light() of the building kit: Burley + GGX as in Godot 4.7, with the shadow of the relief.
// #include it, then end fragment() with RELIEF_SETUP(lo, hi, tx, ty, macro_normal, softness).
#include "light_setup.gdshaderinc"

// F0 of the dielectric for the direct light: 0.16 * SPECULAR * SPECULAR, SPECULAR = 0.5.
const float RELIEF_F0 = 0.04;

void light() {
	float att = relief_attenuation(LIGHT, ATTENUATION, LIGHT_IS_DIRECTIONAL, 0.0,
			relief_lo, relief_hi, relief_tx, relief_ty, relief_n, relief_soft);
	float nl = max(dot(NORMAL, LIGHT), 0.0);
	float nv = max(dot(NORMAL, VIEW), 1e-4);
	vec3 h = normalize(VIEW + LIGHT);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float lh = clamp(dot(LIGHT, h), 0.0, 1.0);

	float fd90 = 2.0 * lh * lh * ROUGHNESS - 0.5;
	float burley = (1.0 + fd90 * pow(1.0 - nv, 5.0)) * (1.0 + fd90 * pow(1.0 - nl, 5.0)) * nl / PI;
	DIFFUSE_LIGHT += LIGHT_COLOR * burley * att * (1.0 - METALLIC) / relief_cavity;

	float a = ROUGHNESS * ROUGHNESS;
	float k = nh * a;
	float d = a / max(1.0 - nh * nh + k * k, 1e-7);
	float ggx = d * d / PI * 0.5 / mix(2.0 * nl * nv, nl + nv, a);
	vec3 f0 = mix(vec3(RELIEF_F0), ALBEDO / relief_cavity, METALLIC);
	vec3 f90 = clamp(vec3(dot(f0, vec3(50.0 * 0.33))), METALLIC, 1.0);
	vec3 fresnel = f0 + (f90 - f0) * pow(1.0 - lh, 5.0);
	SPECULAR_LIGHT += LIGHT_COLOR * fresnel * ggx * nl * att * SPECULAR_AMOUNT;
}
