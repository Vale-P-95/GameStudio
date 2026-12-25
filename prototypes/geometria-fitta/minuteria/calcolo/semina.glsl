#[compute]
#version 450
// PROTOTYPE - NOT FOR PRODUCTION

// Second pass: one invocation a cell. Decides from the place alone whether something lies there,
// which shape, how large and how it rests; then, from the eye, how much of it has grown and which
// mesh draws it. Nothing is stored between frames: the same cell always gives the same thing.

#include "comune.glslinc"

layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 1, binding = 0, std430) restrict readonly buffer Squares { ivec2 v[]; } squares;
layout(set = 1, binding = 1, std430) restrict buffer Counts { uint v[]; } counts;
layout(r32ui, set = 1, binding = 2) uniform restrict uimage2D shade;
layout(set = 2, binding = 0, std430) restrict writeonly buffer Out0 { vec4 v[]; } out0;
layout(set = 2, binding = 1, std430) restrict writeonly buffer Out1 { vec4 v[]; } out1;
layout(set = 2, binding = 2, std430) restrict writeonly buffer Out2 { vec4 v[]; } out2;
layout(set = 2, binding = 3, std430) restrict writeonly buffer Out3 { vec4 v[]; } out3;
layout(set = 2, binding = 4, std430) restrict writeonly buffer OutShadow { vec4 v[]; } out_shadow;
layout(push_constant, std430) uniform Push {
	int kind;
	int start;
	int pad0;
	int pad1;
	uvec4 rooms;
	uint shadow_room;
	uint pad2;
	uint pad3;
	uint pad4;
} push;

const int ROCK = 0;
const int STONE = 1;
const int GRIT = 2;
const int FINE = 3;
const int CLOD = 4;
const int BARK = 5;
const int TWIG = 6;
const int LEAF = 7;
const int LEAF_TOP = 8;
const int CLOVER = 9;
// A big stone gathers small things up to this far from its side (m).
const float SKIRT = 0.24;
const float FREE_METRES = 2.0;
const float SHADE_UNIT = 1024.0;
const int SHADE_REACH = 9;

uvec4 pcg(uvec4 v) {
	v = v * 1664525u + 1013904223u;
	v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
	v ^= v >> 16u;
	v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
	return v;
}
vec4 chance(ivec2 cell, int kind, int salt) {
	return vec4(pcg(uvec4(cell.x, cell.y, kind, salt)) >> 8u) / 16777216.0;
}
float wash(vec2 p, int salt) {
	ivec2 i = ivec2(floor(p));
	vec2 f = p - vec2(i);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(chance(i, 90, salt).x, chance(i + ivec2(1, 0), 90, salt).x, f.x),
			mix(chance(i + ivec2(0, 1), 90, salt).x, chance(i + 1, 90, salt).x, f.x), f.y);
}
// Broken things follow a power law: many small, few large (Turcotte's fragmentation).
float broken(float u, vec4 grid) {
	return grid.y * pow(1.0 - u * (1.0 - pow(grid.y / grid.z, grid.w)), -1.0 / grid.w);
}

float rock_density(vec2 p, vec4 mask) {
	float group = smoothstep(0.42, 0.8, wash(p * 0.45, 3));
	// On a path only a few are left, too deep to be dug out; more along its border.
	float border = 4.0 * mask.r * (1.0 - mask.r);
	return (0.09 + 0.45 * group) * (1.0 - 0.45 * mask.r) * (1.0 - 0.35 * mask.g) + 0.10 * border + 0.17 * mask.r;
}

// x, z, radius on the ground (0 = none) of the big stone of a cell.
vec3 rock_in(ivec2 cell) {
	Kind kind = frame.kinds[ROCK];
	vec4 a = chance(cell, ROCK, 0);
	vec2 p = (vec2(cell) + 0.5 + (a.xy - 0.5) * 0.74) * kind.grid.x;
	vec4 mask = textureLod(mask_map, on_map(p), 0.0);
	float size = broken(chance(cell, ROCK, 1).x, kind.grid);
	if (a.z >= rock_density(p, mask) || mask.a * FREE_METRES < size * 0.55) {
		return vec3(p, 0.0);
	}
	return vec3(p, size * 0.5);
}

// A big stone pushes small things aside: a disc of radius (r + skirt) is squeezed in the ring
// around the stone, denser at its foot. Returns the way out and how near its side (1 = touching).
// `near`: 1 at the foot of the stone, 0 at the end of its skirt.
vec3 step_aside(inout vec2 p, float half_size, out float near) {
	near = 0.0;
	float wide = frame.kinds[ROCK].grid.x;
	ivec2 corner = ivec2(floor(p / wide - 0.5));
	vec3 lean = vec3(0.0);
	for (int i = 0; i < 4; i++) {
		vec3 rock = rock_in(corner + ivec2(i & 1, i >> 1));
		if (rock.z == 0.0) {
			continue;
		}
		vec2 away = p - rock.xy;
		float far = length(away);
		float side = rock.z * 0.86 + half_size * 0.55;
		float limit = side + SKIRT;
		if (far < limit) {
			vec2 way = far > 1e-4 ? away / far : vec2(1.0, 0.0);
			float t = far / limit;
			p = rock.xy + way * mix(side, limit, t * t * mix(1.0, t, 0.5));
			float gap = length(p - rock.xy) - side;
			// Larger stones stop first, dust and grit reach further out.
			near = max(near, pow(1.0 - clamp(gap / SKIRT, 0.0, 1.0), 1.5));
			lean = vec3(way, 1.0 - smoothstep(0.0, 0.03 + half_size * 0.5, length(p - rock.xy) - side));
		}
	}
	return lean;
}

float density(int kind, vec2 p, vec4 mask, vec4 litter, vec3 lean, float near, float limit) {
	float bare = (1.0 - mask.g) * (1.0 - mask.r);
	float leaves = litter.r * 2.0;
	float grit = litter.g * 2.0;
	// Beds of gravel: water and feet gather it in the ruts and along the border of a path, in
	// tongues of uneven length, never as an even sprinkle.
	float border = smoothstep(0.02, 0.35, mask.r) * (1.0 - smoothstep(0.45, 0.95, mask.r));
	float tongue = wash(p * vec2(1.5, 1.5), 5) * 0.55 + wash(p * 3.7, 11) * 0.30 + wash(p * 9.0, 12) * 0.15;
	float rut = smoothstep(0.44, 0.60, litter.b) * smoothstep(0.1, 0.6, mask.r);
	float bed = clamp((tongue - 0.575 + 0.38 * max(rut, border * 0.9)) * 4.5, 0.0, 1.0) * min(1.0, mask.r * 4.0);
	float d = 0.0;
	if (kind == ROCK) {
		d = rock_density(p, mask);
	} else if (kind == STONE) {
		d = (0.05 + 0.30 * smoothstep(0.4, 0.85, wash(p * 0.6, 3))) * (1.0 - mask.r) * (0.4 + 0.8 * litter.b)
				+ 0.50 * bed * bed + 0.40 * near;
	} else if (kind == GRIT) {
		d = 0.90 * bed + (0.05 + grit * 0.45) * bare * wash(p * 1.7, 5) + 0.60 * near;
	} else if (kind == FINE) {
		// The finest fills the same beds, a little wider, and is all that lies on the trodden part.
		d = 1.05 * sqrt(bed) + 0.16 * mask.r + (0.12 + grit * 0.6) * bare * wash(p * 1.7, 5) + 0.75 * near;
	} else if (kind == CLOD) {
		d = (bare * 0.55 + mask.r * 0.03) * smoothstep(0.35, 0.8, wash(p * 0.8, 6));
	} else if (kind == BARK) {
		// Falls from the trunks: thickest at their foot.
		d = mask.b * (0.16 + 1.6 * exp(-mask.a * FREE_METRES * 1.5));
	} else if (kind == TWIG) {
		d = (0.02 + mask.b * (0.22 + 0.75 * exp(-mask.a * FREE_METRES * 0.9)) * (0.35 + 1.1 * smoothstep(0.35, 0.7, wash(p * 0.9, 10))))
				* (1.0 - 0.8 * mask.r);
	} else if (kind == LEAF) {
		d = (leaves + 0.15 * (1.0 - mask.r) + 0.55 * mask.b) * (0.55 + 0.9 * wash(p * 2.3, 7)) + 0.35 * lean.z * min(leaves * 3.0, 1.0);
	} else if (kind == LEAF_TOP) {
		d = (leaves - 0.30) * (0.55 + 0.9 * wash(p * 2.3, 7));
	} else {
		float patch_of = smoothstep(0.42, 0.7, wash(p * 0.55, 8) * 0.65 + wash(p * 1.9, 9) * 0.35);
		d = (mask.g * (0.72 + 0.23 * patch_of) + litter.a * litter.b * bare * 0.4) * (1.0 - mask.r)
				* clamp(1.2 - leaves * 1.1, 0.0, 1.0);
	}
	return min(d, limit);
}

uint claim(uint list, uint room) {
	uint place = atomicAdd(counts.v[list], 1u);
	return place < room ? place : 0xffffffffu;
}

void put(int list, uint at, mat4 rows) {
	for (int i = 0; i < 4; i++) {
		uint to = at * 4u + uint(i);
		if (list == 0) out0.v[to] = rows[i];
		else if (list == 1) out1.v[to] = rows[i];
		else if (list == 2) out2.v[to] = rows[i];
		else if (list == 3) out3.v[to] = rows[i];
		else out_shadow.v[to] = rows[i];
	}
}

// The sky that a ball of this radius, resting on the ground, takes from the points around it.
// Darkenings multiply: their logarithms are added, so the order of the writes does not matter.
void darken(vec2 p, float ground_radius, float height, float amount) {
	vec2 at = p / frame.ao.z - frame.ao.xy;
	float reach = ground_radius + max(height * 1.6, 0.006);
	int texels = clamp(int(ceil(reach / frame.ao.z)), 1, SHADE_REACH);
	ivec2 mid = ivec2(floor(at));
	int side = int(frame.ao.w);
	if (any(lessThan(mid, ivec2(texels))) || any(greaterThanEqual(mid, ivec2(side - texels)))) {
		return;
	}
	for (int y = -texels; y <= texels; y++) {
		for (int x = -texels; x <= texels; x++) {
			ivec2 texel = mid + ivec2(x, y);
			float far = length((vec2(texel) + 0.5 - at) * frame.ao.z);
			// Cosine-weighted share of the sky behind a ball: (R/D)^2 * (height of centre / D).
			float gap = max(far - ground_radius * 0.75, 0.0);
			float up = height * 0.6;
			float covered = 0.62 * up * up * up / pow(up * up + gap * gap, 1.5);
			covered *= amount * (1.0 - smoothstep(reach * 0.7, reach, far));
			if (covered > 0.004) {
				imageAtomicAdd(shade, texel, uint(-log(1.0 - covered) * SHADE_UNIT));
			}
		}
	}
}

void main() {
	Kind kind = frame.kinds[push.kind];
	bool truth = frame.state.y > 0.0;
	ivec2 cell = squares.v[push.start + int(gl_WorkGroupID.x)] * 8 + ivec2(gl_LocalInvocationID.xy);
	vec4 a = chance(cell, push.kind, 0);
	vec4 b = chance(cell, push.kind, 1);
	if (a.z >= kind.rest.w) {
		return;
	}
	float size = push.kind >= TWIG ? mix(kind.grid.y, kind.grid.z, b.x) : broken(b.x, kind.grid);

	// When it is born. Small things as soon as they are `birth.y` pixels wide; large ones not all
	// together: each has its own limit, so the ground fills up little by little.
	float k = frame.eye.w;
	float order = push.kind == ROCK ? 0.6 + 0.4 * b.y : mix(frame.birth.w, 1.0, b.y);
	float born = min(k * size / frame.birth.y, kind.look.w * order);
	vec2 p = (vec2(cell) + 0.5 + (a.xy - 0.5) * (push.kind == ROCK ? 0.74 : 0.96)) * kind.grid.x;
	if (!truth && length(p - frame.eye.xz) > born + 0.4) {
		return;
	}
	vec3 lean = vec3(0.0);
	float near = 0.0;
	if (push.kind != ROCK) {
		lean = step_aside(p, size * 0.5, near);
	}
	vec2 spot = on_map(p);
	if (any(lessThan(spot, vec2(0.01))) || any(greaterThan(spot, vec2(0.99)))) {
		return;
	}
	vec4 mask = textureLod(mask_map, spot, 0.0);
	vec4 litter = textureLod(litter_map, spot, 0.0);
	if (mask.a * FREE_METRES < size * 0.55 || a.z >= density(push.kind, p, mask, litter, lean, near, kind.rest.w)) {
		return;
	}

	// How it rests: a plane through the ground under its own width.
	float arm = max(size * 0.5, 0.012);
	float yaw = 6.2831853 * a.w;
	vec2 along = vec2(cos(yaw), sin(yaw));
	vec2 aside = vec2(-along.y, along.x);
	float mid = ground(p);
	float e = ground(p + along * arm);
	float w = ground(p - along * arm);
	float n = ground(p + aside * arm);
	float s = ground(p - aside * arm);
	float slope_a = (e - w) / (2.0 * arm);
	float slope_b = (n - s) / (2.0 * arm);
	// Stones follow the lowest side; what lies on top bridges the hollows.
	float lie = push.kind <= CLOD ? min(mid, min((e + w) * 0.5, (n + s) * 0.5)) : max(mid, max((e + w) * 0.5, (n + s) * 0.5));
	vec2 tilt = (b.zw - 0.5) * 2.0 * kind.rest.y;
	if (push.kind >= BARK && push.kind != CLOVER && push.kind != TWIG && lean.z > 0.0) {
		// Leaning on the stone: the side towards it is raised.
		vec2 up_way = -lean.xy * lean.z * 0.75;
		tilt += vec2(dot(up_way, along), dot(up_way, aside));
		lie += lean.z * size * 0.16;
	}
	vec3 x_axis = normalize(vec3(along.x, slope_a + tilt.x, along.y));
	vec3 z_axis = vec3(aside.x, slope_b + tilt.y, aside.y);
	vec3 y_axis = normalize(cross(z_axis, x_axis));
	z_axis = cross(x_axis, y_axis);
	if (push.kind == CLOVER) {
		y_axis = normalize(mix(y_axis, vec3(0.0, 1.0, 0.0), 0.6));
	}
	vec4 c = chance(cell, push.kind, 2);
	float tall = mix(kind.rest.z, 1.0, c.x);
	float narrow = push.kind >= TWIG ? 1.0 : mix(0.72, 1.0, c.y);

	vec3 foot = vec3(p.x, lie, p.y);
	float away = max(distance(foot, frame.eye.xyz), 0.05);
	float grown = 1.0;
	if (!truth) {
		if (away >= born) {
			return;
		}
		// Born `birth.x` pixels wide whatever its size, then grows over a share of the way.
		float first = min(frame.birth.x * born / (k * size), 1.0);
		float t = clamp((born - away) / (born * frame.birth.z), 0.0, 1.0);
		grown = mix(first, 1.0, t * t * (3.0 - 2.0 * t));
	}
	float now = size * grown;
	float pixels = k * now / away;
	float radius = now * 0.62;
	float high = now * tall * (push.kind <= CLOD ? 0.42 : push.kind == CLOVER ? 0.8 : 0.22);
	// Sunk after growing: a thing is buried in proportion to what is there of it.
	foot.y = lie - kind.rest.x * mix(0.35, 1.0, c.z) * now * (push.kind <= CLOD ? tall : 1.0);
	if (push.kind == BARK || push.kind == TWIG) {
		// On top of the leaves, not under them.
		foot.y += grown * 0.014 * min(litter.r * 2.0, 1.0);
	}
	if (push.kind >= LEAF && push.kind != CLOVER) {
		// Leaves on leaves: each on its own height, no two surfaces coincide.
		foot.y += grown * (0.0015 + 0.010 * c.w * min(litter.r * 2.0, 1.0) + (push.kind == LEAF_TOP ? 0.007 : 0.0));
	}
	int family = int(kind.look.x);
	int shape = int(kind.look.y) + int(c.w * kind.look.z * 0.99999);
	if (push.kind == CLOVER) {
		// Clover grows in patches of its own among moss and short grass.
		bool clover = wash(p * 0.9, 12) + 0.25 * (c.y - 0.5) > 0.55;
		// Its feet stand in a low turf, never on bare ground.
		clover = clover && c.y > 0.45;
		shape = clover ? int(c.w * 3.9999) : 4 + int(c.w * 5.9999);
		if (!clover && c.y <= 0.45 && wash(p * 0.9, 12) > 0.5) {
			tall *= 0.6;
		}
	}
	mat4 rows = mat4(
			vec4(x_axis.x * now, y_axis.x * now * tall, z_axis.x * now * narrow, foot.x),
			vec4(x_axis.y * now, y_axis.y * now * tall, z_axis.y * now * narrow, foot.y),
			vec4(x_axis.z * now, y_axis.z * now * tall, z_axis.z * now * narrow, foot.z),
			vec4(float(shape), 0.0, b.z, float(push.kind) + 0.99 * mask.r));

	vec3 middle = foot + vec3(0.0, high * 0.5, 0.0);
	// The shadow of something out of the frame may still fall in it: the ball is stretched
	// along the light down to the ground, and judged for the shadow list on its own.
	float casts = smoothstep(frame.state.w, frame.state.w * 2.0, pixels);
	if (casts > 0.0 && push.kind != GRIT && push.kind != FINE) {
		vec2 fall = -frame.sun.xz / max(frame.sun.y, 0.15) * high;
		if (!outside(middle + vec3(fall.x, 0.0, fall.y) * 0.5, radius + length(fall) * 0.5)) {
			uint at = claim(uint(family * 5 + 4), push.shadow_room);
			if (at != 0xffffffffu) {
				mat4 thin = rows;
				// The shadow grows from nothing too.
				for (int i = 0; i < 3; i++) {
					thin[i].xyz *= casts * 0.96;
				}
				put(4, at, thin);
			}
		}
	}
	if (outside(middle, radius)) {
		return;
	}
	if (!truth && hidden(middle, radius)) {
		return;
	}
	// Which mesh, and how far it has already bent into the next coarser one.
	vec4 limits = frame.steps[family] / frame.sun.w;
	int level = 0;
	while (level < 3 && pixels < limits[level]) {
		level++;
	}
	float upper = level == 0 ? limits[0] * 2.5 : limits[level - 1];
	float lower = limits[level];
	rows[3].y = lower > 0.0 ? 1.0 - clamp((pixels - lower) / (0.55 * (upper - lower)), 0.0, 1.0) : 0.0;
	uint at = claim(uint(family * 5 + level), push.rooms[level]);
	if (at == 0xffffffffu) {
		return;
	}
	put(level, at, rows);
	if (frame.state.z > 0.0) {
		float seen = smoothstep(3.0, 9.0, pixels);
		if (seen > 0.0) {
			darken(p, now * (push.kind == TWIG ? 0.10 : 0.42), max(high, 0.004), seen * (push.kind == CLOVER ? 0.35 : push.kind >= LEAF ? 0.55 : smoothstep(0.010, 0.07, now)));
		}
	}
}
