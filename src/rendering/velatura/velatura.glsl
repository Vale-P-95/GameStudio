#[versions]

read = "#define READ";
read_points = "#define READ\n#define MANY_POINTS";
know = "#define KNOW";
lay = "#define LAY";
lay_points = "#define LAY\n#define MANY_POINTS";
e0 = "#define LAYER\n#define IN_LAYERS 8\n#define OUT_LAYERS 2\n#define SIDE 3\n#define STRIDE 1\n#define START 0\n#define RELU\n#define FIRST";
d1 = "#define LAYER\n#define IN_LAYERS 2\n#define OUT_LAYERS 3\n#define SIDE 3\n#define STRIDE 2\n#define START 578\n#define RELU";
e1 = "#define LAYER\n#define IN_LAYERS 3\n#define OUT_LAYERS 3\n#define SIDE 3\n#define STRIDE 1\n#define START 797\n#define RELU";
d2 = "#define LAYER\n#define IN_LAYERS 3\n#define OUT_LAYERS 4\n#define SIDE 3\n#define STRIDE 2\n#define START 1124\n#define RELU";
e2 = "#define LAYER\n#define IN_LAYERS 4\n#define OUT_LAYERS 4\n#define SIDE 3\n#define STRIDE 1\n#define START 1560\n#define RELU";
d3 = "#define LAYER\n#define IN_LAYERS 4\n#define OUT_LAYERS 4\n#define SIDE 3\n#define STRIDE 2\n#define START 2140\n#define RELU";
e3 = "#define LAYER\n#define IN_LAYERS 4\n#define OUT_LAYERS 4\n#define SIDE 3\n#define STRIDE 1\n#define START 2720\n#define RELU";
u2 = "#define LAYER\n#define IN_LAYERS 4\n#define OUT_LAYERS 3\n#define SIDE 3\n#define STRIDE 1\n#define START 3300\n#define UP\n#define SKIP\n#define RELU";
u1 = "#define LAYER\n#define IN_LAYERS 3\n#define OUT_LAYERS 2\n#define SIDE 3\n#define STRIDE 1\n#define START 3735\n#define UP\n#define SKIP\n#define RELU";
k0 = "#define LAYER\n#define IN_LAYERS 2\n#define OUT_LAYERS 2\n#define SIDE 1\n#define STRIDE 1\n#define START 3953";
u0 = "#define LAYER\n#define IN_LAYERS 2\n#define OUT_LAYERS 2\n#define SIDE 3\n#define STRIDE 1\n#define START 3971\n#define UP\n#define SKIP\n#define RELU";
out = "#define LAYER\n#define IN_LAYERS 2\n#define OUT_LAYERS 1\n#define SIDE 1\n#define STRIDE 1\n#define START 4117\n#define LAST";

#[compute]
#version 450

#VERSION_DEFINES

// Velatura: a small network that guesses how much of the sky each point sees, from the depth of
// the picture. Written by tools/velatura/export.py from the trained weights: do not edit by hand.
// Every cell of its grid stands for 2 by 2 points of a picture a quarter wide and high.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

layout(push_constant, std430) uniform Params {
	ivec2 size;  // of what this pass writes
	ivec2 pad;
}
p;

layout(set = 0, binding = 5, std140) uniform Frame {
	mat4 unproject;  // clip space -> what the eye sees (m)
	mat4 to_land;  // what the eye sees -> the land
	vec4 corner;  // first point of the baked light (m), and how open the land beyond it is
	vec3 points;  // points of the baked light on each side, one every metre
	float lens;  // how much the eye enlarges, top to bottom
	ivec2 whole;  // of the picture
	float strength;
	float power;
	vec4 sky;  // light of the sky by our own account, and how much of the engine's it replaces
}
now;

vec3 place(vec2 uv, float depth) {
	vec4 at = now.unproject * vec4(uv * 2.0 - 1.0, depth, 1.0);
	return at.xyz / at.w;
}

#ifdef MANY_POINTS
#define DEPTH sampler2DMS
#else
#define DEPTH sampler2D
#endif

#ifdef READ
layout(set = 0, binding = 0) uniform DEPTH depth_now;
layout(rgba16f, set = 0, binding = 1) uniform restrict writeonly image2DArray seen;
vec3 spot(ivec2 at, out float depth) {
	ivec2 pick = min(at * 4 + 2, now.whole - 1);
	depth = texelFetch(depth_now, pick, 0).r;
	return place((vec2(pick) + 0.5) / vec2(now.whole), max(depth, 1e-7));
}

// What stands close above a slope, 0.3 and 1.2 m around it: a first guess for the network.
float nearby(ivec2 at, ivec2 quarter, vec3 here, vec3 slope, float reach) {
	vec3 up = vec3(now.to_land[0].y, now.to_land[1].y, now.to_land[2].y);
	float points = clamp(reach * now.lens * 0.5 * float(quarter.y) / max(-here.z, 0.05), 1.0, 32.0);
	float sum = 0.0;
	for (int k = 0; k < 8; k++) {
		float turn = (float(k) + 0.5) * 0.78539816;
		ivec2 there = at + ivec2(floor(vec2(cos(turn), sin(turn)) * points + 0.5));
		if (any(lessThan(there, ivec2(0))) || any(greaterThanEqual(there, quarter))) {
			continue;
		}
		float depth;
		vec3 way = spot(there, depth) - here;
		if (depth <= 0.0) {
			continue;
		}
		float far = max(length(way), 1e-4);
		sum += clamp(dot(way, slope) / far, 0.0, 1.0) * clamp(dot(way, up) / far * 4.0, 0.0, 1.0)
				* clamp(1.0 - far * far / (4.0 * reach * reach), 0.0, 1.0);
	}
	return min(sum * 0.25, 1.0);
}

void main() {
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(cell, p.size))) {
		return;
	}
	ivec2 quarter = (now.whole + 3) / 4;
	// Lists, not vectors: the engine cannot tidy up a vector read at a place it learns only later.
	float far[4], x[4], y[4], z[4], high[4], close[4], wide[4];
	for (int i = 0; i < 4; i++) {
		ivec2 at = min(cell * 2 + ivec2(i & 1, i >> 1), quarter - 1);
		float depth, other;
		vec3 here = spot(at, depth);
		if (depth <= 0.0) {
			far[i] = 1.25;
			x[i] = 0.0;
			y[i] = 0.0;
			z[i] = 0.0;
			high[i] = 1.0;
			close[i] = 0.0;
			wide[i] = 0.0;
			continue;
		}
		vec3 w = at.x > 0 ? here - spot(at - ivec2(1, 0), other) : vec3(1e9);
		vec3 e = at.x < quarter.x - 1 ? spot(at + ivec2(1, 0), other) - here : vec3(1e9);
		vec3 n = at.y > 0 ? here - spot(at - ivec2(0, 1), other) : vec3(1e9);
		vec3 s = at.y < quarter.y - 1 ? spot(at + ivec2(0, 1), other) - here : vec3(1e9);
		vec3 slope = cross(abs(w.z) < abs(e.z) ? w : e, abs(n.z) < abs(s.z) ? n : s);
		slope /= max(length(slope), 1e-9);
		slope *= dot(slope, here) > 0.0 ? -1.0 : 1.0;
		far[i] = log2(clamp(-here.z, 0.1, 500.0)) * 0.25 - 1.0;
		x[i] = slope.x;
		y[i] = slope.y;
		z[i] = slope.z;
		high[i] = (mat3(now.to_land) * slope).y;
		close[i] = nearby(at, quarter, here, slope, 0.3);
		wide[i] = nearby(at, quarter, here, slope, 1.2);
	}
	imageStore(seen, ivec3(cell, 0), vec4(far[0], far[1], far[2], far[3]));
	imageStore(seen, ivec3(cell, 1), vec4(x[0], x[1], x[2], x[3]));
	imageStore(seen, ivec3(cell, 2), vec4(y[0], y[1], y[2], y[3]));
	imageStore(seen, ivec3(cell, 3), vec4(z[0], z[1], z[2], z[3]));
	imageStore(seen, ivec3(cell, 4), vec4(high[0], high[1], high[2], high[3]));
	imageStore(seen, ivec3(cell, 5), vec4(close[0], close[1], close[2], close[3]));
	imageStore(seen, ivec3(cell, 6), vec4(wide[0], wide[1], wide[2], wide[3]));
}
#endif

#ifdef KNOW
layout(set = 0, binding = 0) uniform sampler2DArray seen;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2DArray known;
// How much sky is left at each point of the land: a share, and how it leans along x, y and z.
layout(set = 0, binding = 1) uniform sampler3D baked;

float open_at(vec3 here, vec3 slope) {
	vec3 at = (now.to_land * vec4(here, 1.0)).xyz + slope * 0.5 - now.corner.xyz;
	vec4 light = textureLod(baked, (at + 0.5) / now.points, 0.0);
	// The middle of the sky that a slope faces, weighed as light falls: a fit, see baked.py.
	float t = max(slope.y, -0.6);
	float side = ((-0.1142 * t + 0.3207) * t - 0.2795) * t + 0.6530;
	float high = (-0.0255 * t + 0.2369) * t + 0.4556;
	float open = light.x + dot(light.yzw, slope * vec3(side, 0.0, side) + vec3(0.0, high, 0.0));
	vec3 edge = min(at, now.points - 1.0 - at);
	float within = clamp(min(edge.x, edge.z) * 0.25 + 1.0, 0.0, 1.0);
	return mix(now.corner.w, clamp(open, 0.0, 1.0), within);
}

void main() {
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(cell, p.size))) {
		return;
	}
	vec4 far = texelFetch(seen, ivec3(cell, 0), 0);
	vec4 x = texelFetch(seen, ivec3(cell, 1), 0);
	vec4 y = texelFetch(seen, ivec3(cell, 2), 0);
	vec4 z = texelFetch(seen, ivec3(cell, 3), 0);
	// Blades and leaves turn every way: there the light is that of the ground they stand on.
	vec4 sum = vec4(0.0);
	for (int i = 0; i < 9; i++) {
		ivec2 at = clamp(cell + ivec2(i % 3, i / 3) - 1, ivec2(0), p.size - 1);
		vec4 there = vec4(lessThan(texelFetch(seen, ivec3(at, 0), 0), vec4(1.245)));
		sum += vec4(dot(texelFetch(seen, ivec3(at, 1), 0), there), dot(texelFetch(seen, ivec3(at, 2), 0), there),
				dot(texelFetch(seen, ivec3(at, 3), 0), there), dot(there, vec4(1.0)));
	}
	float calm = smoothstep(0.4, 0.7, length(sum.xyz) / max(sum.w, 1e-4));
	float open[4];
	for (int i = 0; i < 4; i++) {
		if (far[i] > 1.245) {
			open[i] = 1.0;
			continue;
		}
		vec2 uv = (vec2(min((cell * 2 + ivec2(i & 1, i >> 1)) * 4 + 2, now.whole - 1)) + 0.5) / vec2(now.whole);
		vec3 here = place(uv, 0.5);
		here *= exp2((far[i] + 1.0) * 4.0) / -here.z;
		vec3 lean = mat3(now.to_land) * vec3(x[i], y[i], z[i]) * calm + vec3(0.0, 1.0 - calm, 0.0);
		open[i] = open_at(here, lean / max(length(lean), 1e-6));
	}
	imageStore(known, ivec3(cell, 0), vec4(open[0], open[1], open[2], open[3]));
}
#endif

#ifdef LAYER
layout(set = 0, binding = 0) uniform sampler2DArray from;
#ifdef SKIP
layout(set = 0, binding = 1) uniform sampler2DArray also;
#endif
#if defined(FIRST) || defined(LAST)
layout(set = 0, binding = 1) uniform sampler2DArray known;
#endif
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2DArray to;
layout(set = 0, binding = 3, std430) restrict readonly buffer Weights {
	vec4 weights[4126];
};

vec4 get(ivec2 at, int layer) {
#ifdef UP
	vec4 value = texelFetch(from, ivec3(min(at / 2, textureSize(from, 0).xy - 1), layer), 0);
#else
	vec4 value = texelFetch(from, ivec3(at, layer), 0);
#endif
#ifdef FIRST
	value = layer == IN_LAYERS - 1 ? texelFetch(known, ivec3(at, 0), 0) * 2.0 - 1.0 : value;
#endif
#ifdef SKIP
	value += texelFetch(also, ivec3(at, layer), 0);
#endif
	return value;
}

void main() {
	ivec2 cell = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(cell, p.size))) {
		return;
	}
#ifdef UP
	ivec2 last = p.size - 1;
#else
	ivec2 last = textureSize(from, 0).xy - 1;
#endif
	vec4 sum[OUT_LAYERS];
	for (int o = 0; o < OUT_LAYERS; o++) {
		sum[o] = weights[START + o];
	}
	for (int t = 0; t < SIDE * SIDE; t++) {
		ivec2 at = clamp(cell * STRIDE + ivec2(t % SIDE, t / SIDE) - SIDE / 2, ivec2(0), last);
		for (int i = 0; i < IN_LAYERS; i++) {
			vec4 value = get(at, i);
			for (int o = 0; o < OUT_LAYERS; o++) {
				int w = START + OUT_LAYERS + ((o * SIDE * SIDE + t) * IN_LAYERS + i) * 4;
				sum[o] += mat4(weights[w], weights[w + 1], weights[w + 2], weights[w + 3]) * value;
			}
		}
	}
	for (int o = 0; o < OUT_LAYERS; o++) {
#ifdef RELU
		sum[o] = max(sum[o], vec4(0.0));
#endif
#ifdef LAST
		vec4 base = clamp(texelFetch(known, ivec3(cell, 0), 0), 0.02, 0.98);
		sum[o] += log(base / (1.0 - base));
#endif
#ifdef LAST
		sum[o] = 1.0 / (1.0 + exp(-sum[o]));
#endif
		imageStore(to, ivec3(cell, o), sum[o]);
	}
}
#endif

#ifdef LAY
layout(set = 0, binding = 0) uniform DEPTH depth_now;
layout(set = 0, binding = 1) uniform sampler2DArray guess;
layout(set = 0, binding = 2) uniform sampler2DArray seen;
layout(r8, set = 0, binding = 3) uniform restrict writeonly image2D shade;
layout(rgba16f, set = 0, binding = 4) uniform restrict writeonly image2D glow;

void main() {
	ivec2 at = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(at, p.size))) {
		return;
	}
	float depth = texelFetch(depth_now, at, 0).r;
	vec4 sky = now.sky;
	if (depth <= 0.0) {
		imageStore(shade, at, vec4(1.0));
		imageStore(glow, at, vec4(sky.rgb * sky.a, sky.a));
		return;
	}
	float far = log2(clamp(-place((vec2(at) + 0.5) / vec2(now.whole), depth).z, 0.1, 500.0)) * 0.25 - 1.0;
	vec2 spot = (vec2(at) - 2.0) * 0.25;
	ivec2 corner = ivec2(floor(spot));
	vec2 f = spot - vec2(corner);
	ivec2 last = textureSize(guess, 0).xy * 2 - 1;
	float sum = 0.0;
	float total = 0.0;
	for (int i = 0; i < 4; i++) {
		ivec2 o = ivec2(i & 1, i >> 1);
		ivec2 near = clamp(corner + o, ivec2(0), last);
		ivec2 cell = near / 2;
		vec4 part = vec4(equal(ivec4((near.x & 1) + (near.y & 1) * 2), ivec4(0, 1, 2, 3)));
		vec2 b = mix(1.0 - f, f, vec2(o));
		float w = (b.x * b.y + 0.02) * (exp(-abs(dot(texelFetch(seen, ivec3(cell, 0), 0), part) - far) * 120.0) + 1e-3);
		sum += dot(texelFetch(guess, ivec3(cell, 0), 0), part) * w;
		total += w;
	}
	float open = mix(1.0, pow(clamp(sum / total, 0.0, 1.0), now.power), now.strength);
	imageStore(shade, at, vec4(open));
	imageStore(glow, at, vec4(sky.rgb * sky.a * open, sky.a));
}
#endif
