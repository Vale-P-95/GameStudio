#[compute]
#version 450

// One pass over all the instances of a pile (every tree, stone or tuft of one kind in a land).
// Each instance is dropped when it is outside the frame, past its vanishing distance or wholly
// behind what was on screen a frame ago; the others are written in the list of the level of
// detail that their own distance asks (or that of their cell, see `form`), and the drawing
// command of that level counts them.

layout(local_size_x = 64) in;

// 24 floats an instance: three rows of the transform, colour, custom data, number of its cell.
// After the last instance, four rows a cell: low and high corner of its box, the same of the
// block that takes over far away.
layout(set = 0, binding = 0, std430) restrict readonly buffer Things { vec4 row[]; } things;
layout(set = 0, binding = 1, std430) restrict writeonly buffer Out0 { float v[]; } out0;
layout(set = 0, binding = 2, std430) restrict writeonly buffer Out1 { float v[]; } out1;
layout(set = 0, binding = 3, std430) restrict writeonly buffer Out2 { float v[]; } out2;
layout(set = 0, binding = 4, std430) restrict writeonly buffer Out3 { float v[]; } out3;
layout(set = 0, binding = 5, std430) restrict buffer Cmd0 { uint v[]; } cmd0;
layout(set = 0, binding = 6, std430) restrict buffer Cmd1 { uint v[]; } cmd1;
layout(set = 0, binding = 7, std430) restrict buffer Cmd2 { uint v[]; } cmd2;
layout(set = 0, binding = 8, std430) restrict buffer Cmd3 { uint v[]; } cmd3;

layout(set = 1, binding = 0, std140) uniform Look {
	mat4 last_view; // world to the screen of the frame before
	vec4 planes[6]; // outwards normal, distance
	vec4 eye; // w: pixels covered by a metre at a metre, times `detail`
	vec4 depth_size; // pixels of the depth map, its levels, 0 = no depth to look at
	vec4 slack; // x: metres the eye moved since the depth map; y: pixels of a metre at a metre
} look;
layout(set = 1, binding = 1) uniform sampler2D far_depth;

layout(push_constant, std430) uniform Pile {
	vec4 box_low; // of the model; w: instances
	vec4 box_high; // w: distance where an instance is gone, 0 = never
	vec4 edges; // distance data of levels 1, 2, 3; w: levels
	uvec4 parts; // surfaces of each level
	uvec4 form; // x: floats of an instance in the lists, y: 1 colour, z: 1 custom data,
		// w: levels chosen for the whole cell as the engine does, 0 = each instance on its own
} pile;

const uint WORKERS = 64u;
// A leaf or a blade moves with the wind: the box grows by this much (m).
const float SWAY = 0.35;
// Nothing solid stands closer than this to the eye (m).
const float NEAREST = 1.2;

float away(vec3 low, vec3 high) {
	return distance(clamp(look.eye.xyz, low, high), look.eye.xyz);
}

bool behind(vec3 middle, vec3 half_size) {
	if (look.depth_size.w == 0.0) {
		return false;
	}
	vec2 low = vec2(2.0);
	vec2 high = vec2(-2.0);
	float nearest = 0.0;
	for (int i = 0; i < 8; i++) {
		vec3 way = vec3(i & 1, (i >> 1) & 1, (i >> 2) & 1) * 2.0 - 1.0;
		vec4 clip = look.last_view * vec4(middle + way * half_size, 1.0);
		if (clip.w < 0.1) {
			return false;
		}
		vec3 at = clip.xyz / clip.w;
		low = min(low, at.xy);
		high = max(high, at.xy);
		nearest = max(nearest, at.z);
	}
	// What was outside the last frame was not hidden by it.
	if (any(lessThan(low, vec2(-1.0))) || any(greaterThan(high, vec2(1.0)))) {
		return false;
	}
	vec2 size = look.depth_size.xy;
	// The eye has moved: something behind a near thing may peep out by this many pixels.
	float grow = 1.0 + look.slack.x / NEAREST * look.slack.y;
	vec2 from = clamp((low * 0.5 + 0.5) * size - grow, vec2(0.0), size - 1.0);
	vec2 to = clamp((high * 0.5 + 0.5) * size + grow, vec2(0.0), size - 1.0);
	vec2 span = to - from;
	int level = clamp(int(ceil(log2(max(max(span.x, span.y), 1.0)))), 0, int(look.depth_size.z) - 1);
	// Every copy has half the side of the one before, rounded up.
	ivec2 edge = (ivec2(size) + (1 << level) - 1) / (1 << level) - 1;
	ivec2 a = min(ivec2(from) >> level, edge);
	ivec2 b = min(ivec2(to) >> level, edge);
	float farthest = min(
			min(texelFetch(far_depth, a, level).r, texelFetch(far_depth, b, level).r),
			min(texelFetch(far_depth, ivec2(a.x, b.y), level).r, texelFetch(far_depth, ivec2(b.x, a.y), level).r));
	return nearest < farthest;
}

uint claim(uint level) {
	uint place = 0u;
	uint parts = pile.parts[level];
	for (uint i = 0u; i < parts; i++) {
		uint at = i * 5u + 1u;
		uint got;
		if (level == 0u) {
			got = atomicAdd(cmd0.v[at], 1u);
		} else if (level == 1u) {
			got = atomicAdd(cmd1.v[at], 1u);
		} else if (level == 2u) {
			got = atomicAdd(cmd2.v[at], 1u);
		} else {
			got = atomicAdd(cmd3.v[at], 1u);
		}
		if (i == 0u) {
			place = got;
		}
	}
	return place;
}

void put(uint level, uint at, float value) {
	if (level == 0u) {
		out0.v[at] = value;
	} else if (level == 1u) {
		out1.v[at] = value;
	} else if (level == 2u) {
		out2.v[at] = value;
	} else {
		out3.v[at] = value;
	}
}

void main() {
	uint id = gl_GlobalInvocationID.x;
	if (id >= uint(pile.box_low.w)) {
		return;
	}
	vec4 r0 = things.row[id * 6u];
	vec4 r1 = things.row[id * 6u + 1u];
	vec4 r2 = things.row[id * 6u + 2u];
	vec3 foot = vec3(r0.w, r1.w, r2.w);
	if (pile.box_high.w > 0.0 && distance(foot, look.eye.xyz) > pile.box_high.w) {
		return;
	}
	vec3 mid = (pile.box_low.xyz + pile.box_high.xyz) * 0.5;
	vec3 half_box = (pile.box_high.xyz - pile.box_low.xyz) * 0.5;
	vec3 middle = vec3(dot(r0.xyz, mid), dot(r1.xyz, mid), dot(r2.xyz, mid)) + foot;
	vec3 half_size = vec3(dot(abs(r0.xyz), half_box), dot(abs(r1.xyz), half_box), dot(abs(r2.xyz), half_box));
	float gap = length(max(abs(look.eye.xyz - middle) - half_size, vec3(0.0)));
	vec3 grown = half_size + SWAY;
	for (int i = 0; i < 6; i++) {
		vec4 plane = look.planes[i];
		if (dot(plane.xyz, middle) - plane.w > dot(abs(plane.xyz), grown)) {
			return;
		}
	}
	if (behind(middle, grown)) {
		return;
	}
	float size = length(vec3(r0.y, r1.y, r2.y));
	float block_gap = gap;
	float reach = look.eye.w;
	if (pile.form.w > 0u) {
		uint box = uint(pile.box_low.w) * 6u + uint(things.row[id * 6u + 5u].x) * 4u;
		size = 1.0;
		reach = look.slack.y;
		gap = away(things.row[box].xyz, things.row[box + 1u].xyz);
		block_gap = away(things.row[box + 2u].xyz, things.row[box + 3u].xyz);
	}
	uint level = 0u;
	for (uint i = 1u; i < uint(pile.edges.w); i++) {
		if (pile.edges[i - 1u] * size * reach > (i < pile.form.w ? gap : block_gap)) {
			break;
		}
		level = i;
	}
	uint at = claim(level) * pile.form.x;
	for (uint i = 0u; i < 4u; i++) {
		put(level, at + i, r0[i]);
		put(level, at + 4u + i, r1[i]);
		put(level, at + 8u + i, r2[i]);
	}
	at += 12u;
	if (pile.form.y == 1u) {
		vec4 colour = things.row[id * 6u + 3u];
		for (uint i = 0u; i < 4u; i++) {
			put(level, at + i, colour[i]);
		}
		at += 4u;
	}
	if (pile.form.z == 1u) {
		vec4 custom = things.row[id * 6u + 4u];
		for (uint i = 0u; i < 4u; i++) {
			put(level, at + i, custom[i]);
		}
	}
}
