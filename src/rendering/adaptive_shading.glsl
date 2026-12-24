#[compute]
#version 450

// Chooses how finely each tile of the screen is shaded, from the picture of the frame before:
// where neighbouring pixels are so alike that the eye cannot tell them apart, one calculation
// of the colour serves two or four of them. Edges of the geometry keep every pixel, because
// the hardware still tests the coverage of each one.
//
// One invocation per tile. The idea is that of NVIDIA Adaptive Shading (Yang et al. 2019), of
// the VRS of Gears 5 and of Unreal's Contrast Adaptive Shading; the code is ours.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(set = 0, binding = 0) uniform sampler2D last_color;  // linear HDR, frame before
layout(set = 0, binding = 1) uniform sampler2D depth_now;  // reversed Z, this frame
layout(set = 0, binding = 2) uniform sampler2D last_range;  // nearest and farthest depth of each tile
layout(r8ui, set = 0, binding = 3) uniform restrict writeonly uimage2D rate_out;
layout(rg32f, set = 0, binding = 4) uniform restrict writeonly image2D range_out;

layout(push_constant, std430) uniform Params {
	mat4 to_last;  // clip space of this frame -> clip space of the frame before
	ivec2 screen;
	ivec2 tile;
	float sensitivity;  // share of the local brightness that counts as "the same"
	float dark_floor;  // brightness added before the share is taken: keeps the shadows honest
	int frame;
	int refresh;  // every tile is shaded in full once in this many frames; 0 = start afresh
}
p;

const uint FULL = 0u;
const int SIDE = 8;  // samples on each side of a tile
const int MARGIN = 4;  // pixels looked at beyond the border, for things that move by themselves
// A single sharp line in a flat tile is lost in the average: its peak counts for this much.
const float PEAK = 0.4;

vec3 seen(ivec2 at) {
	vec3 c = texelFetch(last_color, clamp(at, ivec2(0), p.screen - 1), 0).rgb;
	return sqrt(clamp(c, 0.0, 1.0));
}

// Differences of hue count too: painted light and shadow often share the same luminance.
float apart(vec3 a, vec3 b) {
	return dot(abs(a - b), vec3(0.30, 0.55, 0.15));
}

void main() {
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	ivec2 cells = (p.screen + p.tile - 1) / p.tile;
	if (any(greaterThanEqual(cell, cells))) {
		return;
	}
	ivec2 corner = cell * p.tile;
	ivec2 middle = min(corner + p.tile / 2, p.screen - 1);

	// Depth of the tile, kept for the next frame.
	float near = 0.0;
	float far = 1.0;
	for (int y = 0; y < 4; y++) {
		for (int x = 0; x < 4; x++) {
			ivec2 at = corner + (ivec2(x, y) * (p.tile - 1)) / 3;
			float d = texelFetch(depth_now, min(at, p.screen - 1), 0).r;
			near = max(near, d);
			far = min(far, d);
		}
	}
	imageStore(range_out, cell, vec4(near, far, 0.0, 0.0));

	uint rate = FULL;
	// A coarse tile measures its own coarse colours: a full one now and then tells the truth.
	int turn = cell.x * 5 + cell.y * 3 + p.frame;
	if (p.refresh > 0 && turn % p.refresh != 0) {
		// Where the middle of the tile was one frame ago.
		float d = texelFetch(depth_now, middle, 0).r;
		vec2 uv = (vec2(middle) + 0.5) / vec2(p.screen);
		vec4 was = p.to_last * vec4(uv * 2.0 - 1.0, d, 1.0);
		was.xyz /= was.w;
		vec2 last_uv = was.xy * 0.5 + 0.5;
		if (was.w > 0.0 && all(greaterThan(last_uv, vec2(0.0))) && all(lessThan(last_uv, vec2(1.0)))) {
			// Something else stood there: its colours say nothing about this tile.
			ivec2 last_pixel = ivec2(last_uv * vec2(p.screen));
			vec2 range = texelFetch(last_range, last_pixel / p.tile, 0).rg;
			if (was.z <= range.x * 1.1 + 1e-6 && was.z >= range.y * 0.9 - 1e-6) {
				ivec2 shift = last_pixel - middle;
				vec2 stride = vec2(p.tile + 2 * MARGIN - 2) / float(SIDE);
				vec2 sum = vec2(0.0);
				vec2 peak = vec2(0.0);
				float light = 0.0;
				for (int y = 0; y < SIDE; y++) {
					for (int x = 0; x < SIDE; x++) {
						ivec2 at = corner - MARGIN + shift + ivec2(vec2(x, y) * stride + 0.5);
						vec3 here = seen(at);
						// Both the next pixel and the one after: inside a coarse pixel the first
						// step is always nil.
						vec2 step_x = vec2(apart(here, seen(at + ivec2(1, 0))), apart(here, seen(at + ivec2(2, 0))));
						vec2 step_y = vec2(apart(here, seen(at + ivec2(0, 1))), apart(here, seen(at + ivec2(0, 2))));
						vec2 off = vec2(max(step_x.x, step_x.y), max(step_y.x, step_y.y)) * 0.5;
						sum += off * off;
						peak = max(peak, off);
						light += dot(here, vec3(0.30, 0.55, 0.15));
					}
				}
				float count = float(SIDE * SIDE);
				vec2 error = max(sqrt(sum / count), peak * PEAK);
				float allowed = p.sensitivity * (light / count + p.dark_floor);
				rate = (error.x < allowed ? 4u : 0u) | (error.y < allowed ? 1u : 0u);
			}
		}
	}
	imageStore(rate_out, cell, uvec4(rate));
}
