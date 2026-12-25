// PROTOTYPE - NOT FOR PRODUCTION
// Light that enters the skin, spreads and comes out again. No wrap amount, no chosen warm colour:
// the three channels spread by the lengths measured on real skin and the red edge follows.
//
// Measured (Jensen 2001, skin1): sigma_s' = (0.74, 0.88, 1.01), sigma_a = (0.032, 0.17, 0.48) per mm.
// Diffuse mean free path 1 / sqrt(3 sa (sa + ss')) = (3.67, 1.37, 0.68) mm; Burley's d is a 3.5th.
//
// Per vertex, baked by SkinBake into CUSTOM0 (four bytes, tangent space):
//   xy  where the light of the far side comes in, z  flesh to cross, w  how much the surface bends.
group_uniforms flesh;
// Burley's d of each channel, in millimetres.
uniform vec3 flesh_length = vec3(1.05, 0.39, 0.195);
// The figure is drawn, not filmed: how many times further than in real skin the light travels.
uniform float flesh_scale : hint_range(0.0, 8.0) = 1.8;
// Width in millimetres of the soft edge that the shadow map draws near the camera.
uniform float shadow_edge : hint_range(0.0, 40.0) = 12.0;
// 0: closed fit of the sphere (default). 1: spherical Gaussians, only for comparison.
uniform int flesh_model = 0;
group_uniforms;

// Toward the sun (or the moon) in world space, written by the day and night cycle.
global uniform vec4 sun_glint;

// The depth byte covers this many red lengths; the bend byte this curvature (1/mm).
const float FLESH_DEPTH = 12.0;
const float FLESH_BEND = 0.4;

varying vec3 v_far;
varying vec2 v_flesh;

// Where the light of the far side comes in, in view space. After skinning, NORMAL and TANGENT
// already follow the bones.
vec3 flesh_far(vec2 packed, mat4 modelview, vec3 normal, vec3 tangent, vec3 binormal) {
	vec2 aside = packed * 2.0 - 1.0;
	float inward = sqrt(max(1.0 - dot(aside, aside), 0.0));
	return mat3(modelview) * (tangent * aside.x + binormal * aside.y - normal * inward);
}

// Light diffused over a body that bends with curvature `bend` (1/mm), for a cosine `facing`.
// The odd half of the clamped cosine is a pure first harmonic: diffusion multiplies it by
// 1 - q exactly. The even half becomes a hyperbola whose mean stays 1/4, so no energy is made.
vec3 flesh_diffusion(float facing, vec3 a) {
	vec3 a2 = a * a;
	vec3 q = 7.0 * a2 / (1.0 + 13.656 * a2);
	vec3 slope = 0.25 - q / (1.870 + 2.077 * q);
	return 0.5 * facing * (1.0 - q) + sqrt(0.07928 * q + slope * facing * facing);
}

// The same with a spherical Gaussian per channel (Pettineo) and Hill's fit of its irradiance. The
// sharpness is the one with the same first harmonic. Kept to compare.
vec3 flesh_diffusion_sg(float facing, vec3 a) {
	vec3 a2 = a * a;
	vec3 sharp = min((1.0 + 13.656 * a2) / max(7.0 * a2, vec3(1e-5)), vec3(2000.0));
	vec3 one = exp(-sharp);
	vec3 two = one * one;
	vec3 inv = 1.0 / sharp;
	vec3 scale = 1.0 + 2.0 * two - inv;
	vec3 bias = (one - two) * inv - two;
	vec3 x = sqrt(max(1.0 - scale, vec3(1e-8)));
	float x0 = 0.36 * facing;
	vec3 x1 = x / 1.44;
	vec3 n = x0 + x1;
	vec3 y = mix(vec3(clamp(facing, 0.0, 1.0)), n * n / x, vec3(lessThanEqual(vec3(abs(x0)), x1)));
	return scale * y + bias;
}

// Fraction of the light on the far side that crosses the flesh (Burley, integrated over the far
// face). `share` is the depth byte, `span` the millimetres it covers: its last quarter fades to
// nothing, so that a thick part is dark. The engine multiplies by the paint.
vec3 flesh_through(float share, float span, vec3 length_mm) {
	vec3 e = exp(-share * span / (3.0 * length_mm));
	return 0.25 * (e * e * e + 3.0 * e) * clamp(4.0 - 4.0 * share, 0.0, 1.0);
}

// The edge of a cast shadow: red walks under the skin into the shade, blue stops at the edge. The
// soft edge of the shadow map is as wide as the red one; the others take their part of it. Where the
// light grazes, that edge is stretched over the skin while the walk in the flesh is not: less red.
vec3 flesh_shadow(float lit, float facing) {
	// Widths from 10% to 90% of a straight edge blurred by Burley's profile are about 5 d.
	vec3 wide = 5.0 * flesh_length * flesh_scale;
	float map_edge = shadow_edge / clamp(facing, 0.1, 1.0);
	float soft = map_edge * map_edge * 0.1;
	vec3 share = sqrt((soft + wide * wide) / (soft + wide.r * wide.r));
	return max(1.0 - (1.0 - lit) / share, vec3(0.0));
}

// Where to look up the shadow: a point in the shade of its own thin ear is lit from the far side, so
// the look-up steps out toward the sun. What lies nearer than the step is already in the bake.
vec3 flesh_shadow_point(vec3 vertex, vec3 normal, mat4 view_matrix) {
	vec3 to_sun = mat3(view_matrix) * sun_glint.xyz;
	float away = smoothstep(0.25, -0.15, dot(normal, to_sun));
	float thin = smoothstep(0.98, 0.7, v_flesh.x);
	return vertex + to_sun * away * mix(0.004 * flesh_scale, 0.06, thin);
}
