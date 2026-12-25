#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Turns the added logarithms into a share of open sky, and the shadows into a share of sun (RGBA8),
// softened by a texel, then
// empties the sums for the next frame.

layout(local_size_x = 8, local_size_y = 8) in;
layout(r32ui, set = 0, binding = 0) uniform restrict uimage2D sums;
layout(rgba8, set = 0, binding = 1) uniform restrict writeonly image2D open_sky; // sky, sun, who, how far
layout(r32ui, set = 0, binding = 2) uniform restrict uimage2D suns; // darkest shadow, how far, who: 8 bits each
layout(push_constant, std430) uniform Push { int side; int empty; int pad0; int pad1; } push;

const float SHADE_UNIT = 1024.0;
const float DARKEST = 0.25;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (push.empty == 1) {
		imageStore(sums, at, uvec4(0u));
		imageStore(suns, at, uvec4(0u));
		return;
	}
	float sum = 0.0;
	float shadow = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			ivec2 there = clamp(at + ivec2(x, y), ivec2(0), ivec2(push.side - 1));
			float w = float((2 - abs(x)) * (2 - abs(y))) / 16.0;
			sum += float(imageLoad(sums, there).r) * w;
			shadow += float(imageLoad(suns, there).r >> 16) * w;
		}
	}
	uint own = imageLoad(suns, at).r;
	imageStore(open_sky, at, vec4(max(exp(-sum / SHADE_UNIT), DARKEST), 1.0 - shadow / 255.0, float(own & 255u) / 255.0, float(own >> 8 & 255u) / 255.0));
}
