#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Where loose things end up. Run once when a piece of land loads, never while playing.
// Leaves and grit are two masses on a grid. Between two neighbours flows
//     F = rate * mass(upwind) * (potential_a - potential_b)
// and potential = height above the surroundings + the pile already there + feet on the path
// - wind. F is the same seen from both sides, so mass is conserved exactly; nothing flows into
// walls and trunks. What it settles to: hollows and foot of walls full, crests and paths swept.
// step 0: local height + starting masses; step 1: one round of flow; step 2: packs the result.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D height_map;
layout(set = 0, binding = 1) uniform sampler2D mask_map; // path, grass, canopy, free distance
layout(rgba32f, set = 0, binding = 2) uniform restrict readonly image2D before;
layout(rgba32f, set = 0, binding = 3) uniform restrict writeonly image2D after;
layout(rgba8, set = 0, binding = 4) uniform restrict writeonly image2D result;
layout(push_constant, std430) uniform Push {
	int step;
	int side;
	float texel;
	float rate;
	vec4 leaf; // weight of height, of the pile, of feet, unused
	vec4 grit;
	vec4 wind; // xy: drift of leaves; zw: world place of texel 0, in texels
} push;

ivec2 inside(ivec2 at) { return clamp(at, ivec2(0), ivec2(push.side - 1)); }
float height(ivec2 at) { return texelFetch(height_map, inside(at), 0).r; }

// Noise of the world, not of the window: whole numbers in, so it is the same wherever the window lies.
float dice(ivec2 i) {
	uvec3 v = uvec3(ivec3(i, 57)) * 1664525u + 1013904223u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	v ^= v >> 16u;
	v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
	return float(v.z >> 8u) / 16777216.0;
}
float noise(vec2 p) {
	ivec2 i = ivec2(floor(p));
	vec2 f = p - vec2(i);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + ivec2(1, 0)), f.x), mix(dice(i + ivec2(0, 1)), dice(i + 1), f.x), f.y);
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (at.x >= push.side || at.y >= push.side) {
		return;
	}
	vec4 mask = texelFetch(mask_map, at, 0);
	if (push.step == 0) {
		// Height above the mean of the 1.5 m around: litter does not travel down whole hills.
		float sum = 0.0;
		float total = 0.0;
		for (int y = -6; y <= 6; y++) {
			for (int x = -6; x <= 6; x++) {
				float w = exp(-float(x * x + y * y) / 18.0);
				sum += w * height(at + ivec2(x, y) * 2);
				total += w;
			}
		}
		float free = step(0.02, mask.a);
		vec2 place = (vec2(at) + push.wind.zw) * push.texel;
		float leaves = 0.10 + mask.b * 1.0 * (0.55 + 0.9 * noise(place * 0.9));
		float grit = 0.16 + mask.r * 0.85 + (1.0 - mask.g) * 0.25 * noise(place * 0.7 + 40.0);
		imageStore(after, at, vec4(leaves * free, grit * free, height(at) - sum / total, free));
		return;
	}
	vec4 here = imageLoad(before, at);
	if (push.step == 2) {
		// Two scales: the dips of the land and the ruts of a path (0.4 m around).
		float around = 0.0;
		float weight = 0.0;
		int reach = clamp(int(ceil(0.5 / push.texel)), 1, 6);
		for (int y = -reach; y <= reach; y++) {
			for (int x = -reach; x <= reach; x++) {
				float far = length(vec2(x, y)) * push.texel;
				float w = exp(-far * far / 0.09);
				around += w * height(at + ivec2(x, y));
				weight += w;
			}
		}
		float fine = height(at) - around / weight;
		float hollow = clamp(0.5 - here.z * 2.5 - fine * 14.0, 0.0, 1.0);
		float damp = clamp(hollow * 0.7 + mask.b * 0.5 - mask.r * 0.4, 0.0, 1.0);
		imageStore(result, at, vec4(here.xy * 0.5, hollow, damp));
		return;
	}
	vec2 mass = here.xy;
	const ivec2 WAYS[4] = ivec2[](ivec2(1, 0), ivec2(-1, 0), ivec2(0, 1), ivec2(0, -1));
	for (int i = 0; i < 4; i++) {
		ivec2 there = at + WAYS[i];
		if (there != inside(there)) {
			continue;
		}
		vec4 other = imageLoad(before, there);
		if (here.w * other.w == 0.0) {
			continue;
		}
		float feet = texelFetch(mask_map, there, 0).r;
		vec2 drop = vec2(
				push.leaf.x * (here.z - other.z) + push.leaf.y * (here.x - other.x) + push.leaf.z * (mask.r - feet)
						+ dot(push.wind.xy, vec2(WAYS[i])),
				push.grit.x * (here.z - other.z) + push.grit.y * (here.y - other.y) + push.grit.z * (mask.r - feet));
		// At most a quarter of the giver leaves by each side: mass never goes below zero.
		drop = clamp(drop * push.rate, vec2(-0.24), vec2(0.24));
		mass -= mix(other.xy, here.xy, step(0.0, drop)) * drop;
	}
	imageStore(after, at, vec4(mass, here.zw));
}
