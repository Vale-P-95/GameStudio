#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// Where the Hollow Plains pile things up, once for a window of land. Wheels and rain push stones
// to the two edges of a road and leave a comb of them between the tracks; stones and walls stop what
// slides against them; leaves drift to the foot of trunks. Everything depends on the place in the
// world and on distances measured in metres, so two windows agree where they overlap.
// Out: r height of the stones (1 = HEAP metres), g how stony, b dead stalks, a height of the leaves.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D mask_map;
layout(set = 0, binding = 1) uniform sampler2D litter_map;
layout(set = 0, binding = 2) uniform sampler2D road; // metres inside the edge (- outside), half width here
layout(set = 0, binding = 3) uniform sampler2D colour; // alpha under 0.5: slabs
layout(rgba8, set = 0, binding = 4) uniform restrict writeonly image2D heaps;
layout(push_constant, std430) uniform Push {
	vec2 corner; // metres
	float texel;
	float free_metres;
} push;

float dice(ivec2 i, int salt) {
	uvec3 v = uvec3(ivec3(i, salt)) * 1664525u + 1013904223u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	v ^= v >> 16u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	return float(v.z >> 8u) / 16777216.0;
}
float noise(vec2 p, int salt) {
	ivec2 i = ivec2(floor(p));
	vec2 f = p - vec2(i);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i, salt), dice(i + ivec2(1, 0), salt), f.x),
			mix(dice(i + ivec2(0, 1), salt), dice(i + 1, salt), f.x), f.y);
}
float hill(float x, float wide) { return exp(-x * x / (wide * wide)); }

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, imageSize(heaps)))) {
		return;
	}
	vec2 p = push.corner + vec2(at) * push.texel;
	vec4 mask = texelFetch(mask_map, at, 0);
	vec4 litter = texelFetch(litter_map, at, 0);
	vec2 way = texelFetch(road, at, 0).rg;
	vec2 uv = (vec2(at) + 0.5) / vec2(imageSize(heaps));
	bool slab = textureLod(colour, uv, 0.0).a < 0.5;
	float free = mask.a * push.free_metres;
	float inside = way.x;
	float half_width = way.y;
	float road_here = smoothstep(-0.9, 0.0, inside);

	float slow = noise(p * 0.23, 21);
	float bends = (noise(p * 0.42, 22) - 0.5) * 0.9;
	float lumps = noise(p * 1.5, 23) * 0.6 + noise(p * 3.7, 24) * 0.4;

	// The two edges: a drift that swells and thins, three to eight metres long.
	float long_edge = smoothstep(0.22, 0.42, slow);
	float edge = hill(inside - 0.50 + bends, 0.78) * long_edge;
	// Tongues that run from it towards the tracks.
	float tongue = smoothstep(0.52, 0.72, noise(p * 0.8, 25) * 0.6 + noise(p * 2.1, 26) * 0.4)
			* hill(inside - 0.75, 0.75) * step(0.0, inside);
	// The comb between the tracks, only where the road is wide enough to have two.
	float comb = hill(half_width - inside + bends * 0.5, 0.52) * smoothstep(1.3, 1.9, half_width)
			* smoothstep(0.34, 0.52, noise(p * 0.30, 27));
	// What stands stops what slides: a collar, thicker on the road.
	float collar = hill(max(free - 0.05, 0.0), 0.28)
			* mix(0.30, mix(0.62, 1.0, hill(half_width - inside, 1.1)), road_here) * smoothstep(0.30, 0.55, noise(p * 0.9, 28));
	float bed = max(max(edge, comb * 0.95), max(collar * 0.8, tongue * 0.55));
	bed *= mix(0.62, 1.20, smoothstep(0.25, 0.65, lumps));
	bed *= mix(0.55, 1.0, 1.0 - mask.b);
	float solid = smoothstep(0.0, 0.07, free);
	float height = smoothstep(0.40, 0.95, bed) * mix(0.55, 1.1, lumps) * solid;

	// Dead stalks: just outside the edge, in clumps, and around what stands in the grass.
	float clump = smoothstep(0.42, 0.56, noise(p * 0.75, 29) * 0.65 + noise(p * 2.3, 30) * 0.35);
	float stalks = max(hill(inside + 0.05, 0.50) * clump, hill(free, 0.35) * 0.5 * clump * (1.0 - road_here));
	stalks *= 1.0 - mask.b * 0.7;

	// Leaves against the foot of trunks and walls, and in the hollows between the roots.
	float drift = hill(max(free - 0.03, 0.0), 0.42) * mix(0.5, 1.0, noise(p * 1.1, 31));
	float hollow = smoothstep(0.52, 0.75, litter.b);
	float leaves = mask.b * max(drift, 0.45 * hollow * smoothstep(0.45, 0.65, noise(p * 0.7, 32)) * smoothstep(0.6, 1.4, litter.r * 2.0));
	// Among the grass they sink out of sight, but for those that lean on something.
	leaves *= solid * mix(1.0, 0.45, mask.g * smoothstep(0.25, 0.9, free));

	vec4 result = vec4(height, bed, stalks, leaves);
	imageStore(heaps, at, slab ? vec4(0.0) : clamp(result, 0.0, 1.0));
}
