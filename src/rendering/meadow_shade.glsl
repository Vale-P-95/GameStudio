#[versions]

shape = "#define SHAPE";
light = "#define LIGHT";
even = "#define EVEN";

#[compute]

#version 450

#VERSION_DEFINES

// The shade field of a meadow, in plan around the viewer. One function, tuft_height, decides how
// tall the grass stands; the same heights then stop the sun (Beer-Lambert along its ray).
// `shape` writes the field: grass height (m), its slope along x and z, growth of the blades (1 =
// as the mesh is). `light` marches toward the sun through the field and writes how much of the sun
// is left at four heights over the ground. `even` measures, a few metres around, the mean and the
// spread of the sun on the heads of the grass: the shaders move light from the hollows to the tops
// around that mean instead of taking it away. Texels are tied to the world and wrap around.
layout(local_size_x = 8, local_size_y = 8) in;

#ifndef EVEN
layout(set = 0, binding = 0) uniform sampler2D ground_height; // one texel per metre
#endif
#ifdef SHAPE
layout(set = 0, binding = 1) uniform usampler2D ground_paint; // control map of Terrain3D
layout(set = 0, binding = 2) uniform sampler2D clump_noise;   // the clumps of the grass rings
layout(set = 0, binding = 3) uniform sampler2D patch_noise;   // the noise of ground_patches
layout(set = 0, binding = 4, rgba16f) uniform restrict writeonly image2DArray field_out;
#elif defined(EVEN)
layout(set = 0, binding = 1) uniform sampler2DArray field_in;
layout(set = 0, binding = 2) uniform sampler2DArray light_in;
layout(set = 0, binding = 3, rgba16f) uniform restrict writeonly image2DArray even_out;
#else
layout(set = 0, binding = 1) uniform sampler2DArray field_in;
layout(set = 0, binding = 2, rgba8) uniform restrict writeonly image2DArray light_out;
#endif

layout(push_constant, std430) uniform Params {
	ivec2 first;         // world cell of the corner of the window
	vec2 sun_dir;        // flat direction toward the sun
	float tan_elev;      // tangent of its elevation
	float cell;          // metres per texel
	float density;       // leaf area per cubic metre (1/m)
	float land_half;     // half the side of the land (m)
	float patch_metres;  // of ground_patches
	float bare_strength;
	float wide;          // pitch of the big tufts (m)
	float fine;          // pitch of the small ones (m)
	int layer;
	float swell;         // pitch of the long waves of the meadow (m)
	float low;           // growth of the blades in a hollow and on the top of a tuft
	float high;
} p;

const int SIDE = 512;
const int STEPS = 16;
const vec4 LEVELS = vec4(0.0, 0.25, 0.65, 1.4); // as in meadow_shade.gdshaderinc
const int EVEN_SIDE = 128;
const float FAR_CELL = 0.5;    // MeadowShadeMap.CELLS[1]
const float EVEN_REACH = 11.0; // half side of the square the mean is taken over (m)
const float SOFT = 0.16;       // half-shade of the edge of a tuft (m)
const float PAINT_LIMIT = 0.6; // LandGround.GRASS_PAINT_LIMIT

// Where to read the maps at a point of the world. Past the edge of the near window its texels hold
// the other side of it, so the coarse layer answers there.
vec3 spot(vec2 at) {
	vec2 inside = at - (vec2(p.first) + 1.0) * p.cell;
	float side = float(SIDE) * p.cell;
	if (p.layer == 0 && (any(lessThan(inside, vec2(0.0)))
			|| any(greaterThan(inside, vec2(side - 2.0 * p.cell))))) {
		return vec3(at / (float(SIDE) * FAR_CELL), 1.0);
	}
	return vec3(at / side, p.layer);
}

#ifndef EVEN
float ground_at(vec2 at) {
	return textureLod(ground_height, (at + p.land_half + 0.5) / (2.0 * p.land_half), 0.0).r;
}

vec2 ground_slope(vec2 at) {
	return vec2(ground_at(at + vec2(1, 0)) - ground_at(at - vec2(1, 0)),
		ground_at(at + vec2(0, 1)) - ground_at(at - vec2(0, 1))) * 0.5;
}
#endif

#ifdef SHAPE
float hash1(vec2 q) {
	vec3 a = fract(vec3(q.xyx) * 0.1031);
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

vec2 hash2(vec2 q) { return vec2(hash1(q + 17.0), hash1(q * 1.3 + 71.0)); }

float value_noise(vec2 q) {
	vec2 i = floor(q);
	vec2 f = fract(q);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash1(i), hash1(i + vec2(1, 0)), f.x),
		mix(hash1(i + vec2(0, 1)), hash1(i + vec2(1, 1)), f.x), f.y);
}

// Round heads of grass, each with its own place, width and height, and sharp hollows between.
float tufts(vec2 q) {
	vec2 at = floor(q);
	float best = 0.0;
	for (int i = -1; i <= 1; i++) {
		for (int j = -1; j <= 1; j++) {
			vec2 c = at + vec2(i, j);
			vec2 away = q - c - 0.12 - 0.76 * hash2(c);
			float own = hash1(c + 5.0);
			float reach = mix(0.70, 1.05, hash1(c + 31.0));
			best = max(best, mix(0.5, 1.0, own) * (1.0 - dot(away, away) / (reach * reach)));
		}
	}
	return best;
}

// Growth of the blades at a point of the world: the one shape of the meadow.
float growth(vec2 at) {
	vec2 bend = vec2(value_noise(at * 0.55), value_noise(at * 0.55 + 40.0)) - 0.5;
	float big = tufts((at + bend * p.wide * 0.5) / p.wide);
	// What a texel cannot hold becomes its mean, or the far map would be noise.
	float kept = 1.0 - smoothstep(0.25, 0.55, p.cell / p.fine);
	float small = mix(0.60, tufts((at + bend * 0.5) / p.fine + 90.0), kept);
	// Long waves first: they are what the eye still reads thirty metres away.
	float wave = value_noise((at + bend * p.swell * 0.4) / p.swell + 13.0) * 0.72
		+ value_noise(at / p.swell * 2.3 + 57.0) * 0.28;
	wave = smoothstep(0.22, 0.78, wave);
	float body = wave * 0.52 + (big * 0.82 + small * 0.18) * 0.48;
	return mix(p.low, p.high, smoothstep(0.12, 0.86, body));
}

float wash(vec2 q) {
	vec2 f = fract(q);
	f = f * f * (3.0 - 2.0 * f);
	return textureLod(patch_noise, (floor(q) + f + 0.5) / 256.0, 0.0).r;
}

// Same as in ground_patches.gdshaderinc: the share of bare earth.
float bare_earth(vec2 at) {
	float small = wash(at * 0.16 + 5.0) * 0.6 + wash(at * 0.47) * 0.4;
	vec2 q = at / p.patch_metres;
	vec2 bend = vec2(wash(q * 1.7 + 11.0), wash(q * 1.7 + 47.0)) - 0.5;
	float broad = wash(q + bend * 1.3) * 0.68 + wash(q * 3.1 + bend * 2.0) * 0.32;
	return smoothstep(0.60, 0.72, broad + (small - 0.5) * 0.30) * p.bare_strength;
}

float paint_at(ivec2 c) {
	uint bits = texelFetch(ground_paint, clamp(c, ivec2(0), textureSize(ground_paint, 0) - 1), 0).r;
	if ((bits & 1u) == 1u) return 1.0; // painted by slope: grass
	return 1.0 - smoothstep(0.05, PAINT_LIMIT, float(bits >> 14u & 0xFFu) / 255.0);
}

// How much grass grows here (0-1), as LandGround.grows_grass and the grass shader decide it.
float share(vec2 at) {
	vec2 q = at + p.land_half;
	if (any(lessThan(q, vec2(1.0))) || any(greaterThan(q, vec2(2.0 * p.land_half - 2.0)))) return 0.0;
	ivec2 c = ivec2(floor(q));
	vec2 f = fract(q);
	float paint = mix(mix(paint_at(c), paint_at(c + ivec2(1, 0)), f.x),
		mix(paint_at(c + ivec2(0, 1)), paint_at(c + ivec2(1, 1)), f.x), f.y);
	vec2 slope = ground_slope(at);
	return paint * smoothstep(0.80, 0.93, inversesqrt(1.0 + dot(slope, slope)));
}

// 1 in the open meadow, 0 beside paths, yards and houses: there the blades keep today's height, or
// they would bury fences, barrels and doorsteps.
float openness(vec2 at) {
	float grass = 0.0;
	const int TAPS = 12;
	for (int i = 0; i < TAPS; i++) {
		float turn = float(i) * 2.39996;
		vec2 off = vec2(cos(turn), sin(turn)) * 7.0 * sqrt((float(i) + 0.5) / float(TAPS));
		grass += paint_at(ivec2(floor(at + off + p.land_half)));
	}
	return smoothstep(0.70, 0.97, grass / float(TAPS));
}

float tuft_height(vec2 at, float grown) {
	float clump = textureLod(clump_noise, (at + p.land_half + 0.5) / (2.0 * p.land_half), 0.0).r;
	float grass = share(at);
	float body = mix(0.22, 0.85, clump) * (0.45 + 0.55 * grass) * smoothstep(0.03, 0.30, grass);
	return body * grown * (1.0 - 0.88 * bare_earth(at));
}

void main() {
	ivec2 texel = ivec2(gl_GlobalInvocationID.xy);
	ivec2 cell_at = p.first + ((texel - p.first) & (SIDE - 1));
	vec2 at = (vec2(cell_at) + 0.5) * p.cell;
	float d = max(p.cell, 0.2);
	float open = openness(at);
	float grown = growth(at);
	grown = mix(min(grown, 1.0), grown, open);
	// The slope of the shape alone: the edge of a path must not turn the blades.
	vec2 slope = vec2(growth(at + vec2(d, 0)) - growth(at - vec2(d, 0)),
		growth(at + vec2(0, d)) - growth(at - vec2(0, d))) / (2.0 * d) * mix(0.5, 1.0, open);
	imageStore(field_out, ivec3(texel, p.layer), vec4(tuft_height(at, grown), slope, grown));
}
#elif defined(EVEN)
void main() {
	ivec2 texel = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(texel, ivec2(EVEN_SIDE)))) return;
	const int EACH = SIDE / EVEN_SIDE;
	ivec2 from = p.first / EACH;
	ivec2 cell_at = from + ((texel - from) & (EVEN_SIDE - 1));
	vec2 at = (vec2(cell_at) + 0.5) * p.cell * float(EACH);
	vec3 sum = vec3(0.0);
	const int TAPS = 13;
	for (int i = 0; i < TAPS; i++) {
		for (int j = 0; j < TAPS; j++) {
			vec2 off = (vec2(i, j) / float(TAPS - 1) * 2.0 - 1.0) * EVEN_REACH;
			vec3 uv = spot(at + off);
			float h = textureLod(field_in, uv, 0.0).r;
			vec4 t = textureLod(light_in, uv, 0.0);
			float up = 0.85 * h;
			float left = mix(t.x, t.y, clamp(up / LEVELS.y, 0.0, 1.0));
			left = mix(left, t.z, clamp((up - LEVELS.y) / (LEVELS.z - LEVELS.y), 0.0, 1.0));
			left = mix(left, t.w, clamp((up - LEVELS.z) / (LEVELS.w - LEVELS.z), 0.0, 1.0));
			// Tall grass is what one sees: it counts for its height.
			sum += vec3(1.0, left, left * left) * max(h, 0.02);
		}
	}
	float mean = sum.y / sum.x;
	float spread = sqrt(max(sum.z / sum.x - mean * mean, 0.0));
	imageStore(even_out, ivec3(texel, p.layer), vec4(mean, spread, 0.0, 0.0));
}
#else
void main() {
	ivec2 texel = ivec2(gl_GlobalInvocationID.xy);
	ivec2 cell_at = p.first + ((texel - p.first) & (SIDE - 1));
	vec2 at = (vec2(cell_at) + 0.5) * p.cell;
	float tan_e = max(p.tan_elev - dot(ground_slope(at), p.sun_dir), 0.10);
	float len = LEVELS.w * 0.9 / tan_e;
	float metres = sqrt(1.0 + tan_e * tan_e);
	vec4 tau = vec4(0.0);
	float from = 0.0;
	for (int i = 1; i <= STEPS; i++) {
		// Short steps first: the grass right next to a blade shades it most.
		float to = len * pow(float(i) / float(STEPS), 1.6);
		float s = 0.5 * (from + to);
		float h = textureLod(field_in, spot(at + p.sun_dir * s), 0.0).r;
		vec4 inside = clamp((h - LEVELS - s * tan_e) / SOFT + 0.5, 0.0, 1.0);
		// Low grass is thin grass too: a worn meadow does not lie in the dark.
		tau += inside * smoothstep(0.02, 0.35, h) * (to - from) * metres;
		from = to;
	}
	imageStore(light_out, ivec3(texel, p.layer), exp(-0.5 * p.density * tau));
}
#endif
