#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION
// From what the land draws to the maps of Minuteria. Each step may be cut in bands of rows, a band
// a frame. Nothing goes back to the processor.
// 0 a quarter of the colour of the land, as the camera above took it, into the whole picture;
// 1 and 2 distance from the nearest covered texel, exact up to REACH texels (the square of a
// distance splits in a row pass and a column pass); 3 and 4 the same for the edge of the road, on
// both sides; 5 and 6 how wide the road is there; 7 height, bed and mask; 8 colour with the depth
// of its painted hollows.

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0) uniform sampler2D points; // a vertex a texel: height, earth, grass, slabs
layout(set = 0, binding = 1) uniform sampler2D solids; // dall_alto.gdshader
layout(set = 0, binding = 2) uniform sampler2D leaves;
layout(set = 0, binding = 3) uniform sampler2D quarter; // the land without light, linear
layout(set = 0, binding = 4) uniform sampler2D lift; // metres of drawn relief over the land
layout(set = 0, binding = 5) uniform sampler2D paint; // the quarters together, sRGB, with mipmaps
layout(r32f, set = 0, binding = 6) uniform restrict image2D row_far;
layout(r32f, set = 0, binding = 7) uniform restrict image2D far;
layout(rg16f, set = 0, binding = 8) uniform restrict image2D road_a;
layout(rg16f, set = 0, binding = 9) uniform restrict image2D road_b;
layout(r32f, set = 0, binding = 10) uniform restrict writeonly image2D out_height;
layout(r32f, set = 0, binding = 11) uniform restrict writeonly image2D out_bed;
layout(rgba8, set = 0, binding = 12) uniform restrict writeonly image2D out_mask;
layout(rgba8, set = 0, binding = 13) uniform restrict writeonly image2D out_colour;
layout(rgba8, set = 0, binding = 14) uniform restrict writeonly image2D out_paint;
layout(push_constant, std430) uniform Push {
	int step;
	float side; // metres of the window
	vec2 origin; // window corner in vertices of `points`
	float spacing; // metres between two vertices
	float free_metres; // free distance that fills the channel
	float painted; // metres of height given to a full step of painted light and dark
	int from; // first row of the band
	ivec2 shift; // step 0: where the quarter goes
	int until; // row after the last
	int pad;
} push;

const int REACH = 34;
const int ROAD_REACH = 26;
const float FAR = 1e3;

vec3 linear(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c)); }
vec3 srgb(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)); }
float light(vec3 c) { return dot(linear(c), vec3(0.30, 0.55, 0.15)); }

vec4 corner_mix(vec2 p, bool drawn) {
	vec2 at = push.origin + p / push.spacing;
	ivec2 i = ivec2(at);
	vec2 f = at - vec2(i);
	vec4 a = texelFetch(points, i, 0);
	vec4 b = texelFetch(points, i + ivec2(1, 0), 0);
	vec4 c = texelFetch(points, i + ivec2(0, 1), 0);
	vec4 d = texelFetch(points, i + 1, 0);
	if (drawn) { // the two triangles the terrain draws
		return f.x > f.y ? a + f.x * (b - a) + f.y * (d - b) : a + f.y * (c - a) + f.x * (d - c);
	}
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Mean light of the ground around uv, over `wide` metres: nine readings of a coarser copy.
float mean_light(vec2 uv, float wide) {
	float level = max(log2(wide / push.side * float(textureSize(paint, 0).x) / 3.0), 0.0);
	float sum = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			float w = float((2 - abs(x)) * (2 - abs(y))) / 16.0;
			sum += w * light(textureLod(paint, uv + vec2(x, y) * wide / 3.0 / push.side, level).rgb);
		}
	}
	return sum;
}

bool on_road(ivec2 at, ivec2 size) {
	at = clamp(at, ivec2(0), size - 1);
	return corner_mix(vec2(at) * push.side / float(size.x), false).g > 0.5;
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy) + ivec2(0, push.from);
	if (at.y >= push.until) {
		return;
	}
	if (push.step == 0) {
		ivec2 size = textureSize(quarter, 0);
		if (any(greaterThanEqual(at, size))) return;
		imageStore(out_paint, at + push.shift, vec4(srgb(clamp(texelFetch(quarter, at, 0).rgb, 0.0, 1.0)), 1.0));
	} else if (push.step == 1) {
		ivec2 size = imageSize(row_far);
		if (any(greaterThanEqual(at, size))) return;
		float best = 1e4;
		for (int x = -REACH; x <= REACH; x++) {
			ivec2 there = ivec2(at.x + x, at.y);
			if (there.x < 0 || there.x >= size.x) continue;
			vec4 s = texelFetch(solids, there, 0);
			if (abs(s.r - s.g) > 0.5 || s.b > 0.5) best = min(best, abs(float(x)));
		}
		imageStore(row_far, at, vec4(best));
	} else if (push.step == 2) {
		ivec2 size = imageSize(row_far);
		if (any(greaterThanEqual(at, size))) return;
		float best = 1e8;
		for (int y = -REACH; y <= REACH; y++) {
			if (at.y + y < 0 || at.y + y >= size.y) continue;
			float r = imageLoad(row_far, ivec2(at.x, at.y + y)).r;
			best = min(best, r * r + float(y * y));
		}
		// From the side of the covered texel, not from its centre.
		imageStore(far, at, vec4(max(sqrt(best) - 0.5, 0.0) * push.side / float(size.x)));
	} else if (push.step == 3) {
		ivec2 size = imageSize(road_b);
		if (any(greaterThanEqual(at, size))) return;
		vec2 best = vec2(FAR); // to what is not road, to what is
		for (int x = -ROAD_REACH; x <= ROAD_REACH; x++) {
			float d = abs(float(x));
			if (on_road(ivec2(at.x + x, at.y), size)) best.y = min(best.y, d);
			else best.x = min(best.x, d);
		}
		imageStore(road_b, at, vec4(best, 0.0, 0.0));
	} else if (push.step == 4) {
		ivec2 size = imageSize(road_b);
		if (any(greaterThanEqual(at, size))) return;
		vec2 best = vec2(1e8);
		for (int y = -ROAD_REACH; y <= ROAD_REACH; y++) {
			vec2 r = imageLoad(road_b, ivec2(at.x, clamp(at.y + y, 0, size.y - 1))).rg;
			best = min(best, r * r + float(y * y));
		}
		best = min(sqrt(best), vec2(float(ROAD_REACH)));
		imageStore(road_a, at, vec4((best.x > 0.0 ? best.x - 0.5 : 0.5 - best.y) * push.side / float(size.x), 0.0, 0.0, 0.0));
	} else if (push.step == 5 || push.step == 6) {
		// The farthest a place near here gets from the edge: half the width of the road.
		ivec2 size = imageSize(road_a);
		if (any(greaterThanEqual(at, size))) return;
		bool rows = push.step == 5;
		float most = 0.0;
		for (int i = -ROAD_REACH; i <= ROAD_REACH; i++) {
			ivec2 there = clamp(at + (rows ? ivec2(i, 0) : ivec2(0, i)), ivec2(0), size - 1);
			most = max(most, rows ? imageLoad(road_a, there).r : imageLoad(road_b, there).g);
		}
		if (rows) imageStore(road_b, at, vec4(imageLoad(road_a, at).r, most, 0.0, 0.0));
		else imageStore(road_a, at, vec4(imageLoad(road_b, at).r, most, 0.0, 0.0));
	} else if (push.step == 7) {
		ivec2 size = imageSize(out_mask);
		if (any(greaterThanEqual(at, size))) return;
		vec2 p = vec2(at) * push.side / float(size.x);
		vec2 uv = p / push.side;
		vec4 kinds = corner_mix(p, false);
		float up = texelFetch(lift, min(at, textureSize(lift, 0) - 1), 0).r;
		float height = corner_mix(p, true).r + up;
		ivec2 fine = clamp(ivec2(uv * vec2(imageSize(far))), ivec2(0), imageSize(far) - 1);
		float free = imageLoad(far, fine).r;
		free = min(free, imageLoad(far, max(fine - 1, ivec2(0))).r);
		// Leaves fall around the crown too, thinner.
		float shade = 0.0;
		float total = 0.0;
		for (int y = -6; y <= 6; y++) {
			for (int x = -6; x <= 6; x++) {
				float w = exp(-float(x * x + y * y) / 18.0);
				shade += w * min(textureLod(leaves, uv + vec2(x, y) * 0.22 / push.side, 0.0).r / 3.0, 1.0);
				total += w;
			}
		}
		shade = smoothstep(0.02, 0.6, shade / total);
		// The land is flat between two vertices a metre apart: its ruts are only painted. Dark
		// against what is around = low, for leaves and grit that look for a hollow.
		float wide = mean_light(uv, 1.6);
		float dark = wide - mean_light(uv, 0.30);
		float bed = height - push.painted * clamp(dark / max(wide, 0.02), -1.0, 1.0);
		imageStore(out_height, at, vec4(height));
		imageStore(out_bed, at, vec4(bed));
		imageStore(out_mask, at, vec4(clamp(kinds.g, 0.0, 1.0), clamp(kinds.b, 0.0, 1.0), shade, clamp(free / push.free_metres, 0.0, 1.0)));
	} else {
		ivec2 size = imageSize(out_colour);
		if (any(greaterThanEqual(at, size))) return;
		vec2 uv = (vec2(at) + 0.5) / vec2(size);
		float around = mean_light(uv, 0.55);
		float deep = clamp((around - mean_light(uv, 0.10)) / max(around, 0.02) * 3.0, 0.0, 1.0);
		bool slab = corner_mix(uv * push.side, false).a > 0.5;
		imageStore(out_colour, at, vec4(texelFetch(paint, at, 0).rgb, slab ? deep * 0.49 : 0.51 + deep * 0.49));
	}
}
