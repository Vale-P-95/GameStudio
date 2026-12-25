#[compute]
#version 450

// PROTOTYPE - NOT FOR PRODUCTION
// One pass over the source triangles of an object. A triangle out of the frame, turned away or
// hidden a frame ago is dropped; the others get a level for each edge and one for the inside, and
// go in the list of the patch that has that many cuts.
//
// The level of an edge comes only from the edge (its two ends in canonical order, its sagitta) and
// the eye: the two triangles on it find the same number. Sagitta d cut in n pieces leaves d/n^2,
// so with a tolerance of p pixels:  n = sqrt(d_px / p),  level = log2 n, a real number.

layout(local_size_x = 64) in;

layout(set = 0, binding = 0, std430) restrict writeonly buffer Out0 { vec4 v[]; } out0;
layout(set = 0, binding = 1, std430) restrict writeonly buffer Out1 { vec4 v[]; } out1;
layout(set = 0, binding = 2, std430) restrict writeonly buffer Out2 { vec4 v[]; } out2;
layout(set = 0, binding = 3, std430) restrict writeonly buffer Out3 { vec4 v[]; } out3;
layout(set = 0, binding = 4, std430) restrict writeonly buffer Out4 { vec4 v[]; } out4;
layout(set = 0, binding = 5, std430) restrict writeonly buffer Out5 { vec4 v[]; } out5;
layout(set = 0, binding = 6, std430) restrict buffer Cmd0 { uint v[]; } cmd0;
layout(set = 0, binding = 7, std430) restrict buffer Cmd1 { uint v[]; } cmd1;
layout(set = 0, binding = 8, std430) restrict buffer Cmd2 { uint v[]; } cmd2;
layout(set = 0, binding = 9, std430) restrict buffer Cmd3 { uint v[]; } cmd3;
layout(set = 0, binding = 10, std430) restrict buffer Cmd4 { uint v[]; } cmd4;
layout(set = 0, binding = 11, std430) restrict buffer Cmd5 { uint v[]; } cmd5;

layout(set = 1, binding = 0, std140) uniform Look {
	mat4 last_view; // world to the screen of the frame before
	vec4 planes[6]; // outwards normal, distance
	vec4 eye; // w: pixels of a metre at a metre
	vec4 depth_size; // pixels of the depth map, its levels, 0 = no depth to look at
	vec4 tune; // tolerance (px), wanted side of a triangle with relief (px), relief (m), finest level
	vec4 mode; // forced level or -1, 1 = drop what is not seen, 1 = drop what is turned away,
		// metres the eye moved since the depth map
} look;
layout(set = 1, binding = 1) uniform sampler2D far_depth;
layout(set = 1, binding = 2) uniform sampler2D tri_floats;
layout(set = 1, binding = 3) uniform sampler2D tri_halves;

layout(push_constant, std430) uniform Object {
	vec4 row0;
	vec4 row1;
	vec4 row2;
	uvec4 span; // first triangle, how many, number of the object
} object;

const int FLOAT_WIDTH = 4096;
const int HALF_WIDTH = 3072;
// Nothing is measured nearer than this (m).
const float NEAREST = 0.05;
const float DEPTH_NEAREST = 0.3;
// With relief a face may show slopes this much steeper than its own (sine of 40 degrees).
const float RELIEF_SLOPE = 0.64;

vec4 floats_of(int tri, int slot) {
	int at = tri * 4 + slot;
	return texelFetch(tri_floats, ivec2(at % FLOAT_WIDTH, at / FLOAT_WIDTH), 0);
}

vec4 halves_of(int tri, int slot) {
	int at = tri * 12 + slot;
	return texelFetch(tri_halves, ivec2(at % HALF_WIDTH, at / HALF_WIDTH), 0);
}

vec3 to_world(vec3 p) {
	precise vec3 at = vec3(
			dot(object.row0, vec4(p, 1.0)), dot(object.row1, vec4(p, 1.0)), dot(object.row2, vec4(p, 1.0)));
	return at;
}

float gap_to_edge(vec3 a, vec3 b) {
	precise vec3 way = b - a;
	precise float t = clamp(dot(look.eye.xyz - a, way) / max(dot(way, way), 1e-12), 0.0, 1.0);
	precise vec3 off = a + way * t - look.eye.xyz;
	precise float gap = sqrt(dot(off, off));
	return max(gap, NEAREST);
}

float gap_to_face(vec3 a, vec3 b, vec3 c, float edges) {
	vec3 up = cross(b - a, c - a);
	vec3 e = look.eye.xyz;
	bool inside = dot(cross(b - a, e - a), up) >= 0.0 && dot(cross(c - b, e - b), up) >= 0.0
			&& dot(cross(a - c, e - c), up) >= 0.0;
	return inside ? max(abs(dot(e - a, normalize(up))), NEAREST) : edges;
}

// Real level asked by a sagitta and a length (m) seen from `gap`.
float level_of(float sagitta, float side, float gap) {
	precise float scale = look.eye.w / gap;
	precise float level = 0.5 * log2(max(sagitta * scale / look.tune.x, 1.0));
	if (look.tune.z > 0.0) {
		precise float cuts = log2(max(side * scale / look.tune.y, 1.0));
		// Relief smaller than the tolerance needs no triangles.
		precise float need = log2(max(look.tune.z * scale / look.tune.x, 1.0));
		level = max(level, min(cuts, need));
	}
	return min(level, look.tune.w);
}

bool behind(vec3 low_corner, vec3 high_corner) {
	if (look.depth_size.w == 0.0) {
		return false;
	}
	vec2 low = vec2(2.0);
	vec2 high = vec2(-2.0);
	float nearest = 0.0;
	for (int i = 0; i < 8; i++) {
		vec3 corner = mix(low_corner, high_corner, vec3(i & 1, (i >> 1) & 1, (i >> 2) & 1));
		vec4 clip = look.last_view * vec4(corner, 1.0);
		if (clip.w < 0.1) {
			return false;
		}
		vec3 at = clip.xyz / clip.w;
		low = min(low, at.xy);
		high = max(high, at.xy);
		nearest = max(nearest, at.z);
	}
	if (any(lessThan(low, vec2(-1.0))) || any(greaterThan(high, vec2(1.0)))) {
		return false;
	}
	vec2 size = look.depth_size.xy;
	float grow = 1.0 + look.mode.w / DEPTH_NEAREST * look.eye.w;
	vec2 from = clamp((low * 0.5 + 0.5) * size - grow, vec2(0.0), size - 1.0);
	vec2 to = clamp((high * 0.5 + 0.5) * size + grow, vec2(0.0), size - 1.0);
	vec2 span = to - from;
	int level = clamp(int(ceil(log2(max(max(span.x, span.y), 1.0)))), 0, int(look.depth_size.z) - 1);
	ivec2 edge = (ivec2(size) + (1 << level) - 1) / (1 << level) - 1;
	ivec2 a = min(ivec2(from) >> level, edge);
	ivec2 b = min(ivec2(to) >> level, edge);
	float farthest = min(
			min(texelFetch(far_depth, a, level).r, texelFetch(far_depth, b, level).r),
			min(texelFetch(far_depth, ivec2(a.x, b.y), level).r, texelFetch(far_depth, ivec2(b.x, a.y), level).r));
	return nearest < farthest;
}

bool unseen(vec3 a, vec3 b, vec3 c, float grow, float cone) {
	vec3 low = min(a, min(b, c)) - grow;
	vec3 high = max(a, max(b, c)) + grow;
	vec3 middle = (low + high) * 0.5;
	vec3 half_size = (high - low) * 0.5;
	for (int i = 0; i < 6; i++) {
		if (dot(look.planes[i].xyz, middle) - look.planes[i].w > dot(abs(look.planes[i].xyz), half_size)) {
			return true;
		}
	}
	if (look.mode.z > 0.5) {
		// Winding of Godot: the front has its corners clockwise.
		vec3 up = normalize(cross(c - a, b - a));
		float spread = sqrt(max(1.0 - cone * cone, 0.0));
		if (look.tune.z > 0.0) {
			// Sine of the sum of the two angles.
			float relief_cos = sqrt(1.0 - RELIEF_SLOPE * RELIEF_SLOPE);
			cone = cone * relief_cos - spread * RELIEF_SLOPE;
			spread = sqrt(max(1.0 - cone * cone, 0.0));
		}
		vec3 centre = (a + b + c) / 3.0;
		float reach = max(distance(centre, a), max(distance(centre, b), distance(centre, c))) + grow;
		vec3 way = centre - look.eye.xyz;
		// Every normal within the cone points away from an eye anywhere around the face.
		if (cone > 0.0 && dot(way, up) > spread * length(way) + reach) {
			return true;
		}
	}
	return behind(low, high);
}

void main() {
	if (gl_GlobalInvocationID.x >= object.span.y) {
		return;
	}
	int tri = int(object.span.x + gl_GlobalInvocationID.x);
	vec4 f0 = floats_of(tri, 0);
	vec4 f1 = floats_of(tri, 1);
	vec4 f2 = floats_of(tri, 2);
	int flags = int(floats_of(tri, 3).w) & 7;
	vec4 h10 = halves_of(tri, 10);
	vec4 h11 = halves_of(tri, 11);
	vec3 corner[3] = vec3[3](to_world(f0.xyz), to_world(f1.xyz), to_world(f2.xyz));
	float sagitta[3] = float[3](h10.z, h10.w, h11.x);
	float scale = length(vec3(object.row0.y, object.row1.y, object.row2.y));
	if (look.mode.y > 0.5
			&& unseen(corner[0], corner[1], corner[2], h11.z * scale + look.tune.z * 2.0, h11.y)) {
		return;
	}
	float levels[3];
	float inner = 0.0;
	float nearest = 1e20;
	float most = h11.w * scale;
	float widest = 0.0;
	for (int k = 0; k < 3; k++) {
		bool flip = ((flags >> k) & 1) == 1;
		vec3 a = corner[flip ? (k + 1) % 3 : k];
		vec3 b = corner[flip ? k : (k + 1) % 3];
		float gap = gap_to_edge(a, b);
		precise vec3 way = b - a;
		precise float side = sqrt(dot(way, way));
		levels[k] = level_of(sagitta[k] * scale, side, gap);
		inner = max(inner, levels[k]);
		nearest = min(nearest, gap);
		most = max(most, sagitta[k] * scale);
		widest = max(widest, side);
	}
	// The eye may be nearer to the middle of a big triangle than to its edges.
	inner = max(inner, level_of(most, widest, gap_to_face(corner[0], corner[1], corner[2], nearest)));
	if (look.mode.x >= 0.0) {
		levels = float[3](look.mode.x, look.mode.x, look.mode.x);
		inner = look.mode.x;
	}
	uint patch_level = uint(ceil(inner));
	vec4 first = vec4(float(tri), float(object.span.z), levels[0], levels[1]);
	vec4 second = vec4(levels[2], inner, 0.0, 0.0);
	uint at;
	switch (patch_level) {
		case 0u: at = atomicAdd(cmd0.v[1], 1u) * 2u; out0.v[at] = first; out0.v[at + 1u] = second; break;
		case 1u: at = atomicAdd(cmd1.v[1], 1u) * 2u; out1.v[at] = first; out1.v[at + 1u] = second; break;
		case 2u: at = atomicAdd(cmd2.v[1], 1u) * 2u; out2.v[at] = first; out2.v[at + 1u] = second; break;
		case 3u: at = atomicAdd(cmd3.v[1], 1u) * 2u; out3.v[at] = first; out3.v[at + 1u] = second; break;
		case 4u: at = atomicAdd(cmd4.v[1], 1u) * 2u; out4.v[at] = first; out4.v[at + 1u] = second; break;
		default: at = atomicAdd(cmd5.v[1], 1u) * 2u; out5.v[at] = first; out5.v[at + 1u] = second; break;
	}
}
