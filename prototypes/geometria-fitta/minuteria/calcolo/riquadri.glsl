#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// First pass: which squares of 8x8 cells of a kind can be seen. One invocation a square; the
// survivors go in a list and become the work of the second pass (indirect dispatch).

#include "comune.glslinc"

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 1, binding = 0, std430) restrict writeonly buffer Squares { ivec2 v[]; } squares;
layout(set = 1, binding = 1, std430) restrict buffer Works { uint v[]; } works;
layout(push_constant, std430) uniform Push {
	ivec2 first;
	int side;
	int kind;
	int start;
	int room;
	int pad0;
	int pad1;
} push;

// Room above the ground for heaps and shadows, over the size of the thing itself (m).
const float ROOM = 0.18;

void main() {
	ivec2 id = ivec2(gl_GlobalInvocationID.xy);
	if (id.x >= push.side || id.y >= push.side) {
		return;
	}
	Kind kind = frame.kinds[push.kind];
	ivec2 square = push.first + id;
	float TALL = kind.grid.z * (kind.look.x >= 3.0 ? 1.0 : 0.5) + ROOM;
	float wide = kind.grid.x * 8.0;
	vec2 low = vec2(square) * wide;
	vec2 mid = low + wide * 0.5;
	float bottom = 1e9;
	float top = -1e9;
	for (int i = 0; i < 9; i++) {
		float h = ground(low + vec2(i % 3, i / 3) * 0.5 * wide);
		bottom = min(bottom, h);
		top = max(top, h);
	}
	vec3 middle = vec3(mid.x, (bottom + top) * 0.5 + TALL * 0.4, mid.y);
	// Things pushed aside by a big stone may leave their cell: a margin.
	float radius = length(vec3(wide * 0.5, (top - bottom) * 0.6 + TALL * 0.5, wide * 0.5)) + 0.3;
	if (distance(middle, frame.eye.xyz) - radius > kind.look.w || outside(middle, radius)) {
		return;
	}
	if (frame.state.y == 0.0 && hidden(middle, radius)) {
		return;
	}
	uint place = atomicAdd(works.v[push.kind * 4], 1u);
	if (place < uint(push.room)) {
		squares.v[push.start + int(place)] = square;
	}
}
