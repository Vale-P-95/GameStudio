// PROTOTYPE - NOT FOR PRODUCTION
// Self shadow and occlusion of a relief, from the horizon maps of comune/orizzonte.py.
// Texture space is that of the image: +U to the right, +V down, z out of the surface.
// lo = tangents of the horizon towards k*45 degrees (atan(v, u)), k = 0..3; hi = k 4..7.
// Declare the maps: `uniform sampler2D x : filter_linear_mipmap_anisotropic, repeat_enable;`
// never `source_color`.

#ifndef RELIEF_LIGHT_INC
#define RELIEF_LIGHT_INC

// Half width of the sun edge (radians) that suits our soft drawing; the real sun is 0.00465.
const float RELIEF_SOFT = 0.03;

// Tangents of the horizon in the eight directions. dx, dy = derivatives of uv BEFORE any jump.
void relief_horizon(sampler2D or0, sampler2D or1, vec2 uv, vec2 dx, vec2 dy, out vec4 lo, out vec4 hi) {
	lo = textureGrad(or0, uv, dx, dy);
	hi = textureGrad(or1, uv, dx, dy);
	lo *= lo * 2.0;
	hi *= hi * 2.0;
}

// The same tangents for a relief drawn `k` times as deep as the measured one (fade, exaggeration).
void relief_scale(inout vec4 lo, inout vec4 hi, float k) {
	lo *= k;
	hi *= k;
}

// The same tangents for a point that sits at height `now` (0..1) where the map says `map`: a coarse
// mesh, a filled joint, moss or snow. The occluder is taken to reach height 1.
void relief_raise(inout vec4 lo, inout vec4 hi, float map, float now) {
	float k = clamp((1.0 - now) / max(1.0 - map, 0.02), 0.0, 2.0);
	lo *= k;
	hi *= k;
}

// Tangent of the horizon towards `dir` (texture plane, any length).
float relief_tangent(vec4 lo, vec4 hi, vec2 dir) {
	float a = fract(atan(dir.y, dir.x) / TAU + 1.0) * 8.0;
	int k = int(a) & 7;
	int n = (k + 1) & 7;
	float t0 = k < 4 ? lo[k] : hi[k - 4];
	float t1 = n < 4 ? lo[n] : hi[n - 4];
	return mix(t0, t1, fract(a));
}

// Share of the sun (0..1) over the horizon. `light_ts` points TOWARDS the light, unit length.
// `softness` = half width of the edge in radians: RELIEF_SOFT, or relief_softness() for far views.
float relief_sun(vec4 lo, vec4 hi, vec3 light_ts, float softness) {
	float flat_len = max(length(light_ts.xy), 1e-4);
	float t = relief_tangent(lo, hi, light_ts.xy / flat_len);
	// Angle between the light and the horizon, without atan: sine of the difference.
	float d = (light_ts.z - t * flat_len) * inversesqrt(1.0 + t * t);
	return smoothstep(-softness, softness, d);
}

// Open sky (0..1) with a cosine weight: 1 on a ridge, small in a deep joint.
float relief_sky(vec4 lo, vec4 hi) {
	return dot(1.0 / (1.0 + lo * lo) + 1.0 / (1.0 + hi * hi), vec4(0.125));
}

// Occlusion with the light that bounces inside the hollow (Jimenez 2016): dark but tinted.
vec3 relief_bounce(float sky, vec3 albedo) {
	vec3 a = 2.0404 * albedo - 0.3324;
	vec3 b = 4.7951 * albedo - 0.6417;
	vec3 c = 2.7552 * albedo + 0.6903;
	return clamp(max(vec3(sky), ((sky * a - b) * sky + c) * sky), 0.0, 1.0);
}

// Edge of the shadow for the mip in use: far away one texel holds light and shadow together, the
// more so the rougher the relief. Fitted on the 14 materials (luce/verifica.py). lo, hi as read.
float relief_softness(sampler2D or0, vec4 lo, vec4 hi, vec2 dx, vec2 dy, float near_softness) {
	vec2 size = vec2(textureSize(or0, 0));
	vec2 x = dx * size;
	vec2 y = dy * size;
	float lod = max(0.5 * log2(max(min(dot(x, x), dot(y, y)), 1e-8)), 0.0);
	return near_softness + 0.1625 * min(lod, 8.0) * sqrt(dot(lo + hi, vec4(0.125)));
}

// Light in texture space from the frame of the surface. `tx`, `ty` = view space directions of +U
// and +V of the image, `n` = MACRO normal (never the one of the normal map).
vec3 relief_to_texture(vec3 light, vec3 tx, vec3 ty, vec3 n) {
	return normalize(vec3(dot(light, tx), dot(light, ty), dot(light, n)));
}

// Directions of +U and +V for any mapping (turned, mirrored, triplanar), from screen derivatives.
void relief_frame(vec3 vertex, vec2 uv, vec3 n, out vec3 tx, out vec3 ty) {
	vec3 px = dFdx(vertex);
	vec3 py = dFdy(vertex);
	px -= n * dot(px, n);
	py -= n * dot(py, n);
	vec2 ux = dFdx(uv);
	vec2 uy = dFdy(uv);
	float s = sign(ux.x * uy.y - ux.y * uy.x);
	tx = normalize((px * uy.y - py * ux.y) * s + n * 1e-12);
	ty = normalize((py * ux.x - px * uy.x) * s + n * 1e-12);
}

#endif
