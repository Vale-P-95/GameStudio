#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// The nearest depth (1 near, 0 far) of each tile of 32x32 pixels of the last frame, read from the
// first halving of the depth pyramid. While the eye moves, what stands at the depth d slides on
// the screen by (metres moved / d): only the nearest thing of a tile tells how far its edge may go.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D far_depth;
layout(r32f, set = 0, binding = 1) uniform restrict writeonly image2D tiles;
layout(push_constant, std430) uniform Push { ivec2 size; int level; int pad; } push;

void main() {
	ivec2 tile = ivec2(gl_GlobalInvocationID.xy);
	ivec2 first = tile * 16;
	if (any(greaterThanEqual(first, push.size))) {
		return;
	}
	float nearest = 0.0;
	for (int y = 0; y < 16; y++) {
		for (int x = 0; x < 16; x++) {
			nearest = max(nearest, texelFetch(far_depth, min(first + ivec2(x, y), push.size - 1), push.level).r);
		}
	}
	imageStore(tiles, tile, vec4(nearest));
}
