#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// More things than room: the count goes back to what was really written. Also turns the squares
// found into work for the second pass.

layout(local_size_x = 32) in;
layout(set = 0, binding = 0, std430) restrict buffer Counts { uint v[]; } counts;
layout(set = 0, binding = 1, std430) restrict readonly buffer Rooms { uint v[]; } rooms;
layout(push_constant, std430) uniform Push { uint many; uint pad0; uint pad1; uint pad2; } push;

void main() {
	uint i = gl_GlobalInvocationID.x;
	if (i < push.many) {
		counts.v[i] = min(counts.v[i], rooms.v[i]);
	}
}
