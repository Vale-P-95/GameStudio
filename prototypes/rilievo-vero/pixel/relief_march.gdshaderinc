// PROTOTYPE - NOT FOR PRODUCTION
// Walks the view ray through a height map, inside the pixel shader, on a mesh that stays as it is.
// The mesh is the OUTER face of the relief (height 1); the relief is dug inwards by `depth` metres.
// Height along the ray, s in metres:   z(s) = z0 - drop s + bend s^2
//   drop = cos(view, normal) / depth,  bend = curvature sin^2 / (2 depth)  (0 on flat pieces)
// Usage: relief_gradients -> relief_ray (-> relief_ray_edges) -> relief_march -> relief_hit_uv.

#ifndef RELIEF_MARCH_INC
#define RELIEF_MARCH_INC

const float RELIEF_TAN_MAX = 6.0;  // steeper than about 80 degrees the relief gets shallower

struct ReliefRay {
	vec2 uv;  // where the ray enters
	vec2 along;  // uv per metre of ray
	float z0;  // height at the entry: 1 on the outer face, less on the side of a slab
	float drop;
	float bend;
	float len;  // metres to walk
	float side;  // sine of the angle to the normal
	bool open;  // the walk ends outside the piece, not on the bottom of the relief
	vec4 edge;  // metres to the sides of the piece at the entry
	vec4 edge_rate;  // the same, per metre of ray
	float worn;  // radius of the worn edges / depth, 0 = sharp
	float worn_m;
	float depth;
	bool corner;  // the stones run on around this side of the piece
	float corner_edge;
	float corner_rate;
	vec2 corner_uv;  // uv per metre going away from that side
};

struct ReliefHit {
	float s;  // metres along the ray
	float z;  // height, 0..1
	bool hit;
	bool beyond;  // found on the relief of the next face, around the corner
	float gap;  // smallest clearance met by a ray that missed (height units)
	float gap_s;
	int reads;
};

// Part of an atlas: the march never leaves it. box = corner.xy, size.zw in UV. wrap = 1 on the axis
// that repeats inside the box; an axis that spans the whole texture can use box size 0 (untouched).
struct ReliefBox {
	vec4 box;
	vec2 wrap;
	vec2 inset;  // half a texel of the mip in use, keeps the filter off the neighbours
};

vec2 relief_box_uv(vec2 uv, ReliefBox b) {
	vec2 size = max(b.box.zw, vec2(1e-6));
	vec2 p = (uv - b.box.xy) / size;
	p = mix(p, fract(p), b.wrap);
	vec2 inside = b.box.xy + clamp(p * size, b.inset, size - b.inset);
	return mix(uv, inside, step(vec2(1e-6), b.box.zw));
}

// View space gradients of the texture coordinates (uv per metre), for any mapping: mirrored,
// turned, stretched. No tangents needed. Take them before any jump in uv.
void relief_gradients(vec3 at, vec2 uv, vec3 n, out vec3 gu, out vec3 gv) {
	vec3 px = dFdx(at);
	vec3 py = dFdy(at);
	vec2 ux = dFdx(uv);
	vec2 uy = dFdy(uv);
	vec3 a = cross(py, n);
	vec3 b = cross(n, px);
	float det = dot(px, a);
	float inv = abs(det) > 1e-20 ? 1.0 / det : 0.0;
	gu = (a * ux.x + b * uy.x) * inv;
	gv = (a * ux.y + b * uy.y) * inv;
}

// Height of the relief on screen, in pixels: what fades the effect (6 to 3 pixels).
float relief_pixels(float depth, float side, float distance_m, float pixels_per_radian) {
	return depth * side * pixels_per_radian / max(distance_m, 1e-3);
}

// Whole mip, fixed for the whole march: the geometric mean of both axes keeps grazing relief alive.
float relief_lod(vec2 size, vec2 dx, vec2 dy, float bias) {
	float area = abs(dx.x * dy.y - dx.y * dy.x) * size.x * size.y;
	return max(floor(0.5 * log2(max(area, 1e-12)) + bias + 0.5), 0.0);
}

// view = from the surface to the eye, unit. curve = curvature along the ray (1/m, convex positive).
// `depth` comes back smaller at angles past RELIEF_TAN_MAX.
ReliefRay relief_ray(vec2 uv, vec3 view, vec3 n, vec3 gu, vec3 gv, float z0, float curve, inout float depth) {
	ReliefRay r;
	float c = dot(view, n);
	vec3 flat_dir = n * c - view;
	r.side = max(length(flat_dir), 1e-5);
	if (curve == 0.0 && z0 >= 1.0) {
		c = max(c, 1e-3);
		depth *= min(1.0, RELIEF_TAN_MAX * c / r.side);
	}
	r.uv = uv;
	r.along = vec2(dot(flat_dir, gu), dot(flat_dir, gv));
	r.z0 = z0;
	float k = 0.5 * curve * r.side * r.side;
	r.drop = c / depth;
	r.bend = k / depth;
	float floor_at = c * c - 4.0 * k * z0 * depth;
	r.open = floor_at < 0.0 || c <= 0.0;
	if (!r.open) {
		r.len = 2.0 * z0 * depth / (c + sqrt(floor_at));
	} else {
		float up = (1.0 - z0) * depth;
		r.len = k > 1e-6 ? (c + sqrt(max(c * c + 4.0 * k * up, 0.0))) / (2.0 * k) : up / max(-c, 1e-3);
		r.len = min(r.len, RELIEF_TAN_MAX * depth / r.side);
	}
	r.edge = vec4(1e3);
	r.edge_rate = vec4(0.0);
	r.worn = 0.0;
	r.worn_m = 1.0;
	r.depth = depth;
	r.corner = false;
	r.corner_edge = 0.0;
	r.corner_rate = 0.0;
	r.corner_uv = vec2(0.0);
	return r;
}

// The piece ends: `edge` metres to up to four side planes, `edge_rate` their change per metre of ray.
// A ray that reaches a side before the relief leaves the piece. `worn` rounds the edge (metres).
void relief_ray_edges(inout ReliefRay r, vec4 edge, vec4 edge_rate, float worn, float depth) {
	vec4 leave = mix(vec4(1e6), max(edge, vec4(0.0)) / max(-edge_rate, vec4(1e-6)), step(edge_rate, vec4(-1e-6)));
	float first = min(min(leave.x, leave.y), min(leave.z, leave.w));
	if (first < r.len) {
		r.len = first;
		r.open = true;
	}
	r.edge = edge;
	r.edge_rate = edge_rate;
	r.worn_m = max(worn, 1e-4);
	vec4 near = min(edge, edge + edge_rate * r.len);
	r.worn = min(min(near.x, near.y), min(near.z, near.w)) < worn ? worn / depth : 0.0;
}

float relief_ray_height(ReliefRay r, float s) {
	return r.z0 + s * (r.bend * s - r.drop);
}

vec2 relief_hit_uv(ReliefRay r, float s) {
	return r.uv + r.along * s;
}

// Height taken away by the worn edges: a quarter of a circle, the same from both faces.
float relief_worn(ReliefRay r, float s) {
	vec4 q = max(1.0 - (r.edge + r.edge_rate * s) / r.worn_m, vec4(0.0));
	return r.worn * (1.0 - sqrt(max(1.0 - dot(q, q), 0.0)));
}

// Around a corner the piece is solid only where BOTH faces say so. The next face is read by folding
// the uv over the edge, so it needs a mapping that runs on around the corner. One more read per
// step, only for the rays that pass within `depth` of the side.
void relief_ray_corner(inout ReliefRay r, float edge, float rate, vec2 inward_uv) {
	r.corner = min(edge, edge + rate * r.len) < r.depth;
	r.corner_edge = edge;
	r.corner_rate = rate;
	r.corner_uv = inward_uv;
	if (r.corner && rate > 1e-4) {
		// the bottom of the next face's joints can lie further in than the bottom of ours
		r.len = max(r.len, min((r.depth - edge) / rate, RELIEF_TAN_MAX * r.depth / r.side));
	}
}

vec2 relief_corner_uv(ReliefRay r, float s) {
	float under = (1.0 - relief_ray_height(r, s)) * r.depth;
	return r.uv + r.along * s - r.corner_uv * (r.corner_edge + r.corner_rate * s + under);
}

// Steps for a ray: `stride` metres sideways each. The stride belongs to the material: about 1/7 of
// its stones, less for straw and bark.
int relief_steps(ReliefRay r, float stride, int low, int high) {
	return clamp(int(ceil(r.len * r.side / stride)), low, high);
}

#ifdef RELIEF_ATLAS
#define RELIEF_READ(p) textureLod(height, relief_box_uv(p, box), lod)
#else
#define RELIEF_READ(p) textureLod(height, p, lod)
#endif

// Clearance of the ray over the relief at `s` (height units, <= 0 inside).
float relief_gap(sampler2D height, ReliefRay r, ReliefBox box, float lod, float s, out float cone, inout int reads, out bool beyond) {
	vec2 texel = RELIEF_READ(r.uv + r.along * s).rg;
	float g = relief_ray_height(r, s) - texel.r;
	cone = texel.g;
	reads++;
	if (r.worn > 0.0) {
		g += relief_worn(r, s);
	}
	beyond = false;
	if (r.corner) {
		vec2 other = RELIEF_READ(relief_corner_uv(r, s)).rg;
		float g2 = 1.0 - other.r - max(r.corner_edge + r.corner_rate * s, 0.0) / r.depth;
		beyond = g2 > g;
		g = max(g, g2);
		cone = 0.0;
		reads++;
	}
	return g;
}

// Linear search, then the secant (one more read and a last interpolation without reads).
// `height`: R = height 0..1; G = sqrt(cone / cone_max), only with RELIEF_CONES.
ReliefHit relief_march(sampler2D height, ReliefRay r, ReliefBox box, float lod, int steps, float cone_max) {
	ReliefHit h;
	h.reads = 0;
	h.gap = 1e3;
	h.gap_s = 0.0;
	h.beyond = false;
	float cone = 0.0;
	bool beyond;
	float sa = 0.0;
	float ga = 0.0;
	bool first = r.z0 >= 1.0;
#ifdef RELIEF_CONES
	first = false;
#endif
	if (!first) {
		ga = relief_gap(height, r, box, lod, 0.0, cone, h.reads, beyond);
		if (ga <= 0.0) {
			h.s = 0.0;
			h.z = r.z0;
			h.hit = true;
			return h;
		}
	}
	float ds = r.len / float(steps);
	float sb = 0.0;
	float gb = 1.0;
	for (int i = 1; i <= steps; i++) {
#ifdef RELIEF_CONES
		// out of the empty cone, never less than a plain step
		float wide = cone * cone * cone_max;
		float jump = wide * ga / max(length(r.along) + wide * (r.drop - 2.0 * r.bend * sa), 1e-5);
		sb = i == steps ? r.len : min(sa + max(jump, ds), r.len);
#else
		sb = ds * float(i);
#endif
		gb = relief_gap(height, r, box, lod, sb, cone, h.reads, beyond);
		if (gb <= 0.0 || i == steps || sb >= r.len) {
			break;
		}
		if (gb < h.gap) {
			h.gap = gb;
			h.gap_s = sb;
		}
		sa = sb;
		ga = gb;
		first = false;
	}
	h.hit = gb <= 0.0 || !r.open;
	if (!h.hit) {
		if (gb < h.gap) {
			h.gap = gb;
			h.gap_s = sb;
		}
		h.s = h.gap_s;
		h.z = clamp(relief_ray_height(r, h.s), 0.0, 1.0);
		return h;
	}
	if (first) {
		ga = max(relief_gap(height, r, box, lod, 0.0, cone, h.reads, beyond), 1e-4);
	}
	gb = min(gb, 0.0);
	float s = mix(sa, sb, ga / max(ga - gb, 1e-5));
	float g = relief_gap(height, r, box, lod, s, cone, h.reads, h.beyond);
	if (g > 0.0) {
		s = mix(s, sb, g / max(g - gb, 1e-5));
	} else {
		s = mix(sa, s, ga / max(ga - g, 1e-5));
	}
	h.s = s;
	h.z = clamp(relief_ray_height(r, s), 0.0, 1.0);
	return h;
}

// The other way to get the shadow, for comparison: a march to the sun. light_uv = uv per unit of
// height risen towards the sun.
float relief_sun_march(sampler2D height, vec2 uv, float z, vec2 light_uv, ReliefBox box, float lod, int count, float hard) {
	float cover = 0.0;
	for (int i = 1; i <= count; i++) {
		float f = float(i) / float(count);
		float rise = (1.0 - z) * f * f;
		float over = RELIEF_READ(uv + light_uv * rise).r - z - rise - 0.02;  // off its own texel
		cover = max(cover, over / (rise + 0.02));
	}
	return clamp(1.0 - cover * hard, 0.0, 1.0);
}

#endif
