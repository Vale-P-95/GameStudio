#[versions]

shrink = "#define SHRINK";
shrink_points = "#define SHRINK\n#define MANY_POINTS";
halve = "#define HALVE";
look = "#define LOOK";
smooth_out = "#define SMOOTH";
spread = "#define SPREAD";
spread_points = "#define SPREAD\n#define MANY_POINTS";
light = "#define LIGHT";

#[compute]
#version 450

#VERSION_DEFINES

// What stands around each point: how much of the sky it hides, and the light it throws back.
// Worked out at half the width and height from the depth of the picture, then laid over the
// full picture without crossing the edges of things.
//
// The slices and the arcs seen as bits come from "Screen Space Indirect Lighting with
// Visibility Bitmask" (Therrien and others, 2023), after GTAO (Jimenez and others, 2016).
// The code is ours.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(push_constant, std430) uniform Params {
	mat4 to_last;  // clip space of this frame -> clip space of the frame before
	vec4 lens;  // 1 / scale x, 1 / scale y, shift x, shift y
	vec2 deep;  // turns the depth into metres
	ivec2 size;  // of what this pass writes
	float radius;  // m
	float thickness;  // m
	float distance_end;  // m
	float lens_pixels;  // half pixels that a metre covers one metre away
	float strength;
	float bounce;
	float power;
	uint sky;  // light of the sky by our own account, and how much of the engine's it replaces
}
p;

float metres(float depth) {
	return p.deep.y / (depth + p.deep.x);
}

#ifdef SHRINK
// Depth in metres at half size: near and far of the four pixels in turn, like a chessboard,
// so that neither blades nor the ground between them win.
#ifdef MANY_POINTS
layout(set = 0, binding = 0) uniform sampler2DMS depth_now;
#else
layout(set = 0, binding = 0) uniform sampler2D depth_now;
#endif
layout(r16f, set = 0, binding = 1) uniform restrict writeonly image2D far_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	ivec2 last = textureSize(depth_now
#ifndef MANY_POINTS
			,
			0
#endif
			) - 1;
	float a = texelFetch(depth_now, min(at * 2, last), 0).r;
	float b = texelFetch(depth_now, min(at * 2 + 1, last), 0).r;
	float depth = ((at.x + at.y) & 1) == 0 ? max(a, b) : min(a, b);
	imageStore(far_out, at, vec4(min(metres(depth), 60000.0)));
}
#endif

#ifdef HALVE
layout(set = 0, binding = 0) uniform sampler2D from;
layout(r16f, set = 0, binding = 1) uniform restrict writeonly image2D far_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	ivec2 pick = at * 2 + ivec2(at.y & 1, at.x & 1);
	imageStore(far_out, at, texelFetch(from, min(pick, textureSize(from, 0) - 1), 0));
}
#endif

#ifdef LOOK
layout(set = 0, binding = 0) uniform sampler2D far_0;
layout(set = 0, binding = 1) uniform sampler2D far_1;
layout(set = 0, binding = 2) uniform sampler2D far_2;
layout(set = 0, binding = 3) uniform sampler2D light_before;  // a quarter of the picture
layout(rgba16f, set = 0, binding = 4) uniform restrict writeonly image2D seen_out;

const float PI = 3.14159265;
layout(constant_id = 0) const int SLICES = 2;
const int STEPS = 5;
const float WIDEST = 110.0;  // half pixels
// Order of the turns in a square of 4 by 4, evened out by the pass that smooths.
const float TURNS[16] = float[](0., 8., 2., 10., 12., 4., 14., 6., 3., 11., 1., 9., 15., 7., 13., 5.);

vec3 place(vec2 uv, float far) {
	return vec3((uv * 2.0 - 1.0 + p.lens.zw) * p.lens.xy * far, -far);
}

float far_at(vec2 uv, float reach) {
	if (reach < 8.0) {
		return textureLod(far_0, uv, 0.0).r;
	}
	return reach < 28.0 ? textureLod(far_1, uv, 0.0).r : textureLod(far_2, uv, 0.0).r;
}

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float far = texelFetch(far_0, at, 0).r;
	if (far > p.distance_end) {
		imageStore(seen_out, at, vec4(0.0, 0.0, 0.0, 1.0));
		return;
	}
	vec2 texel = 1.0 / vec2(p.size);
	vec2 uv = (vec2(at) + 0.5) * texel;
	vec3 here = place(uv, far);

	// The slope, from the closer neighbour on each side.
	vec3 e = place(uv + vec2(texel.x, 0.0), texelFetch(far_0, min(at + ivec2(1, 0), p.size - 1), 0).r) - here;
	vec3 w = here - place(uv - vec2(texel.x, 0.0), texelFetch(far_0, max(at - ivec2(1, 0), ivec2(0)), 0).r);
	vec3 s = place(uv + vec2(0.0, texel.y), texelFetch(far_0, min(at + ivec2(0, 1), p.size - 1), 0).r) - here;
	vec3 n = here - place(uv - vec2(0.0, texel.y), texelFetch(far_0, max(at - ivec2(0, 1), ivec2(0)), 0).r);
	vec3 across = abs(e.z) < abs(w.z) ? e : w;
	vec3 down = abs(s.z) < abs(n.z) ? s : n;
	vec3 view = normalize(-here);
	vec3 normal = normalize(cross(across, down));
	normal *= dot(normal, view) < 0.0 ? -1.0 : 1.0;

	float reach = min(p.radius * p.lens_pixels / far, WIDEST);
	// Where the light of this point was one frame ago; its surroundings moved about as much.
	vec2 clip = uv * 2.0 - 1.0;
	vec4 was = p.to_last * vec4(clip, p.deep.y / far - p.deep.x, 1.0);
	vec2 drift = was.xy / was.w * 0.5 + 0.5 - uv;

	int turn = (at.x & 3) + (at.y & 3) * 4;
	float spin = (TURNS[turn] + 0.5) / 16.0;
	float stagger = fract(TURNS[(turn * 7 + 3) & 15] / 16.0 + 0.03);
	float open = 0.0;
	float total = 0.0;
	vec3 thrown = vec3(0.0);
	for (int i = 0; i < SLICES; i++) {
		float angle = (float(i) + spin) * PI / float(SLICES);
		vec2 way = vec2(cos(angle), sin(angle));
		vec3 along = place(uv + way * texel * 4.0, far) - here;
		vec3 side = normalize(along - view * dot(along, view));
		vec3 slice = cross(side, view);
		vec3 flat_normal = normal - slice * dot(normal, slice);
		float weight = max(length(flat_normal), 1e-3);
		float lean = sign(dot(flat_normal, side)) * acos(clamp(dot(flat_normal, view) / weight, -1.0, 1.0));
		uint hidden = 0u;
		for (int half_plane = 0; half_plane < 2; half_plane++) {
			float to = half_plane == 0 ? 1.0 : -1.0;
			for (int k = 0; k < STEPS; k++) {
				float t = (float(k) + stagger) / float(STEPS);
				float step_long = 1.0 + reach * t * t;
				vec2 spot = uv + way * to * step_long * texel;
				if (any(notEqual(spot, clamp(spot, 0.0, 1.0)))) {
					break;
				}
				vec3 apart = place(spot, far_at(spot, step_long)) - here;
				float gap = length(apart);
				if (gap > p.radius || gap < 1e-4) {
					continue;
				}
				vec3 back = apart - view * p.thickness;
				vec2 edges = acos(clamp(vec2(dot(apart, view) / gap, dot(back, view) / length(back)), -1.0, 1.0)) * to;
				edges = clamp((edges - lean) / PI + 0.5, 0.0, 1.0);
				edges = vec2(min(edges.x, edges.y), max(edges.x, edges.y));
				uint first = uint(edges.x * 31.99);
				uint count = uint(ceil((edges.y - edges.x) * 32.0));
				uint arc = count == 0u ? 0u : (0xFFFFFFFFu >> (32u - min(count, 32u))) << first;
				uint fresh = arc & ~hidden;
				hidden |= arc;
				if (fresh != 0u) {
					float share = float(bitCount(fresh)) / 32.0 * max(dot(normal, apart) / gap, 0.0);
					thrown += textureLod(light_before, spot + drift, 0.0).rgb * share * weight;
				}
			}
		}
		open += (1.0 - float(bitCount(hidden)) / 32.0) * weight;
		total += weight;
	}
	float fade = 1.0 - smoothstep(p.distance_end * 0.6, p.distance_end, far);
	// Things so far that the reach is a couple of pixels have nothing to say.
	fade *= smoothstep(1.0, 4.0, reach);
	imageStore(seen_out, at, vec4(thrown / total * fade, mix(1.0, open / total, fade)));
}
#endif

#ifdef SMOOTH
layout(set = 0, binding = 0) uniform sampler2D seen;
layout(set = 0, binding = 1) uniform sampler2D far_0;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2D seen_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float far = texelFetch(far_0, at, 0).r;
	vec4 sum = vec4(0.0);
	float total = 0.0;
	// Four by four: every turn of the pattern once.
	for (int y = -2; y < 2; y++) {
		for (int x = -2; x < 2; x++) {
			ivec2 near = clamp(at + ivec2(x, y), ivec2(0), p.size - 1);
			float w = exp(-abs(texelFetch(far_0, near, 0).r - far) / (0.03 * far + 0.02)) + 1e-4;
			sum += texelFetch(seen, near, 0) * w;
			total += w;
		}
	}
	imageStore(seen_out, at, sum / total);
}
#endif

#ifdef SPREAD
#ifdef MANY_POINTS
layout(set = 0, binding = 0) uniform sampler2DMS depth_now;
#else
layout(set = 0, binding = 0) uniform sampler2D depth_now;
#endif
layout(set = 0, binding = 1) uniform sampler2D seen;
layout(set = 0, binding = 2) uniform sampler2D far_0;
layout(r8, set = 0, binding = 3) uniform restrict writeonly image2D shade_out;
layout(rgba16f, set = 0, binding = 4) uniform restrict writeonly image2D bounce_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float depth = texelFetch(depth_now, at, 0).r;
	float far = metres(depth);
	vec4 sky = unpackUnorm4x8(p.sky);
	if (depth <= 0.0 || far > p.distance_end) {
		imageStore(shade_out, at, vec4(1.0));
		imageStore(bounce_out, at, vec4(sky.rgb * sky.a, sky.a));
		return;
	}
	vec2 spot = (vec2(at) + 0.5) * 0.5 - 0.5;
	ivec2 corner = ivec2(floor(spot));
	vec2 f = spot - vec2(corner);
	ivec2 last = textureSize(seen, 0) - 1;
	vec4 sum = vec4(0.0);
	float total = 0.0;
	for (int i = 0; i < 4; i++) {
		ivec2 o = ivec2(i & 1, i >> 1);
		ivec2 near = clamp(corner + o, ivec2(0), last);
		vec2 b = mix(1.0 - f, f, vec2(o));
		float w = (b.x * b.y + 0.02) * (exp(-abs(texelFetch(far_0, near, 0).r - far) / (0.02 * far + 0.01)) + 1e-3);
		sum += texelFetch(seen, near, 0) * w;
		total += w;
	}
	sum /= total;
	float open = mix(1.0, pow(clamp(sum.a, 0.0, 1.0), p.power), p.strength);
	imageStore(shade_out, at, vec4(open));
	imageStore(bounce_out, at, vec4(sum.rgb * p.bounce + sky.rgb * sky.a * open, sky.a));
}
#endif

#ifdef LIGHT
layout(set = 0, binding = 0) uniform sampler2D picture;
layout(rgba16f, set = 0, binding = 1) uniform restrict writeonly image2D light_out;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	vec2 texel = 1.0 / vec2(textureSize(picture, 0));
	vec2 uv = (vec2(at) + 0.5) / vec2(p.size);
	vec3 sum = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		sum += min(textureLod(picture, uv + (vec2(i & 1, i >> 1) * 2.0 - 1.0) * texel, 0.0).rgb, vec3(3.0));
	}
	imageStore(light_out, at, vec4(max(sum * 0.25, vec3(0.0)), 1.0));
}
#endif
