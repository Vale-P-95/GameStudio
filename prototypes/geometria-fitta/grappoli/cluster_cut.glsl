#[compute]
#version 450

// Picks, for every placed copy of an asset, which clusters of its hierarchy to draw.
// Stage 0 walks the tree of groups one level a dispatch, from a queue to the next. Stage 1 judges
// the clusters it leaves and writes one MultiMesh instance each.
//
// A group is "too coarse to stop" when replacing it would show an error above the threshold. A
// cluster is drawn when its own group is, and the finer group it stands for is not. Both sides of
// that border read the same sphere, copied bit by bit, through the same function: never a hole,
// never two layers.

layout(local_size_x = 64) in;

struct Node {
	vec4 sphere;
	float error;
	uint first;
	uint count; // high bit: `first` is a cluster
	uint spare;
};
struct Cluster {
	vec4 cull;
	vec4 finer;
	float finer_error;
	uint cone;
	uint vertex_level;
	uint triangle_count;
};
struct Placed {
	vec4 rows[3];
	vec4 scale; // x: uniform scale
};

layout(set = 0, binding = 0, std430) restrict readonly buffer Nodes { Node nodes[]; };
layout(set = 0, binding = 1, std430) restrict readonly buffer Clusters { Cluster clusters[]; };
layout(set = 0, binding = 2, std430) restrict readonly buffer Copies { Placed copies[]; };

layout(set = 1, binding = 0, std140) uniform Look {
	mat4 last_view; // world to the screen of the frame before
	vec4 planes[6]; // outwards normal, distance
	vec4 eye; // w: pixels of a metre at a metre, over the threshold
	vec4 depth_size; // pixels of the depth map, its levels, 0 = do not look at it
	vec4 slack; // x: metres the eye moved since the depth map, y: pixels of a metre at a metre
	vec4 rules; // x: farthest distance, 0 = any; y: 1 = only the frame; z: 1 = drop what faces away
	uvec4 rooms; // places in: node queue, cluster queue, drawn list
	vec4 cut_eye; // where the detail is judged from: the eye, but for tests
} look;
layout(set = 1, binding = 1) uniform sampler2D far_depth;
layout(set = 1, binding = 2, std430) restrict writeonly buffer Drawn { float drawn[]; };
layout(set = 1, binding = 3, std430) restrict buffer Command { uint command[]; };
layout(set = 1, binding = 4, std430) restrict buffer Tally {
	uint nodes_seen;
	uint clusters_seen;
	uint out_of_frame;
	uint facing_away;
	uint hidden;
	uint triangles;
	uint no_room; // more than 0: something is missing on screen
	uint asked; // clusters that wanted to be drawn
} tally;

layout(set = 2, binding = 0, std430) restrict readonly buffer From { uint from_count; uint from_pad; uvec2 from_items[]; };
layout(set = 2, binding = 1, std430) restrict buffer To { uint to_count; uint to_pad; uvec2 to_items[]; };
layout(set = 2, binding = 2, std430) restrict buffer ToArgs { uint to_groups[]; };
layout(set = 2, binding = 3, std430) restrict buffer Leaves { uint leaf_count; uint leaf_pad; uvec2 leaf_items[]; };
layout(set = 2, binding = 4, std430) restrict buffer LeafArgs { uint leaf_groups[]; };

layout(push_constant, std430) uniform Push { uint stage; uint pad0; uint pad1; uint pad2; } push;

const uint WORKERS = 64u;
const uint LEAF = 0x80000000u;
const float NEAR = 0.05;
// Nothing solid stands closer than this to the eye (m).
const float NEAREST = 0.5;

vec4 to_world(uint copy, vec4 sphere) {
	precise vec4 world;
	world.x = dot(copies[copy].rows[0], vec4(sphere.xyz, 1.0));
	world.y = dot(copies[copy].rows[1], vec4(sphere.xyz, 1.0));
	world.z = dot(copies[copy].rows[2], vec4(sphere.xyz, 1.0));
	world.w = sphere.w * copies[copy].scale.x;
	return world;
}

// True when an error this wide, anywhere in the sphere, could show.
bool shows(uint copy, vec4 sphere, float error) {
	precise vec4 world = to_world(copy, sphere);
	precise float gap = max(distance(world.xyz, look.cut_eye.xyz) - world.w, NEAR);
	precise float seen = error * copies[copy].scale.x * look.eye.w;
	return seen > gap;
}

bool outside(vec4 world) {
	if (look.rules.x > 0.0 && distance(world.xyz, look.eye.xyz) - world.w > look.rules.x) {
		return true;
	}
	if (look.rules.y == 0.0) {
		return false;
	}
	for (int i = 0; i < 6; i++) {
		if (dot(look.planes[i].xyz, world.xyz) - look.planes[i].w > world.w) {
			return true;
		}
	}
	return false;
}

// As in the instance sieve of the game: wholly behind what the last frame showed.
bool behind(vec4 world) {
	if (look.depth_size.w == 0.0) {
		return false;
	}
	vec2 low = vec2(2.0);
	vec2 high = vec2(-2.0);
	float nearest = 0.0;
	for (int i = 0; i < 8; i++) {
		vec3 way = vec3(i & 1, (i >> 1) & 1, (i >> 2) & 1) * 2.0 - 1.0;
		vec4 clip = look.last_view * vec4(world.xyz + way * world.w, 1.0);
		if (clip.w < 0.1) {
			return false;
		}
		vec3 at = clip.xyz / clip.w;
		low = min(low, at.xy);
		high = max(high, at.xy);
		nearest = max(nearest, at.z);
	}
	if (any(lessThan(low, vec2(-1.0))) || any(greaterThan(high, vec2(1.0)))) {
		return false;
	}
	vec2 size = look.depth_size.xy;
	float grow = 1.0 + look.slack.x / NEAREST * look.slack.y;
	vec2 from = clamp((low * 0.5 + 0.5) * size - grow, vec2(0.0), size - 1.0);
	vec2 to = clamp((high * 0.5 + 0.5) * size + grow, vec2(0.0), size - 1.0);
	vec2 span = to - from;
	int level = clamp(int(ceil(log2(max(max(span.x, span.y), 1.0)))), 0, int(look.depth_size.z) - 1);
	ivec2 edge = (ivec2(size) + (1 << level) - 1) / (1 << level) - 1;
	ivec2 a = min(ivec2(from) >> level, edge);
	ivec2 b = min(ivec2(to) >> level, edge);
	float farthest = min(
			min(texelFetch(far_depth, a, level).r, texelFetch(far_depth, b, level).r),
			min(texelFetch(far_depth, ivec2(a.x, b.y), level).r, texelFetch(far_depth, ivec2(b.x, a.y), level).r));
	return nearest < farthest;
}

bool faces_away(uint copy, vec4 world, uint cone) {
	if (look.rules.z == 0.0) {
		return false;
	}
	// The low three bytes are the axis, the high one the cutoff; 127 never passes.
	ivec4 parts = ivec4(int(cone << 24) >> 24, int(cone << 16) >> 24, int(cone << 8) >> 24, int(cone) >> 24);
	if (parts.w >= 127) {
		return false;
	}
	vec3 axis = vec3(parts.xyz) / 127.0;
	axis = vec3(dot(copies[copy].rows[0].xyz, axis), dot(copies[copy].rows[1].xyz, axis),
			dot(copies[copy].rows[2].xyz, axis)) / copies[copy].scale.x;
	vec3 way = world.xyz - look.eye.xyz;
	return dot(way, axis) >= float(parts.w) / 127.0 * length(way) + world.w;
}

void walk() {
	uvec2 item = from_items[gl_GlobalInvocationID.x];
	Node node = nodes[item.y];
	atomicAdd(tally.nodes_seen, 1u);
	if (!shows(item.x, node.sphere, node.error)) {
		return;
	}
	vec4 world = to_world(item.x, node.sphere);
	if (outside(world)) {
		atomicAdd(tally.out_of_frame, 1u);
		return;
	}
	if (behind(world)) {
		atomicAdd(tally.hidden, 1u);
		return;
	}
	uint count = node.count & ~LEAF;
	if ((node.count & LEAF) != 0u) {
		uint at = atomicAdd(leaf_count, count);
		if (at + count > look.rooms.y) {
			atomicAdd(tally.no_room, count);
			return;
		}
		atomicMax(leaf_groups[0], (at + count + WORKERS - 1u) / WORKERS);
		for (uint i = 0u; i < count; i++) {
			leaf_items[at + i] = uvec2(item.x, node.first + i);
		}
	} else {
		uint at = atomicAdd(to_count, count);
		if (at + count > look.rooms.x) {
			atomicAdd(tally.no_room, count);
			return;
		}
		atomicMax(to_groups[0], (at + count + WORKERS - 1u) / WORKERS);
		for (uint i = 0u; i < count; i++) {
			to_items[at + i] = uvec2(item.x, node.first + i);
		}
	}
}

void judge() {
	uvec2 item = from_items[gl_GlobalInvocationID.x];
	Cluster cluster = clusters[item.y];
	atomicAdd(tally.clusters_seen, 1u);
	if (cluster.finer_error > 0.0 && shows(item.x, cluster.finer, cluster.finer_error)) {
		return;
	}
	vec4 world = to_world(item.x, cluster.cull);
	if (outside(world)) {
		atomicAdd(tally.out_of_frame, 1u);
		return;
	}
	if (faces_away(item.x, world, cluster.cone)) {
		atomicAdd(tally.facing_away, 1u);
		return;
	}
	if (behind(world)) {
		atomicAdd(tally.hidden, 1u);
		return;
	}
	uint place = atomicAdd(tally.asked, 1u);
	if (place >= look.rooms.z) {
		atomicAdd(tally.no_room, 1u);
		return;
	}
	atomicMax(command[1], place + 1u);
	uint count = (cluster.triangle_count >> 24) + 1u;
	atomicAdd(tally.triangles, count);
	uint at = place * 16u;
	for (uint row = 0u; row < 3u; row++) {
		for (uint i = 0u; i < 4u; i++) {
			drawn[at + row * 4u + i] = copies[item.x].rows[row][i];
		}
	}
	// Whole numbers below 2^24: a float holds them exactly.
	drawn[at + 12u] = float(cluster.vertex_level & 0xffffffu);
	drawn[at + 13u] = float(cluster.triangle_count & 0xffffffu);
	drawn[at + 14u] = float(count);
	drawn[at + 15u] = float(cluster.vertex_level >> 24);
}

void main() {
	if (gl_GlobalInvocationID.x >= from_count) {
		return;
	}
	if (push.stage == 0u) {
		walk();
	} else {
		judge();
	}
}
