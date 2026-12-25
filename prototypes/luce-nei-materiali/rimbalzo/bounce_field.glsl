#[versions]

draw = "#define DRAW";
adopt = "#define ADOPT";
sun = "#define SUN";
gather = "#define GATHER";

#[compute]
#version 450

#VERSION_DEFINES

// PROTOTYPE - NOT FOR PRODUCTION
// Light passed on by near things, kept in the world around the camera.
//
// DRAW   the land seen from above: ground, one slab (a wall, a roof), one crown for each texel.
// ADOPT  the same from pictures taken by cameras above the land (the build we compare with).
// SUN    where the sun reaches, by walking the map toward it.
// GATHER for columns of points above the ground, what every direction around them sends back.
//        A fan that opens from the feet up: each step of the walk uncovers a slice of the
//        surroundings, whose light is added with its exact solid angle. What is hidden behind a
//        wall is never uncovered, so nothing leaks through it.
//
// Everything is counted against the sun: 1 = the light that falls on a sheet turned to it. The
// colour and the strength of the sun come later, in the material, so they cost no work here.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

const float PI = 3.14159265359;
const float HALF_PI = 1.57079632679;
const int SLICES = 8;
// A slab closer than this to the ground stands on it.
const float STANDS = 0.3;
const float NOTHING = -1000.0;

struct Thing {
	vec4 place;  // middle x, middle z, half x, half z
	vec4 turn;  // cos, sin, kind (0 box, 1 crown), optical depth of a metre of crown
	vec4 heights;  // bottom, top, -, -
	vec4 paint;  // linear colour (box) or share of the light a leaf sends on (crown)
};

layout(push_constant, std430) uniform Order {
	ivec2 corner;  // first texel of the square, in texels of the world
	int size;
	int first;  // of the things that touch the square
	int count;
	int pad0;
	int pad1;
	int pad2;
}
order;

layout(set = 0, binding = 0, std140) uniform Frame {
	vec4 sun;  // to the light, 1 when there is one
	vec4 fill;  // light of the open sky as the game paints it, against the sun; w = under a roof
	vec4 far_ground;  // radiosity of the land beyond the map; w = 1: surfaces as the game paints them
	vec4 land;  // corner x, corner z, metres of a texel, highest thing
	vec4 grid;  // metres of a source texel, of a column, steps of the fan, reach (m)
	ivec4 window;  // first source texel shown, texels shown, directions
}
f;

// Texels of the world wrap around the picture: what stays in sight never moves.
ivec2 wrapped(ivec2 at, int side) {
	return at & (side - 1);
}

#ifdef DRAW
layout(set = 0, binding = 1) uniform sampler2D land_height;
layout(set = 0, binding = 2) uniform sampler2D land_paint;
layout(set = 0, binding = 3, std430) readonly buffer Things {
	Thing things[];
};
layout(rgba32f, set = 0, binding = 4) uniform restrict writeonly image2D solids;
layout(rgba8, set = 0, binding = 5) uniform restrict writeonly image2D ground_paint;
layout(rgba8, set = 0, binding = 6) uniform restrict writeonly image2D slab_paint;
layout(rgba16f, set = 0, binding = 7) uniform restrict writeonly image2D crowns;
layout(rgba8, set = 0, binding = 8) uniform restrict writeonly image2D crown_paint;
layout(rgba8, set = 0, binding = 9) uniform restrict writeonly image2D top_paint;

void main() {
	if (any(greaterThanEqual(gl_GlobalInvocationID.xy, uvec2(order.size)))) {
		return;
	}
	ivec2 texel = order.corner + ivec2(gl_GlobalInvocationID.xy);
	vec2 at = (vec2(texel) + 0.5) * f.grid.x;
	vec2 uv = (at - f.land.xy) / (f.land.z * vec2(textureSize(land_height, 0)));
	float ground = textureLod(land_height, uv, 0.0).r;
	vec3 paint = textureLod(land_paint, uv, 0.0).rgb;
	vec2 slab = vec2(0.0, NOTHING);
	vec4 slab_colour = vec4(0.0);  // of the faces
	vec3 top_colour = vec3(0.0);
	vec3 crown = vec3(0.0, NOTHING, 0.0);
	vec4 crown_colour = vec4(0.0);
	for (int i = 0; i < order.count; i++) {
		Thing thing = things[order.first + i];
		vec2 off = at - thing.place.xy;
		off = vec2(
			off.x * thing.turn.x + off.y * thing.turn.y, -off.x * thing.turn.y + off.y * thing.turn.x);
		vec2 inside = thing.place.zw - abs(off);
		if (thing.turn.z < 0.5) {
			// A texel belongs to a wall when it touches it, or thin walls would have holes.
			if (min(inside.x, inside.y) < -0.35 * f.grid.x) {
				continue;
			}
			// The way the nearest long face looks, as an angle of the world: both sides share it.
			vec2 face = inside.x < inside.y ? thing.turn.xy : vec2(-thing.turn.y, thing.turn.x);
			float angle = atan(face.y, face.x) / PI;
			// Where a wall carries a roof, the faces are of the wall and the top is of the roof.
			if (slab.y == NOTHING || thing.heights.x < slab.x) {
				slab_colour = vec4(sqrt(thing.paint.rgb), fract(angle + 1.0));
			}
			if (thing.heights.y > slab.y) {
				top_colour = sqrt(thing.paint.rgb);
			}
			slab = slab.y == NOTHING
				? thing.heights.xy
				: vec2(min(slab.x, thing.heights.x), max(slab.y, thing.heights.y));
		} else {
			vec2 share = off / thing.place.zw;
			float left = 1.0 - dot(share, share);
			if (left <= 0.0) {
				continue;
			}
			float middle = 0.5 * (thing.heights.x + thing.heights.y);
			float half_high = 0.5 * (thing.heights.y - thing.heights.x) * sqrt(left);
			float depth = 2.0 * half_high * thing.turn.w;
			crown_colour = mix(crown_colour, vec4(sqrt(thing.paint.rgb), 1.0),
				depth / max(depth + crown.z, 1e-4));
			crown = crown.y == NOTHING
				? vec3(middle - half_high, middle + half_high, depth)
				: vec3(min(crown.x, middle - half_high), max(crown.y, middle + half_high), crown.z + depth);
		}
	}
	ivec2 to = wrapped(texel, f.window.z);
	imageStore(solids, to, vec4(ground, slab, 0.0));
	imageStore(ground_paint, to, vec4(sqrt(paint), 1.0));
	imageStore(slab_paint, to, slab_colour);
	imageStore(top_paint, to, vec4(top_colour, 1.0));
	imageStore(crowns, to, vec4(crown, 0.0));
	imageStore(crown_paint, to, crown_colour);
}
#endif

#ifdef ADOPT
// Pictures from above: height / 64 and colour, for the ground and for the solid things. A camera
// sees only the top of things: every slab stands on the ground, and crowns are not there.
layout(set = 0, binding = 1) uniform sampler2D ground_high;
layout(set = 0, binding = 2) uniform sampler2D ground_seen;
layout(set = 0, binding = 3) uniform sampler2D slab_high;
layout(set = 0, binding = 4) uniform sampler2D slab_seen;
layout(rgba32f, set = 0, binding = 5) uniform restrict writeonly image2D solids;
layout(rgba8, set = 0, binding = 6) uniform restrict writeonly image2D ground_paint;
layout(rgba8, set = 0, binding = 7) uniform restrict writeonly image2D slab_paint;
layout(rgba16f, set = 0, binding = 8) uniform restrict writeonly image2D crowns;
layout(rgba8, set = 0, binding = 9) uniform restrict writeonly image2D top_paint;

float top_at(ivec2 at) {
	return texelFetch(slab_high, clamp(at, ivec2(0), ivec2(f.window.z - 1)), 0).r * 64.0;
}

void main() {
	ivec2 seen = ivec2(gl_GlobalInvocationID.xy);
	float ground = texelFetch(ground_high, seen, 0).r * 64.0;
	float top = top_at(seen);
	vec2 slab = vec2(0.0, NOTHING);
	vec4 colour = vec4(0.0);
	if (top > ground + 0.05) {
		slab = vec2(ground, top);
		// The face of a wall is where the heights fall. In the middle of a thin wall they do not.
		vec2 fall = vec2(
			top_at(seen - ivec2(1, 0)) - top_at(seen + ivec2(1, 0)),
			top_at(seen - ivec2(0, 1)) - top_at(seen + ivec2(0, 1)));
		if (dot(fall, fall) < 0.01) {
			fall = abs(vec2(
				2.0 * top - top_at(seen - ivec2(1, 0)) - top_at(seen + ivec2(1, 0)),
				2.0 * top - top_at(seen - ivec2(0, 1)) - top_at(seen + ivec2(0, 1))));
		}
		colour = vec4(sqrt(texelFetch(slab_seen, seen, 0).rgb), fract(atan(fall.y, fall.x) / PI + 1.0));
	}
	ivec2 to = wrapped(f.window.xy + seen, f.window.z);
	imageStore(solids, to, vec4(ground, slab, 0.0));
	imageStore(ground_paint, to, vec4(sqrt(texelFetch(ground_seen, seen, 0).rgb), 1.0));
	imageStore(slab_paint, to, colour);
	imageStore(top_paint, to, vec4(colour.rgb, 1.0));
	imageStore(crowns, to, vec4(0.0, NOTHING, 0.0, 0.0));
}
#endif

#if defined(SUN) || defined(GATHER)
layout(set = 0, binding = 1) uniform sampler2D solids;
layout(set = 0, binding = 2) uniform sampler2D crowns;

bool in_window(ivec2 texel) {
	ivec2 off = texel - f.window.xy;
	return all(greaterThanEqual(off, ivec2(0))) && all(lessThan(off, ivec2(f.window.z)));
}
#endif

#ifdef SUN
// R, B = the heights between which a wall standing here is in the sun: things on the ground shade
// it from below, a roof from above. G = sun on the ground, plus 2 when the top of the slab has
// it. A = matter of the crown crossed by the light that leaves it here, below.
layout(rgba16f, set = 0, binding = 3) uniform restrict writeonly image2D lit;

void main() {
	if (any(greaterThanEqual(gl_GlobalInvocationID.xy, uvec2(order.size)))) {
		return;
	}
	ivec2 texel = order.corner + ivec2(gl_GlobalInvocationID.xy);
	ivec2 here = wrapped(texel, f.window.z);
	if (f.sun.w == 0.0) {
		imageStore(lit, here, vec4(-NOTHING, 0.0, NOTHING, 100.0));
		return;
	}
	vec4 solid = texelFetch(solids, here, 0);
	vec4 crown = texelFetch(crowns, here, 0);
	float flat_part = max(length(f.sun.xz), 1e-3);
	vec2 way = f.sun.xz / flat_part;
	float climb = f.sun.y / flat_part;
	vec2 from = (vec2(texel) + 0.5) * f.grid.x;
	bool roofed = solid.b > solid.r;
	float shade_top = NOTHING;
	float shade_from = roofed && solid.g - solid.r > STANDS ? solid.g : -NOTHING;
	bool ground_free = !roofed || solid.g - solid.r > STANDS;
	bool top_free = true;
	float ground_depth = 0.0;
	float crown_depth = 0.0;
	float r = 0.0;
	for (int i = 0; i < 160; i++) {
		// Longer steps far away: a far edge is soft anyway.
		float stride = max(f.grid.x * 0.7, r * 0.04);
		r += stride * (i == 0 ? 0.5 : 1.0);
		if (solid.r + r * climb > f.land.w || r > 60.0) {
			break;
		}
		ivec2 cell = ivec2(floor((from + way * r) / f.grid.x));
		if (!in_window(cell)) {
			break;
		}
		vec4 there = texelFetch(solids, wrapped(cell, f.window.z), 0);
		float rise = r * climb;
		float on_ground = solid.r + 0.02 + rise;
		float on_top = solid.b + 0.02 + rise;
		if (cell != texel) {
			shade_top = max(shade_top, there.r - rise);
			ground_free = ground_free && there.r < on_ground;
		}
		if (there.b > there.r) {
			bool stands = there.g - there.r < STANDS;
			ground_free = ground_free && (on_ground > there.b || (!stands && on_ground < there.g));
			top_free = top_free && on_top >= there.b - 0.03;
			if (stands && cell != texel) {
				shade_top = max(shade_top, there.b - rise);
			} else if (!stands) {
				shade_from = min(shade_from, there.g - rise);
			}
		}
		vec4 leaves = texelFetch(crowns, wrapped(cell, f.window.z), 0);
		if (leaves.z > 0.0) {
			float dense = leaves.z / max(leaves.y - leaves.x, 0.05) * stride * length(vec2(1.0, climb));
			if (on_ground > leaves.x && on_ground < leaves.y) {
				ground_depth += dense;
			}
			float under = crown.x + rise;
			if (under >= leaves.x && under < leaves.y) {
				crown_depth += dense;
			}
		}
	}
	float ground_sun = ground_free ? exp(-ground_depth) : 0.0;
	imageStore(lit, here, vec4(shade_top, ground_sun + (top_free ? 2.0 : 0.0), shade_from, crown_depth));
}
#endif

#ifdef GATHER
layout(set = 0, binding = 3) uniform sampler2D ground_paint;
layout(set = 0, binding = 4) uniform sampler2D slab_paint;
layout(set = 0, binding = 5) uniform sampler2D crown_paint;
layout(set = 0, binding = 6) uniform sampler2D lit;
// What the field held before: the light of the second bounce and of the ones after it.
layout(set = 0, binding = 7) uniform sampler3D old_around;
layout(set = 0, binding = 8) uniform sampler3D old_below;
layout(rgba16f, set = 0, binding = 9) uniform restrict writeonly image3D around;
layout(rgba16f, set = 0, binding = 10) uniform restrict writeonly image3D below;
layout(set = 0, binding = 11) uniform sampler2D top_paint;

const vec3 LUMA = vec3(0.25, 0.5, 0.25);

float slice_height(int k) {
	return k == 0 ? 0.03 : 0.25 * (exp2(float(k)) - 1.0);
}

// Light that arrives on a surface at `at`, `high` metres over the ground, from the last round.
vec3 passed_on(vec2 at, float high, vec3 normal) {
	float slice = clamp(log2(max(high, 0.0) * 4.0 + 1.0), 0.0, float(SLICES - 1));
	vec3 uvw = vec3(at / (f.grid.x * float(f.window.z)), (slice + 0.5) / float(SLICES));
	vec4 a = textureLod(old_around, uvw, 0.0);
	vec4 b = textureLod(old_below, uvw, 0.0);
	vec3 side = max(a.rgb + b.rgb, vec3(0.0)) + 0.02 * a.rgb + 1e-5;
	side *= dot(vec2(a.w, b.w), normal.xz) / dot(side, LUMA);
	return f.sun.w * max(a.rgb + b.rgb * normal.y + side, vec3(0.0));
}

// Diffuse light that leaves a bank of leaves from above (x) and from below (y), for light that
// falls on it with cosine `mu` and crosses the optical depth `slant`: the two-stream solution of
// Meador and Weaver (1980) for matter that scatters evenly, `s` of it at every meeting.
vec2 crown_light(float s, float slant, float mu) {
	s = clamp(s, 0.01, 0.995);
	float deep = slant * mu;
	float g1 = 0.8660254 * (2.0 - s);
	float g2 = 0.8660254 * s;
	float k = sqrt(max(g1 * g1 - g2 * g2, 1e-5));
	float km = k * mu;
	if (abs(1.0 - km * km) < 0.02) {
		mu *= 1.03;
		km = k * mu;
	}
	float a = 0.5 * (g1 + g2);
	float up = exp(k * deep);
	float down = 1.0 / up;
	float beam = exp(-deep / mu);
	float share = s / ((1.0 - km * km) * ((k + g1) * up + (k - g1) * down));
	float above = share * ((1.0 - km) * (a + 0.5 * k) * up - (1.0 + km) * (a - 0.5 * k) * down
		- 2.0 * k * (0.5 - a * mu) * beam);
	float below = -share * ((1.0 + km) * (a + 0.5 * k) * up * beam
		- (1.0 - km) * (a - 0.5 * k) * down * beam - 2.0 * k * (0.5 + a * mu));
	return max(vec2(above, below), vec2(0.0));
}

// What a surface in full sun receives from it. The storybook does not paint with the cosine: a
// field under a low sun is almost as bright as at noon (storybook_ramp). What passes on light is
// the field as it is seen, so here too; the plain cosine is for the test against the path tracer.
vec3 sunlit(float cosine) {
	if (f.far_ground.w < 0.5) {
		return vec3(max(cosine, 0.0));
	}
	float level = clamp(cosine * 0.72 + 0.28, 0.0, 1.0);
	vec3 tone = mix(f.fill.rgb, vec3(0.955, 0.888, 0.787), smoothstep(0.10, 0.32, level));
	tone = mix(tone, vec3(1.36, 1.27, 1.10), smoothstep(0.48, 0.78, level));
	return max(tone - f.fill.rgb, vec3(0.0)) * step(0.0, cosine);
}

struct Sum {
	mat4x3 light;  // colour of: sum over x, y, z of the direction, and the plain sum
};

// Adds the light of a surface of radiosity `glow` seen between two heights of the gaze.
void add(inout Sum sum, vec3 glow, vec2 way, float low, float high) {
	if (high <= low) {
		return;
	}
	float s1 = sin(low);
	float s2 = sin(high);
	float level = 0.5 * ((high - low) + s2 * cos(high) - s1 * cos(low));
	sum.light[0] += glow * (level * way.x);
	sum.light[1] += glow * (0.5 * (s2 * s2 - s1 * s1));
	sum.light[2] += glow * (level * way.y);
	sum.light[3] += glow * (s2 - s1);
}

void main() {
	if (any(greaterThanEqual(gl_GlobalInvocationID.xy, uvec2(order.size)))) {
		return;
	}
	ivec2 column = order.corner + ivec2(gl_GlobalInvocationID.xy);
	vec2 from = (vec2(column) + 0.5) * f.grid.y;
	int texels = f.window.z;
	vec4 own = texelFetch(solids, wrapped(ivec2(floor(from / f.grid.x)), texels), 0);
	// The wall of a room: one of its sides is under a roof.
	bool room_wall = false;
	if (own.b > own.r && own.g - own.r < STANDS) {
		for (int side = 0; side < 4; side++) {
			ivec2 step_to = ivec2(side == 0 ? 2 : (side == 1 ? -2 : 0), side == 2 ? 2 : (side == 3 ? -2 : 0));
			vec4 next = texelFetch(solids, wrapped(ivec2(floor(from / f.grid.x)) + step_to, texels), 0);
			room_wall = room_wall || (next.b > next.r && next.g - next.r > STANDS);
		}
	}
	float high[SLICES];
	Sum sums[SLICES];
	for (int k = 0; k < SLICES; k++) {
		high[k] = own.r + slice_height(k);
		sums[k].light = mat4x3(0.0);
	}
	int directions = f.window.w;
	float wide = 2.0 * PI / float(directions);
	vec2 sun_way = normalize(f.sun.xz + vec2(1e-5));
	for (int turn = 0; turn < directions; turn++) {
		float angle = (float(turn) + 0.5) * wide;
		vec2 way = vec2(cos(angle), sin(angle));
		float low[SLICES];
		float roof[SLICES];
		float canopy[SLICES];
		for (int k = 0; k < SLICES; k++) {
			low[k] = -HALF_PI;
			roof[k] = HALF_PI;
			canopy[k] = HALF_PI;
		}
		bool was_solid = false;
		vec2 sunny = vec2(NOTHING, -NOTHING);
		vec3 ground_glow = f.far_ground.rgb;
		bool any_ground = false;
		ivec2 last_cell = ivec2(1 << 30);
		float r = 0.0;
		vec4 solid = own;
		vec4 leaves = vec4(0.0);
		for (int i = 0; i < int(f.grid.z); i++) {
			r += max(f.grid.x * 0.6, r * 0.06);
			if (r > f.grid.w) {
				break;
			}
			vec2 at = from + way * r;
			ivec2 cell = ivec2(floor(at / f.grid.x));
			if (cell == last_cell) {
				continue;
			}
			last_cell = cell;
			if (!in_window(cell)) {
				break;
			}
			ivec2 to = wrapped(cell, texels);
			solid = texelFetch(solids, to, 0);
			leaves = texelFetch(crowns, to, 0);
			bool slab = solid.b > solid.r;
			bool stands = slab && solid.g - solid.r < STANDS;
			vec4 light = texelFetch(lit, to, 0);
			// The ground: the colour of the last free texel is kept at the foot of a wall.
			if (!stands) {
				vec3 paint = texelFetch(ground_paint, to, 0).rgb;
				vec3 got = sunlit(f.sun.y) * (light.g >= 2.0 ? light.g - 2.0 : light.g);
				got += f.sun.w * f.fill.rgb * (slab ? f.fill.w : 1.0);
				got += passed_on(at, 0.0, vec3(0.0, 1.0, 0.0));
				ground_glow = paint * paint * got;
				sunny = light.rb;
			}
			vec3 wall_glow = vec3(0.0);
			vec3 wall_dark = vec3(0.0);
			vec3 top_glow = vec3(0.0);
			vec3 slab_colour = vec3(0.0);
			if (slab) {
				vec4 paint = texelFetch(slab_paint, to, 0);
				slab_colour = paint.rgb * paint.rgb;
				vec2 face = vec2(cos(paint.a * PI), sin(paint.a * PI));
				face *= dot(face, way) > 0.0 ? -1.0 : 1.0;
				if (stands && !was_solid) {
					vec3 normal = vec3(face.x, 0.0, face.y);
					vec2 before = at + face * 0.5;
					wall_dark = slab_colour * (f.sun.w * f.fill.rgb * f.fill.w
						+ passed_on(before, min(1.5, 0.5 * (solid.b - solid.r)), normal));
					wall_glow = wall_dark
						+ slab_colour * f.sun.w * sunlit(dot(normal, f.sun.xyz));
				}
				vec3 top = texelFetch(top_paint, to, 0).rgb;
				top_glow = top * top * f.sun.w * (sunlit(f.sun.y) * step(2.0, light.g) + f.fill.rgb);
			}
			vec3 crown_below = vec3(0.0);
			vec3 crown_above = vec3(0.0);
			bool has_crown = leaves.z > 0.02;
			if (has_crown) {
				vec3 s = texelFetch(crown_paint, to, 0).rgb;
				s *= s;
				float mu = max(f.sun.y, 0.05);
				for (int c = 0; c < 3; c++) {
					vec2 out_light = crown_light(s[c], light.a, mu);
					crown_above[c] = out_light.x;
					crown_below[c] = out_light.y;
				}
				float open = 1.0 - exp(-leaves.z);
				vec3 flux = f.sun.w * sunlit(mu);
				crown_below *= flux;
				crown_above *= flux;
				crown_below += f.sun.w * s * f.fill.rgb * 0.25 * open;
				crown_above += f.sun.w * s * f.fill.rgb * 0.5 * open;
			}
			for (int k = 0; k < SLICES; k++) {
				float y = high[k];
				if (low[k] >= roof[k]) {
					continue;
				}
				float ground_at = min(atan(solid.r - y, r), roof[k]);
				if (slab && !stands && solid.b < y) {
					ground_at = low[k];  // a roof seen from above hides what lies under it
				}
				if (ground_at > low[k]) {
					add(sums[k], ground_glow, way, low[k], ground_at);
					low[k] = ground_at;
				}
				if (slab) {
					if (stands || solid.b < y) {
						float top_at = min(atan(solid.b - y, r), roof[k]);
						if (top_at > low[k]) {
							if (was_solid || !stands) {
								add(sums[k], top_glow, way, low[k], top_at);
							} else {
								float from = clamp(atan(sunny.x - y, r), low[k], top_at);
								float until = clamp(atan(sunny.y - y, r), from, top_at);
								add(sums[k], wall_dark, way, low[k], from);
								add(sums[k], wall_glow, way, from, until);
								add(sums[k], wall_dark, way, until, top_at);
							}
							low[k] = top_at;
						}
					} else {
						float under = max(atan(solid.g - y, r), low[k]);
						if (under < roof[k]) {
							vec3 back = slab_colour * passed_on(at, solid.g - solid.r - 0.2, vec3(0.0, -1.0, 0.0));
							add(sums[k], back, way, under, roof[k]);
							roof[k] = under;
						}
					}
				}
				if (has_crown) {
					if (y < leaves.y) {
						float from_top = min(min(atan(leaves.y - y, r), canopy[k]), roof[k]);
						float to_low = max(atan(leaves.x - y, r), low[k]);
						if (to_low < from_top) {
							// From the side of the sun a crown shows its lit face, from the other its depth.
							float steep = clamp(sin(from_top), 0.0, 1.0);
							float lit_side = (0.5 - 0.5 * dot(way, sun_way)) * (1.0 - steep);
							add(sums[k], mix(crown_below, crown_above, lit_side), way, to_low, from_top);
							canopy[k] = to_low;
						}
					} else {
						float top_at = min(atan(leaves.y - y, r), roof[k]);
						if (top_at > low[k] && leaves.z > 0.7) {
							add(sums[k], crown_above, way, low[k], top_at);
							low[k] = top_at;
						}
					}
				}
			}
			was_solid = stands;
		}
		for (int k = 0; k < SLICES; k++) {
			add(sums[k], f.far_ground.rgb, way, low[k], min(0.0, roof[k]));
		}
	}
	// From radiosity to light received: E(n) = c0 + c.n, exact when the light below is even.
	// Of the twelve numbers eight are kept: what leans sideways has one strength for all colours,
	// and takes the hue of the light that is not explained by the ground (c0 + c.y). Against the
	// path tracer this costs 0.001 of error and saves a third of the reads.
	ivec2 to = wrapped(column, imageSize(around).x);
	for (int k = 0; k < SLICES; k++) {
		mat4x3 out_light = sums[k].light * (wide / PI);
		// A column inside the wall of a room holds the light of both its sides: mixed with its neighbours it
		// would let the day in along the foot of the room. Empty, it leaves a little shade there.
		if (room_wall && high[k] < own.b) {
			out_light = mat4x3(0.0);
		}
		imageStore(around, ivec3(to, k),
			vec4(out_light[3] * 0.25, dot(out_light[0], LUMA) * 0.5));
		imageStore(below, ivec3(to, k),
			vec4(out_light[1] * 0.5, dot(out_light[2], LUMA) * 0.5));
	}
}
#endif
