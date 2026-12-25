#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Halves a depth map keeping the farthest and the nearest value of every four: 0 is far, so the
// smallest goes in red and the largest in green.
// Sides round up, and the last column or row repeats: no texel of the finer map is forgotten.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D finer;
layout(rg32f, set = 0, binding = 1) uniform restrict writeonly image2D coarser;
layout(push_constant, std430) uniform Push { ivec2 finer_size; int first; int pad; } push;

// The depth of the engine has one channel: nearest and farthest are the same.
vec2 fetch(ivec2 at) {
	vec4 d = texelFetch(finer, at, 0);
	return push.first == 1 ? d.rr : d.rg;
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	ivec2 edge = push.finer_size - 1;
	if (any(greaterThan(at * 2, edge))) {
		return;
	}
	ivec2 a = min(at * 2, edge);
	ivec2 b = min(at * 2 + 1, edge);
	vec2 one = fetch(a);
	vec2 two = fetch(b);
	vec2 three = fetch(ivec2(a.x, b.y));
	vec2 four = fetch(ivec2(b.x, a.y));
	imageStore(coarser, at, vec4(
			min(min(one.r, two.r), min(three.r, four.r)),
			max(max(one.g, two.g), max(three.g, four.g)), 0.0, 0.0));
}
