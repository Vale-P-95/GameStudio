// PROTOTYPE - NOT FOR PRODUCTION
// Places a vertex of a patch on its source triangle. Include after `surface_height`; call
// refine() in vertex() of a shader with render_mode skip_vertex_transform.
//
// Why there are no cracks: a vertex on the rim of a patch reads only what belongs to the edge
// (copied bit by bit in both records), walks it from the same end, and goes through the same line
// of code (`edge_step`) whichever triangle or patch it belongs to.
// Why there are no pops: a vertex born at level L starts in the middle of its two parents and
// goes to its place as the real level goes from L-1 to L.

uniform highp sampler2D tri_floats : filter_nearest, repeat_disable;
uniform highp sampler2D tri_halves : filter_nearest, repeat_disable;
uniform highp sampler2D object_rows : filter_nearest, repeat_disable;
uniform highp sampler2D seam_rows : filter_nearest, repeat_disable;
uniform vec3 refine_eye;
// Pixels of a metre at a metre; wanted side of a triangle (px).
uniform float refine_focal = 600.0;
uniform float refine_side = 8.0;
// Off: vertices jump to their place at once (only to show the pops).
uniform bool refine_morph = true;

const int FLOAT_WIDTH = 4096;
const int HALF_WIDTH = 3072;
const int SEAM_WIDTH = 4095;

struct Tri {
	vec3 p[3];
	vec2 uv[3];
	vec3 bend[6];
	vec3 normal[3];
	vec3 push[3];
	float room[3];
	vec2 own_uv[3];
	vec4 edge_uv[3];
	int flips;
	int seam_edges;
	bool seams;
	float levels[3];
	float inner;
	mat4 model;
	float scale;
};

vec4 tri_f(int tri, int slot) {
	int at = tri * 4 + slot;
	return texelFetch(tri_floats, ivec2(at % FLOAT_WIDTH, at / FLOAT_WIDTH), 0);
}

vec4 tri_h(int tri, int slot) {
	int at = tri * 12 + slot;
	return texelFetch(tri_halves, ivec2(at % HALF_WIDTH, at / HALF_WIDTH), 0);
}

vec3 from_oct(vec2 e) {
	vec3 v = vec3(e, 1.0 - abs(e.x) - abs(e.y));
	float t = max(-v.z, 0.0);
	v.x += v.x >= 0.0 ? -t : t;
	v.y += v.y >= 0.0 ? -t : t;
	return normalize(v);
}

// How far on its way is a vertex of the finest level needed by `level`. A straight weight would
// leave 25% more error than asked in between; this keeps the error at the tolerance.
float way_done(float level) {
	if (!refine_morph || level <= 0.0) {
		return 1.0;
	}
	float x = level - (ceil(level) - 1.0);
	return (1.0 - exp2(-2.0 * x)) / 0.75;
}

vec3 pushed(vec3 at, vec3 way, vec2 uv, float room, mat4 model, float scale) {
	float gap = distance((model * vec4(at, 1.0)).xyz, refine_eye);
	float lod = log2(max(max(room * scale, refine_side * gap / refine_focal), 1e-5));
	return at + way * (surface_height(uv, at, lod) / scale);
}

// Point j of the n+1 along an edge, a and b being its ends in canonical order.
vec3 edge_step(const in Tri tri, int k, int a, int b, int j, int n) {
	float t = float(j) / float(n);
	float s = 1.0 - t;
	vec3 at = tri.p[a] * s + tri.p[b] * t;
	at += tri.bend[k * 2] * (3.0 * t * s * s) + tri.bend[k * 2 + 1] * (3.0 * t * t * s);
	float room = tri.room[a] * s + tri.room[b] * t;
	vec3 way = normalize(tri.push[a] * s + tri.push[b] * t)
			* (length(tri.push[a]) * s + length(tri.push[b]) * t);
	vec2 uv = tri.uv[a] * s + tri.uv[b] * t;
#ifndef BREAK_SEAMS
	if (tri.seams) {
		if (j == 0) {
			uv = tri.own_uv[a];
		} else if (j == n) {
			uv = tri.own_uv[b];
		} else if (((tri.seam_edges >> k) & 1) == 1) {
			uv = tri.edge_uv[k].xy * s + tri.edge_uv[k].zw * t;
		}
	}
#endif
	return pushed(at, way, uv, room, tri.model, tri.scale);
}

// Vertex `step_at` of `cuts` on edge k: slides to the nearest point the edge really has.
vec3 on_edge(const in Tri tri, int k, int step_at, int cuts, out vec3 bary) {
	bool flip = ((tri.flips >> k) & 1) == 1;
	int next = (k + 1) % 3;
	int a = flip ? next : k;
	int b = flip ? k : next;
	int from_a = flip ? cuts - step_at : step_at;
	float level = tri.levels[k];
	int n = 1 << int(ceil(level));
	int j = (from_a * n * 2 + cuts) / (cuts * 2);
	// No index that varies into a vector: the shader optimiser of the engine cannot read it.
	float along = float(j) / float(n);
	along = flip ? 1.0 - along : along;
	bary = k == 0 ? vec3(1.0 - along, along, 0.0)
			: (k == 1 ? vec3(0.0, 1.0 - along, along) : vec3(along, 0.0, 1.0 - along));
	vec3 at = edge_step(tri, k, a, b, j, n);
	if (n > 1 && (j & 1) == 1) {
		vec3 before = edge_step(tri, k, a, b, j - 1, n);
		vec3 after = edge_step(tri, k, a, b, j + 1, n);
		at = mix((before + after) * 0.5, at, way_done(level));
	}
	return at;
}

vec3 inside(const in Tri tri, vec3 b) {
	vec3 at = tri.p[0] * b.x + tri.p[1] * b.y + tri.p[2] * b.z;
	float part[3] = float[3](b.x, b.y, b.z);
	vec3 middle = vec3(0.0);
	for (int k = 0; k < 3; k++) {
		int flip = (tri.flips >> k) & 1;
		vec3 near = tri.bend[k * 2 + flip];
		vec3 far = tri.bend[k * 2 + 1 - flip];
		float u = part[k];
		float v = part[(k + 1) % 3];
		at += near * (3.0 * u * u * v) + far * (3.0 * u * v * v);
		middle += near + far;
	}
	at += middle * (1.5 * b.x * b.y * b.z);
	vec3 way = normalize(tri.normal[0] * b.x + tri.normal[1] * b.y + tri.normal[2] * b.z);
	vec2 uv = tri.uv[0] * b.x + tri.uv[1] * b.y + tri.uv[2] * b.z;
	float room = tri.room[0] * b.x + tri.room[1] * b.y + tri.room[2] * b.z;
	return pushed(at, way, uv, room, tri.model, tri.scale);
}

vec3 patch_point(const in Tri tri, int i, int j, int cuts, out vec3 bary) {
	int k = cuts - i - j;
	if (j == 0) {
		return on_edge(tri, 0, i, cuts, bary);
	}
	if (k == 0) {
		return on_edge(tri, 1, j, cuts, bary);
	}
	if (i == 0) {
		return on_edge(tri, 2, cuts - j, cuts, bary);
	}
	bary = vec3(float(k), float(i), float(j)) / float(cuts);
	return inside(tri, bary);
}

// grid: whole coordinates of the vertex in the patch and level of the patch (VERTEX).
// packed: MODEL_MATRIX; the instance is two rows of four floats, not a transform.
void refine(vec3 grid, mat4 packed, mat4 view, out vec3 vertex, out vec3 normal, out vec3 tangent,
		out vec3 binormal, out vec2 uv, out int object) {
	Tri tri;
	int id = int(packed[0][0] + 0.5);
	object = int(packed[1][0] + 0.5);
	tri.levels[0] = packed[2][0];
	tri.levels[1] = packed[3][0];
	tri.levels[2] = packed[0][1];
	tri.inner = packed[1][1];
	vec4 r0 = texelFetch(object_rows, ivec2(0, object), 0);
	vec4 r1 = texelFetch(object_rows, ivec2(1, object), 0);
	vec4 r2 = texelFetch(object_rows, ivec2(2, object), 0);
	tri.model = transpose(mat4(r0, r1, r2, vec4(0.0, 0.0, 0.0, 1.0)));
	tri.scale = length(tri.model[1].xyz);
	vec4 f0 = tri_f(id, 0);
	vec4 f1 = tri_f(id, 1);
	vec4 f2 = tri_f(id, 2);
	vec4 f3 = tri_f(id, 3);
	tri.p[0] = f0.xyz;
	tri.p[1] = f1.xyz;
	tri.p[2] = f2.xyz;
	tri.uv[0] = vec2(f0.w, f1.w);
	tri.uv[1] = vec2(f2.w, f3.x);
	tri.uv[2] = f3.yz;
	int flags = int(f3.w + 0.5);
	tri.flips = flags & 7;
	tri.seam_edges = (flags >> 3) & 7;
	int row = flags >> 6;
	tri.seams = row > 0;
	vec4 h0 = tri_h(id, 0);
	vec4 h1 = tri_h(id, 1);
	vec4 h2 = tri_h(id, 2);
	vec4 h3 = tri_h(id, 3);
	vec4 h4 = tri_h(id, 4);
	vec4 h5 = tri_h(id, 5);
	tri.bend[0] = h0.xyz;
	tri.bend[1] = vec3(h0.w, h1.xy);
	tri.bend[2] = vec3(h1.zw, h2.x);
	tri.bend[3] = h2.yzw;
	tri.bend[4] = h3.xyz;
	tri.bend[5] = vec3(h3.w, h4.xy);
	tri.normal[0] = from_oct(h4.zw);
	tri.normal[1] = from_oct(h5.xy);
	tri.normal[2] = from_oct(h5.zw);
	vec4 h6 = tri_h(id, 6);
	vec4 h7 = tri_h(id, 7);
	vec4 h8 = tri_h(id, 8);
	tri.push[0] = h6.xyz;
	tri.push[1] = h7.xyz;
	tri.push[2] = h8.xyz;
	tri.room[0] = h6.w;
	tri.room[1] = h7.w;
	tri.room[2] = h8.w;
	if (tri.seams) {
		vec4 s0 = texelFetch(seam_rows, ivec2((row * 5 - 5) % SEAM_WIDTH, (row * 5 - 5) / SEAM_WIDTH), 0);
		vec4 s1 = texelFetch(seam_rows, ivec2((row * 5 - 4) % SEAM_WIDTH, (row * 5 - 4) / SEAM_WIDTH), 0);
		vec4 s2 = texelFetch(seam_rows, ivec2((row * 5 - 3) % SEAM_WIDTH, (row * 5 - 3) / SEAM_WIDTH), 0);
		vec4 s3 = texelFetch(seam_rows, ivec2((row * 5 - 2) % SEAM_WIDTH, (row * 5 - 2) / SEAM_WIDTH), 0);
		vec4 s4 = texelFetch(seam_rows, ivec2((row * 5 - 1) % SEAM_WIDTH, (row * 5 - 1) / SEAM_WIDTH), 0);
		tri.own_uv[0] = s0.xy;
		tri.own_uv[1] = s0.zw;
		tri.own_uv[2] = s1.xy;
		tri.edge_uv[0] = vec4(s1.zw, s2.xy);
		tri.edge_uv[1] = vec4(s2.zw, s3.xy);
		tri.edge_uv[2] = vec4(s3.zw, s4.xy);
	}
	int i = int(grid.x + 0.5);
	int j = int(grid.y + 0.5);
	int cuts = 1 << int(grid.z + 0.5);
	vec3 bary;
	vec3 at = patch_point(tri, i, j, cuts, bary);
	bool rim = i == 0 || j == 0 || i + j == cuts;
	if (!rim && ((i | j) & 1) == 1) {
		// Its two parents in the patch before: along a side or along the slant.
		int di = i & 1;
		int dj = (j & 1) == 1 ? (di == 1 ? -1 : 1) : 0;
		vec3 bary_a;
		vec3 bary_b;
		vec3 mean = patch_point(tri, i - di, j - dj, cuts, bary_a);
		mean = (mean + patch_point(tri, i + di, j + dj, cuts, bary_b)) * 0.5;
		float done = way_done(tri.inner);
		at = mix(mean, at, done);
		bary = mix((bary_a + bary_b) * 0.5, bary, done);
	}
	mat4 model_view = view * tri.model;
	vertex = (model_view * vec4(at, 1.0)).xyz;
	uv = tri.uv[0] * bary.x + tri.uv[1] * bary.y + tri.uv[2] * bary.z;
	mat3 turn = mat3(model_view);
	// Cofactors: right for uneven scale too, up to a length that the fragment takes away.
	mat3 up = mat3(cross(turn[1], turn[2]), cross(turn[2], turn[0]), cross(turn[0], turn[1]));
	normal = up * (tri.normal[0] * bary.x + tri.normal[1] * bary.y + tri.normal[2] * bary.z)
			/ (tri.scale * tri.scale);
#ifdef REFINE_TANGENTS
	vec4 h9 = tri_h(id, 9);
	vec4 h10 = tri_h(id, 10);
	vec3 side = from_oct(vec2(h9.x, abs(h9.y) * 2.0 - 1.0)) * bary.x
			+ from_oct(vec2(h9.z, abs(h9.w) * 2.0 - 1.0)) * bary.y
			+ from_oct(vec2(h10.x, abs(h10.y) * 2.0 - 1.0)) * bary.z;
	tangent = turn * side / tri.scale;
	binormal = cross(normal, tangent) * sign(h9.y);
#else
	tangent = vec3(1.0, 0.0, 0.0);
	binormal = vec3(0.0, 1.0, 0.0);
#endif
}
