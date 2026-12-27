#[compute]
#version 450
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D depth_tex;
layout(set = 0, binding = 1, std430) restrict writeonly buffer Out { float value[]; } grabbed;
layout(push_constant, std430) uniform Push { ivec2 size; ivec2 pad; } push;
void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, push.size))) {
		return;
	}
	grabbed.value[at.y * push.size.x + at.x] = texelFetch(depth_tex, at, 0).r;
}
