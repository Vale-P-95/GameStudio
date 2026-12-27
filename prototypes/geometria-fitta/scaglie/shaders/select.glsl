#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Chooses, root by root, which elements stand on the surface this frame, how far each has grown
// out of it and with which of the three meshes it is drawn. See README for the formulas.

layout(local_size_x = 64) in;

struct Vertex {
	float x, y, z;
	uint normal, uv, bones, weights_xy, weights_zw;
};

layout(set = 0, binding = 0, std430) restrict readonly buffer Vertices { Vertex v[]; } vertices;
layout(set = 0, binding = 1, std430) restrict readonly buffer Skinned { vec4 v[]; } skinned;
layout(set = 0, binding = 2, std430) restrict readonly buffer Indices { uint v[]; } indices;
layout(set = 0, binding = 3, std430) restrict readonly buffer Anchors { uvec4 v[]; } anchors;
layout(set = 0, binding = 4, std430) restrict readonly buffer Frame { vec4 row[]; } frame;
layout(set = 0, binding = 5, std430) restrict writeonly buffer Out0 { vec4 v[]; } out0;
layout(set = 0, binding = 6, std430) restrict writeonly buffer Out1 { vec4 v[]; } out1;
layout(set = 0, binding = 7, std430) restrict writeonly buffer Out2 { vec4 v[]; } out2;
layout(set = 0, binding = 8, std430) restrict buffer Cmd0 { uint v[]; } cmd0;
layout(set = 0, binding = 9, std430) restrict buffer Cmd1 { uint v[]; } cmd1;
layout(set = 0, binding = 10, std430) restrict buffer Cmd2 { uint v[]; } cmd2;

// What only the shadows see: not culled by the camera, one coarse mesh.
layout(set = 0, binding = 11, std430) restrict writeonly buffer Out3 { vec4 v[]; } out3;
layout(set = 0, binding = 12, std430) restrict buffer Cmd3 { uint v[]; } cmd3;

layout(set = 1, binding = 0, std140) uniform View {
	vec4 last[3]; // rows: world to the eye of the frame before
	vec4 lens; // of that frame: x and y scale, x and y shift
	vec4 planes[6]; // outwards normal, distance
	vec4 eye; // w: pixels covered by a metre at a metre
	vec4 depth; // size of the depth map, its levels, 1 = there is one
	vec4 grow; // pixels where growth starts and ends, pixels where the first and second mesh start
	vec4 tune; // metres the eye moved since the depth map, share of size felt face on, 0, mode
	vec4 shape; // clearance, overlap, flex, highest point of the element
	vec4 stretch; // limits of the stretch, width of the morph, random part of the length
	vec4 turn; // depth of what is m metres ahead: x + y / m
	uvec4 room; // instances each list can hold
} view;
layout(set = 1, binding = 1) uniform sampler2D far_depth;

layout(push_constant, std430) uniform Push { uint count; uint close; vec2 uv_low; vec2 uv_size; float drift; float closed; float cells; float shadows; float reach; float pad; } push;

const float MODE_ALL = 1.0; // the reference: every element, whole, with its finest mesh
const float MODE_SNAP = 2.0; // the usual switch, to measure what the growth buys
const float NEAR = 0.05; // nothing solid stands closer than this to the eye (m)
const vec2 CREASE = vec2(0.3, 0.65); // stretch of the skin (1 = rest) under which scales lie flat, and stand whole
const vec2 TORN = vec2(2.0, 3.0); // the same for a skin pulled wide
const float LIFT_STEP = 8.0 / 255.0;

// The same as AnchorSeeder.chance.
float chance(uint n) {
	n = (n ^ 61u) ^ (n >> 16);
	n *= 9u;
	n ^= n >> 4;
	n *= 0x27d4eb2du;
	n ^= n >> 15;
	return float(n & 0xffffu) / 65535.0;
}

// Farthest (x) and nearest (y) depth of the last frame between two corners, in pixels.
vec2 depth_between(vec2 from, vec2 to) {
	vec2 size = view.depth.xy;
	from = clamp(from, vec2(0.0), size - 1.0);
	to = clamp(to, vec2(0.0), size - 1.0);
	vec2 span = to - from;
	int level = clamp(int(ceil(log2(max(max(span.x, span.y), 1.0)))), 0, int(view.depth.z) - 1);
	ivec2 edge = (ivec2(size) + (1 << level) - 1) / (1 << level) - 1;
	ivec2 a = min(ivec2(from) >> level, edge);
	ivec2 b = min(ivec2(to) >> level, edge);
	vec2 one = texelFetch(far_depth, a, level).rg;
	vec2 two = texelFetch(far_depth, b, level).rg;
	vec2 three = texelFetch(far_depth, ivec2(a.x, b.y), level).rg;
	vec2 four = texelFetch(far_depth, ivec2(b.x, a.y), level).rg;
	return vec2(min(min(one.x, two.x), min(three.x, four.x)), max(max(one.y, two.y), max(three.y, four.y)));
}

// Pixels that what stands at this depth can shift by, for the way the eye made since then.
float shift_at(float depth) {
	float metres = max(view.turn.y / max(depth - view.turn.x, 1e-7) - view.tune.x, NEAR);
	return view.tune.x * abs(view.lens.y) * 0.5 * view.depth.y / metres;
}

// Least and greatest slope (across over ahead) at which a ball is seen, exactly: the two tangents.
vec2 seen_between(float across, float ahead, float radius) {
	float t = sqrt(across * across + ahead * ahead - radius * radius);
	return vec2((t * across - radius * ahead) / (t * ahead + radius * across),
			(t * across + radius * ahead) / (t * ahead - radius * across));
}

// Wholly behind what the last frame showed, whatever the eye did since. The margin starts from the
// nearest thing of the whole frame, then is taken again from the nearest thing within it.
bool hidden(vec3 middle, float radius) {
	if (view.depth.w == 0.0) {
		return false;
	}
	vec4 p = vec4(middle, 1.0);
	vec3 ball = vec3(dot(view.last[0], p), dot(view.last[1], p), -dot(view.last[2], p));
	if (ball.z < radius + 0.1) {
		return false;
	}
	vec2 x = seen_between(ball.x, ball.z, radius) * view.lens.x - view.lens.z;
	vec2 y = seen_between(ball.y, ball.z, radius) * view.lens.y - view.lens.w;
	vec2 low = vec2(x.x, min(y.x, y.y));
	vec2 high = vec2(x.y, max(y.x, y.y));
	if (any(lessThan(low, vec2(-1.0))) || any(greaterThan(high, vec2(1.0)))) {
		return false;
	}
	vec2 from = (low * 0.5 + 0.5) * view.depth.xy - 1.0;
	vec2 to = (high * 0.5 + 0.5) * view.depth.xy + 1.0;
	float nearest = view.turn.x + view.turn.y / (ball.z - radius);
	if (nearest >= depth_between(from, to).x) {
		return false;
	}
	float grow = 0.0;
	if (view.tune.x > 0.0) {
		grow = shift_at(texelFetch(far_depth, ivec2(0), int(view.depth.z) - 1).g);
		for (int i = 0; i < 2; i++) {
			grow = min(grow, shift_at(depth_between(from - grow, to + grow).y));
		}
	}
	if (any(lessThan(from - grow, vec2(0.0))) || any(greaterThan(to + grow, view.depth.xy))) {
		return false; // it may come in from the side
	}
	return nearest < depth_between(from - grow, to + grow).x;
}

vec3 to_world(vec3 p) {
	vec4 q = vec4(p, 1.0);
	return vec3(dot(frame.row[0], q), dot(frame.row[1], q), dot(frame.row[2], q));
}

vec3 turn(vec3 n) {
	// Hosts may be scaled evenly, not squeezed.
	return normalize(vec3(dot(frame.row[0].xyz, n), dot(frame.row[1].xyz, n), dot(frame.row[2].xyz, n)));
}

void main() {
	if (push.close == 1u) {
		// The counts of full lists went past the room: what did not fit was sent on already.
		if (gl_GlobalInvocationID.x == 0u) {
			cmd0.v[1] = min(cmd0.v[1], view.room.x);
			cmd1.v[1] = min(cmd1.v[1], view.room.y);
			cmd2.v[1] = min(cmd2.v[1], view.room.z);
			cmd3.v[1] = min(cmd3.v[1], view.room.w);
		}
		return;
	}
	uint id = gl_GlobalInvocationID.x;
	if (id >= push.count) {
		return;
	}
	uvec4 anchor = anchors.v[id];
	uint tri = (anchor.x & 0xffffffu) * 3u;
	vec2 bc = unpackUnorm2x16(anchor.y);
	vec3 inside = vec3(1.0 - bc.x - bc.y, bc);
	uvec3 corner = uvec3(indices.v[tri], indices.v[tri + 1u], indices.v[tri + 2u]);
	vec3 p0 = to_world(skinned.v[corner.x * 2u].xyz);
	vec3 p1 = to_world(skinned.v[corner.y * 2u].xyz);
	vec3 p2 = to_world(skinned.v[corner.z * 2u].xyz);
	float scale = length(vec3(frame.row[0].x, frame.row[1].x, frame.row[2].x));
	vec2 size = unpackHalf2x16(anchor.w) * scale; // length, width
	vec3 root = p0 * inside.x + p1 * inside.y + p2 * inside.z;
	float mode = view.tune.w;
	bool all = mode == MODE_ALL;

	vec3 to_eye = view.eye.xyz - root;
	float away = max(length(to_eye), 1e-3);
	// Measured before the random difference: neighbours grow together, or a lower row would stand
	// over the upper one and show its covered, dark part.
	float pixels = size.x * view.eye.w / away;
	if (!all && pixels <= view.grow.x) {
		return;
	}
	size.x *= 1.0 + view.stretch.w * (chance(id) * 2.0 - 1.0);
	float lift = float(anchor.x >> 24) * LIFT_STEP;
	float radius = size.x * max(1.0, 0.5 + view.shape.w * lift) + size.y * 0.5;
	bool painted = push.cells >= 0.0; // the outline comes from the paint: the root is the middle
	vec3 e1 = p1 - p0;
	vec3 e2 = p2 - p0;
	vec2 ab = unpackHalf2x16(anchor.z);
	vec3 along = e1 * ab.x + e2 * ab.y;
	float pulled = max(length(along), 1e-6);
	if (painted) {
		// The farthest point of the widest outline, moved by the skin that stretches.
		radius = size.x * (push.reach * clamp(pulled / scale, 1.0, view.stretch.y) + view.shape.w * lift);
	}
	bool in_view = true;
	for (int i = 0; i < 6 && !all; i++) {
		in_view = in_view && dot(view.planes[i].xyz, root) - view.planes[i].w <= radius;
	}
	if (!in_view && push.shadows == 0.0) {
		return;
	}
	vec3 n0 = turn(skinned.v[corner.x * 2u + 1u].xyz);
	vec3 n1 = turn(skinned.v[corner.y * 2u + 1u].xyz);
	vec3 n2 = turn(skinned.v[corner.z * 2u + 1u].xyz);
	vec3 n = normalize(n0 * inside.x + n1 * inside.y + n2 * inside.z);

	// The direction is written along the edges: on the bent skin it bends and stretches with them.
	float stretch = clamp(pulled / scale, view.stretch.x, view.stretch.y);
	vec3 dir = normalize(along - n * dot(along, n));
	vec3 side = cross(n, dir);
	float g11 = dot(e1, e1);
	float g12 = dot(e1, e2);
	float g22 = dot(e2, e2);
	vec2 on = vec2(dot(side, e1), dot(side, e2));
	vec2 cd = vec2(on.x * g22 - on.y * g12, on.y * g11 - on.x * g12) / max(g11 * g22 - g12 * g12, 1e-16);
	// How fast the normal turns along and across: the curvature under the element.
	vec3 dn1 = n1 - n0;
	vec3 dn2 = n2 - n0;
	float bend_along = dot(dn1 * ab.x + dn2 * ab.y, along) / (pulled * pulled);
	float bend_across = dot(dn1 * cd.x + dn2 * cd.y, side);
	bend_along = clamp(bend_along * size.x, -1.2, 1.2);
	bend_across = clamp(bend_across * size.y * size.y / size.x, -1.5, 1.5);

	// Each leans on the row beneath: when the skin shortens the rows close up and it stands up.
	float tilt = view.shape.x * view.shape.y / stretch * lift;

	vec3 sight = to_eye / away;
	float facing = dot(n, sight);
	if (!all && in_view) {
		// On a closed body, what is past the outline by more than its own height is hidden by the
		// body: a height h over a curvature k shows until the normal turns by sqrt(2 h k).
		float roundness = max(max(bend_along, bend_across * size.x * size.x / (size.y * size.y)), 0.0);
		float show = 0.1 + sqrt(2.0 * view.shape.w * lift * roundness) + max(bend_along, 0.0) + radius / away;
		if (push.closed > 0.0 && facing < -show) {
			in_view = false;
		}
		vec3 middle = painted ? root : root + dir * size.x * 0.5;
		in_view = in_view && !hidden(middle, radius * (painted ? 1.0 : 0.6) + push.drift);
	}
	if (!in_view && push.shadows == 0.0) {
		return;
	}

	// On the outline the relief is what one sees; face on, the normal map says nearly the same.
	float felt = pixels * mix(1.0, view.tune.y, smoothstep(0.15, 0.7, abs(facing)));
	float grown = smoothstep(view.grow.x, view.grow.y, felt);
	if (painted) {
		// In the crease of a joint the skin folds flat: there the scale lies back into it.
		float across = length(e1 * cd.x + e2 * cd.y) / scale;
		vec2 pull = vec2(min(pulled / scale, across), max(pulled / scale, across));
		grown *= smoothstep(CREASE.x, CREASE.y, pull.x) * (1.0 - smoothstep(TORN.x, TORN.y, pull.y));
	}
	uint level = pixels >= view.grow.z ? 0u : (pixels >= view.grow.w ? 1u : 2u);
	float start = level == 0u ? view.grow.z : view.grow.w;
	float morph = level == 2u ? 0.0 : 1.0 - smoothstep(1.0, view.stretch.z, pixels / start);
	if (all) {
		grown = 1.0;
		level = 0u;
		morph = 0.0;
	} else if (mode == MODE_SNAP) {
		grown = step((view.grow.x + view.grow.y) * 0.5, felt);
		morph = 0.0;
	}
	if (grown <= 0.0) {
		return;
	}

	vec2 uv0 = push.uv_low + unpackUnorm2x16(vertices.v[corner.x].uv) * push.uv_size;
	vec2 uv1 = push.uv_low + unpackUnorm2x16(vertices.v[corner.y].uv) * push.uv_size;
	vec2 uv2 = push.uv_low + unpackUnorm2x16(vertices.v[corner.z].uv) * push.uv_size;
	vec2 uv = uv0 * inside.x + uv1 * inside.y + uv2 * inside.z;
	// The colour stays on the skin that slides beneath: lengths are measured on the bent surface.
	vec2 uv_along = ((uv1 - uv0) * ab.x + (uv2 - uv0) * ab.y) * size.x / pulled;
	vec2 uv_across = ((uv1 - uv0) * cd.x + (uv2 - uv0) * cd.y) * size.y;

	float aspect = size.y / size.x;
	mat3 basis = mat3(side, n, dir) * size.x;
	vec4 packed[5];
	packed[0] = vec4(basis[0].x, basis[1].x, basis[2].x, root.x);
	packed[1] = vec4(basis[0].y, basis[1].y, basis[2].y, root.y);
	packed[2] = vec4(basis[0].z, basis[1].z, basis[2].z, root.z);
	packed[3] = vec4(grown, morph, tilt, floor(aspect * 256.0) + lift / 16.0);
	packed[4] = vec4(
			uintBitsToFloat(packHalf2x16(uv)),
			uintBitsToFloat(packHalf2x16(vec2(bend_along, bend_across))),
			uintBitsToFloat(packHalf2x16(uv_along)),
			uintBitsToFloat(packHalf2x16(uv_across)));
	if (painted) {
		// The element covers its painted cell however the skin stretches.
		float mean = sqrt(size.x * size.y);
		vec3 wide = e1 * cd.x + e2 * cd.y;
		basis = mat3(side * mean * clamp(length(wide) / scale, view.stretch.x, view.stretch.y), n * mean, dir * mean * stretch);
		packed[0] = vec4(basis[0].x, basis[1].x, basis[2].x, root.x);
		packed[1] = vec4(basis[0].y, basis[1].y, basis[2].y, root.y);
		packed[2] = vec4(basis[0].z, basis[1].z, basis[2].z, root.z);
		packed[3] = vec4(grown, morph, lift, push.cells + float(id));
		packed[4] = vec4(size.y / mean * 0.5, size.x / mean * 0.5, 0.0, 0.0);
	}
	if (push.shadows > 0.0) {
		uint shade = atomicAdd(cmd3.v[1], 1u);
		if (shade < view.room.w) {
			for (uint i = 0u; i < 5u; i++) {
				out3.v[shade * 5u + i] = packed[i];
			}
			// The coarse mesh is already itself.
			out3.v[shade * 5u + 3u] = vec4(grown, 0.0, packed[3].zw);
		}
		if (!in_view) {
			return;
		}
	}

	uint at = 0u;
	if (level == 0u) {
		at = atomicAdd(cmd0.v[1], 1u);
		if (at >= view.room.x) {
			level = 1u;
			packed[3].y = 0.0;
		}
	}
	if (level == 1u) {
		at = atomicAdd(cmd1.v[1], 1u);
		if (at >= view.room.y) {
			level = 2u;
			packed[3].y = 0.0;
		}
	}
	if (level == 2u) {
		at = atomicAdd(cmd2.v[1], 1u);
		if (at >= view.room.z) {
			return;
		}
	}

	at *= 5u;
	for (uint i = 0u; i < 5u; i++) {
		if (level == 0u) {
			out0.v[at + i] = packed[i];
		} else if (level == 1u) {
			out1.v[at + i] = packed[i];
		} else {
			out2.v[at + i] = packed[i];
		}
	}
}
