#[compute]
#version 450

// Weaves the full picture from a small one that has as many edge points as the screen has
// pixels: a quarter of the colours, every outline. Each frame looks from a spot a fraction of
// a pixel away, and what the frames before saw is carried along to fill in the colours.
//
// Inspired by checkerboard rendering, decoupled shading and the temporal upscalers of the big
// engines, which start from one point per pixel; the code is ours.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(set = 0, binding = 0) uniform sampler2DMS small_color;  // linear HDR, four points a pixel
layout(set = 0, binding = 1) uniform sampler2DMS small_depth;  // reversed Z
layout(set = 0, binding = 2) uniform sampler2D before;  // rgb = woven last frame, a = trust in it
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image2D woven;
layout(rgba16f, set = 0, binding = 4) uniform restrict writeonly image2D screen_out;

layout(push_constant, std430) uniform Params {
	mat4 to_last;  // clip space of this frame -> clip space of the frame before, both still
	ivec2 screen;
	ivec2 small;
	vec2 nudge;  // how far this frame looked aside, in small pixels
	float patience;  // how many frames the colours are gathered over
	float leeway;  // how far the past may stray from what this frame sees around the pixel
	float reach;  // reach of an edge point, in pixels of the screen
	float centre;  // how far from the middle of its small pixel, where it was made, a colour counts
	float crisp;  // how sharply the past is read: 0.5 is Catmull-Rom, more makes up for the blur
	float doubt;  // how much less a past that had to be bent is believed
}
p;

// Where the four points of a pixel lie, the same on every card (Vulkan's standard places).
const vec2 POINTS[4] = vec2[](
	vec2(0.375, 0.125), vec2(0.875, 0.375), vec2(0.125, 0.625), vec2(0.625, 0.875)
);

// Bright points must not drown their neighbours: weigh what the eye will see.
vec3 squeeze(vec3 c) {
	c = clamp(c, vec3(0.0), vec3(64.0));
	return c / (1.0 + max(c.r, max(c.g, c.b)));
}

vec3 unsqueeze(vec3 c) {
	return c / max(1.0 - max(c.r, max(c.g, c.b)), 1.0 / 65.0);
}

// The past read between its pixels without blurring it (a cubic, five readings).
vec4 past(vec2 uv) {
	vec2 size = vec2(p.screen);
	vec2 at = uv * size;
	vec2 middle = floor(at - 0.5) + 0.5;
	vec2 f = at - middle;
	float a = p.crisp;
	vec2 w0 = a * f * (-1.0 + f * (2.0 - f));
	vec2 w1 = 1.0 + f * f * (a - 3.0 + (2.0 - a) * f);
	vec2 w2 = f * (a + f * (3.0 - 2.0 * a + (a - 2.0) * f));
	vec2 w3 = a * f * f * (f - 1.0);
	vec2 w12 = w1 + w2;
	vec2 t0 = (middle - 1.0) / size;
	vec2 t3 = (middle + 2.0) / size;
	vec2 t12 = (middle + w2 / w12) / size;
	vec4 sum = textureLod(before, vec2(t12.x, t0.y), 0.0) * w12.x * w0.y;
	sum += textureLod(before, vec2(t0.x, t12.y), 0.0) * w0.x * w12.y;
	sum += textureLod(before, t12, 0.0) * w12.x * w12.y;
	sum += textureLod(before, vec2(t3.x, t12.y), 0.0) * w3.x * w12.y;
	sum += textureLod(before, vec2(t12.x, t3.y), 0.0) * w12.x * w3.y;
	float total = (w12.x * (w0.y + w12.y + w3.y)) + (w0.x + w3.x) * w12.y;
	return max(sum / total, vec4(0.0));
}

void main() {
	ivec2 pixel = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(pixel, p.screen))) {
		return;
	}
	vec2 uv = (vec2(pixel) + 0.5) / vec2(p.screen);
	vec2 at = uv * vec2(p.small) + p.nudge;
	vec2 ratio = vec2(p.screen) / vec2(p.small);
	ivec2 corner = ivec2(floor(at - 0.5));

	vec3 sum = vec3(0.0);
	float weight = 0.0;
	float fresh = 0.001;
	vec3 mean = vec3(0.0);
	vec3 square = vec3(0.0);
	float around = 0.0;
	float nearest = 1e9;
	ivec2 nearest_at = ivec2(0);
	int nearest_point = 0;
	for (int i = 0; i < 4; i++) {
		ivec2 cell = corner + ivec2(i & 1, i >> 1);
		ivec2 inside = clamp(cell, ivec2(0), p.small - 1);
		vec2 off = (vec2(cell) + 0.5 - at) * ratio;
		float made_here = exp(-dot(off, off) / (2.0 * p.centre * p.centre));
		for (int s = 0; s < 4; s++) {
			vec3 c = squeeze(texelFetch(small_color, inside, s).rgb);
			vec2 apart = (vec2(cell) + POINTS[s] - at) * ratio;
			float d = dot(apart, apart);
			float w = exp(-d / (2.0 * p.reach * p.reach));
			sum += c * w;
			weight += w;
			fresh += w * made_here;
			float wide = exp(-d / 2.0);
			mean += c * wide;
			square += c * c * wide;
			around += wide;
			if (d < nearest) {
				nearest = d;
				nearest_at = inside;
				nearest_point = s;
			}
		}
	}
	vec3 now = sum / max(weight, 1e-6);
	mean /= around;
	vec3 spread = sqrt(max(square / around - mean * mean, vec3(0.0)));

	float depth = texelFetch(small_depth, nearest_at, nearest_point).r;
	vec4 last = p.to_last * vec4(uv * 2.0 - 1.0, depth, 1.0);
	vec2 last_uv = last.xy / last.w * 0.5 + 0.5;

	vec3 color = now;
	float trust = fresh;
	if (p.patience > 0.0 && last.w > 0.0 && all(equal(last_uv, clamp(last_uv, 0.0, 1.0)))) {
		vec4 old = past(last_uv);
		vec3 low = mean - spread * p.leeway;
		vec3 high = mean + spread * p.leeway;
		vec3 kept = clamp(old.rgb, low, high);
		// A past that had to be bent is a past of something else: believe it less.
		float bent = dot(abs(kept - old.rgb), vec3(1.0));
		float before_trust = min(old.a, p.patience) / (1.0 + p.doubt * bent);
		trust = before_trust + fresh;
		color = mix(kept, now, fresh / trust);
	}
	imageStore(woven, pixel, vec4(color, min(trust, 60.0)));
	imageStore(screen_out, pixel, vec4(unsqueeze(color), 1.0));
}
