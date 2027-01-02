#[versions]

shrink = "#define SHRINK";
shrink_points = "#define SHRINK\n#define MANY_POINTS";
look = "#define LOOK";
smooth_out = "#define SMOOTH";
spread = "#define SPREAD";
spread_points = "#define SPREAD\n#define MANY_POINTS";

#[compute]
#version 450

#VERSION_DEFINES

// The ambient occlusion of the engine at its "medium" quality and half size, with the slope of
// each point read from the depth instead of from the normals.
//
// The sampling, the weights and the edges follow ASSAO (Intel, 2016, MIT licence) as it is in
// Godot 4.7 (ssao.glsl, ssao_blur.glsl, MIT licence), so that the shade stays the same one.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(push_constant, std430) uniform Params {
	ivec2 size;  // of what this pass writes
	vec2 half_texel;  // 1 / half size
	vec2 lens;  // tangent of half the angle of view, across and up
	vec2 deep;  // turns the depth into metres
	float radius;  // m
	float intensity;
	float power;
	float detail;
	float horizon;
	float near_limit;
	float fade_from;  // m
	float fade_to;  // m
	float sharpness;
	float spare_a;
	float spare_b;
	float spare_c;
}
p;

float metres(float depth) {
	return p.deep.y / (depth + p.deep.x);
}

// Ahead is positive, as in the code this one follows.
vec3 place(vec2 uv, float far) {
	return vec3((uv * 2.0 - 1.0) * vec2(p.lens.x, -p.lens.y) * far, far);
}

#ifdef SHRINK
#ifdef MANY_POINTS
layout(set = 0, binding = 0) uniform sampler2DMS depth_now;
#else
layout(set = 0, binding = 0) uniform sampler2D depth_now;
#endif
layout(r32f, set = 0, binding = 1) uniform restrict writeonly image2D far_out;
layout(rgba8, set = 0, binding = 2) uniform restrict writeonly image2D slope_out;

float far_at(ivec2 at, ivec2 last) {
	return min(metres(texelFetch(depth_now, clamp(at, ivec2(0), last), 0).r), 60000.0);
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
#ifdef MANY_POINTS
	ivec2 whole = textureSize(depth_now);
#else
	ivec2 whole = textureSize(depth_now, 0);
#endif
	ivec2 last = whole - 1;
	ivec2 pick = min(at * 2, last);
	vec2 texel = 1.0 / vec2(whole);
	vec2 uv = (vec2(pick) + 0.5) * texel;
	float far = far_at(pick, last);
	imageStore(far_out, at, vec4(far));
	vec3 here = place(uv, far);
	// The closer neighbour on each side: the other one may be another thing.
	vec3 e = place(uv + vec2(texel.x, 0.0), far_at(pick + ivec2(1, 0), last)) - here;
	vec3 w = here - place(uv - vec2(texel.x, 0.0), far_at(pick - ivec2(1, 0), last));
	vec3 s = place(uv + vec2(0.0, texel.y), far_at(pick + ivec2(0, 1), last)) - here;
	vec3 n = here - place(uv - vec2(0.0, texel.y), far_at(pick - ivec2(0, 1), last));
	vec3 slope = cross(abs(e.z) < abs(w.z) ? e : w, abs(s.z) < abs(n.z) ? s : n);
	slope = normalize(dot(slope, here) > 0.0 ? -slope : slope);
	imageStore(slope_out, at, vec4(slope * 0.5 + 0.5, 1.0));
}
#endif

#ifdef LOOK
layout(set = 0, binding = 0) uniform sampler2D far_half;
layout(set = 0, binding = 1) uniform sampler2D slope_half;
layout(rg8, set = 0, binding = 2) uniform restrict writeonly image2D shade_out;

const int TAPS = 5;
const vec3 PATTERN[TAPS] = vec3[](
		vec3(0.78488064, 0.56661671, 1.5),
		vec3(0.26022232, -0.29575172, 1.5),
		vec3(0.10459357, 0.08372527, 1.11),
		vec3(-0.68286800, 0.04963045, 1.09),
		vec3(-0.13570161, -0.64190155, 1.25));
const float ORDER[5] = float[](0.0, 1.0, 4.0, 3.0, 2.0);

float far_at(ivec2 at) {
	// Beyond the border the picture is mirrored.
	ivec2 last = p.size - 1;
	return texelFetch(far_half, clamp(last - abs(last - abs(at)), ivec2(0), last), 0).r;
}

float hides(vec3 slope, vec3 apart, float falloff) {
	float long_2 = dot(apart, apart);
	return max(0.0, dot(slope, apart) / sqrt(long_2) - p.horizon) * max(0.0, long_2 * falloff + 1.0);
}

float pack_edges(vec4 edges) {
	edges = round(clamp(edges, 0.0, 1.0) * 3.05);
	return dot(edges, vec4(64.0, 16.0, 4.0, 1.0) / 255.0);
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float far = far_at(at);
	if (far > p.fade_to) {
		imageStore(shade_out, at, vec4(1.0));
		return;
	}
	vec2 uv = (vec2(at) + 0.5) * p.half_texel;
	vec3 here = place(uv, far);
	vec3 slope = normalize(texelFetch(slope_half, at, 0).xyz * 2.0 - 1.0);
	// Every other point, as the four pictures the engine looks at apart.
	vec2 stride = 4.0 * p.lens * p.half_texel * far;

	float radius = p.radius * (clamp(length(here) / p.near_limit, 0.0, 1.0) * 0.8 + 0.2);
	float falloff = -1.0 / (radius * radius);
	float reach = 0.85 * radius / stride.x;
	float border = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
	reach *= clamp(10.0 * border + 0.6, 0.0, 1.0);

	float turn = float((at.x & 1) + (at.y & 1) * 2);
	float part = ORDER[((at.y >> 1) * 2 + (at.x >> 1)) % 5];
	float angle = (turn + part / 5.0) * 1.57079633;
	float scale = 1.0 + (turn - 1.5 + (part - 2.0) / 5.0) * 0.07;
	vec2 spin = vec2(cos(angle), sin(angle)) * scale * reach;
	mat2 rotation = mat2(spin.x, -spin.y, -spin.y, -spin.x);

	vec4 beside = vec4(
			far_at(at - ivec2(2, 0)), far_at(at + ivec2(2, 0)), far_at(at - ivec2(0, 2)), far_at(at + ivec2(0, 2)));
	vec4 steps = beside - far;
	vec4 edges = clamp(1.3 - min(abs(steps), abs(steps + steps.yxwz)) / (far * 0.04), 0.0, 1.0);

	// A little nearer, or a surface would hide itself.
	here *= 0.99;
	vec3 ray = vec3(here.xy / here.z, 1.0);
	float fine = 4.0 * falloff;
	vec4 close = vec4(
			hides(slope, vec3(-stride.x, 0.0, 0.0) + ray * (beside.x - here.z), fine),
			hides(slope, vec3(stride.x, 0.0, 0.0) + ray * (beside.y - here.z), fine),
			hides(slope, vec3(0.0, stride.y, 0.0) + ray * (beside.z - here.z), fine),
			hides(slope, vec3(0.0, -stride.y, 0.0) + ray * (beside.w - here.z), fine));
	float hidden = p.detail * dot(close, edges);
	float total = 0.0;
	for (int i = 0; i < TAPS; i++) {
		ivec2 away = ivec2(round(PATTERN[i].xy * rotation)) * 2;
		for (int side = -1; side < 2; side += 2) {
			ivec2 spot = at + away * side;
			vec3 apart = place((vec2(spot) + 0.5) * p.half_texel, far_at(spot)) - here;
			float weight = 0.6 * clamp(2.0 - max(0.0, -apart.z) / p.radius, 0.0, 1.0) + 0.4;
			weight *= PATTERN[i].z;
			hidden += hides(slope, apart, falloff) * weight;
			total += weight;
		}
	}
	float fade = clamp((p.fade_to - here.z) / (p.fade_to - p.fade_from), 0.0, 1.0);
	float corners = clamp((1.0 - edges.x - edges.y) * 0.35, 0.0, 1.0);
	corners += clamp((1.0 - edges.z - edges.w) * 0.35, 0.0, 1.0);
	fade *= clamp(1.0 - corners, 0.0, 1.0);
	float shade = 1.0 - min(p.intensity * hidden / total, 0.98) * fade;
	imageStore(shade_out, at, vec4(pow(clamp(shade, 0.0, 1.0), p.power), pack_edges(edges), 0.0, 0.0));
}
#endif

#ifdef SMOOTH
layout(set = 0, binding = 0) uniform sampler2D shade;
layout(rg8, set = 0, binding = 1) uniform restrict writeonly image2D shade_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	vec2 here = texelFetch(shade, at, 0).xy;
	uvec4 packed_edges = uvec4(here.y * 255.5) >> uvec4(6, 4, 2, 0);
	vec4 edges = clamp(vec4(packed_edges & 3u) / 3.0 + 1.0 - p.sharpness, 0.0, 1.0);
	ivec2 last = p.size - 1;
	vec4 beside = vec4(
			texelFetch(shade, max(at - ivec2(2, 0), ivec2(0)), 0).r,
			texelFetch(shade, min(at + ivec2(2, 0), last), 0).r,
			texelFetch(shade, max(at - ivec2(0, 2), ivec2(0)), 0).r,
			texelFetch(shade, min(at + ivec2(0, 2), last), 0).r);
	float even = (here.x * 0.5 + dot(beside, edges)) / (0.5 + dot(edges, vec4(1.0)));
	imageStore(shade_out, at, vec4(even, here.y, 0.0, 0.0));
}
#endif

#ifdef SPREAD
#ifdef MANY_POINTS
layout(set = 0, binding = 0) uniform sampler2DMS depth_now;
#else
layout(set = 0, binding = 0) uniform sampler2D depth_now;
#endif
layout(set = 0, binding = 1) uniform sampler2D shade;
layout(set = 0, binding = 2) uniform sampler2D far_half;
layout(r8, set = 0, binding = 3) uniform restrict writeonly image2D shade_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float far = metres(texelFetch(depth_now, at, 0).r);
	if (far > p.fade_to) {
		imageStore(shade_out, at, vec4(1.0));
		return;
	}
	// Four neighbours, one for each turn of the look, and none from across an edge.
	vec2 spot = vec2(at) * 0.5;
	ivec2 corner = ivec2(floor(spot - 0.25));
	vec2 f = clamp(spot - vec2(corner), 0.0, 1.0);
	ivec2 last = textureSize(shade, 0) - 1;
	float sum = 0.0;
	float total = 0.0;
	for (int i = 0; i < 4; i++) {
		ivec2 o = ivec2(i & 1, i >> 1);
		ivec2 near = clamp(corner + o, ivec2(0), last);
		vec2 b = mix(1.0 - f, f, vec2(o));
		float gap = abs(texelFetch(far_half, near, 0).r - far) / (0.02 * far + 0.01);
		float w = (b.x * b.y + 0.25) * (exp(-gap) + 1e-3);
		sum += texelFetch(shade, near, 0).r * w;
		total += w;
	}
	imageStore(shade_out, at, vec4(sum / total));
}
#endif
