#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// One level of a picture from the one before: the mean of four texels.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D finer;
layout(rgba8, set = 0, binding = 1) uniform restrict writeonly image2D coarser;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, imageSize(coarser)))) {
		return;
	}
	ivec2 from = at * 2;
	imageStore(coarser, at, 0.25 * (texelFetch(finer, from, 0) + texelFetch(finer, from + ivec2(1, 0), 0)
			+ texelFetch(finer, from + ivec2(0, 1), 0) + texelFetch(finer, from + 1, 0)));
}
