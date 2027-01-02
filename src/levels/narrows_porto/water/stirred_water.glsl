#[compute]
#version 450
// The water around who plays, worked out: waves made by what moves in it, that spread each length at
// its own speed, slow down and bend over the shallows, go round posts and come back from walls.
// Three steps by `push.what`: 0 begins (scroll, bodies), 1 solves, 2 ends (moves the water, draws).
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

// Height, its speed, foam, depth of the water (0: nothing but stone or sand there).
layout(rgba32f, set = 0, binding = 0) uniform restrict image2D before;
layout(rgba32f, set = 0, binding = 1) uniform restrict image2D now;
layout(r32f, set = 0, binding = 2) uniform restrict image2D gains_a;
layout(r32f, set = 0, binding = 3) uniform restrict image2D gains_b;
// For the sea shader: slope, height, foam.
layout(rgba16f, set = 0, binding = 4) uniform restrict writeonly image2D seen;
layout(set = 0, binding = 5) uniform sampler2D sea_map;
layout(set = 0, binding = 6) uniform sampler2D edge_map;

struct Thing {
	vec4 place;   // x, z, cos and sin of its heading
	vec4 was;     // the same one tick ago, in the water that moved meanwhile
	vec4 size;    // half length, half width, how deep now, how deep a tick ago (m)
	vec4 foam;    // foam it leaves (x)
};
layout(set = 0, binding = 7, std430) restrict readonly buffer Things {
	Thing things[];
};

layout(push_constant, std430) uniform Push {
	vec2 corner;      // of the square (x, z)
	ivec2 shift;      // cells it has gone since the tick before
	vec2 map_corner;
	float map_side;
	float edge_side;
	vec2 edge_corner;
	float level;
	float cell;
	float delta;
	int what;
	int count;
	int flip;
} push;

// Found in numbers, so that long waves run as in deep water and short ones behind them:
// about 1.7 m/s for waves of 2 m, 1 m/s for half a metre.
const float SPEED2 = 6.5;
const float SPREAD = 0.0253;
const float LOSS = 0.15;
const float SMOOTH = 0.0015;
const float TAKES = 0.6;
const float FOAM_LASTS = 2.6;

int side;

bool is_out(ivec2 p) {
	return any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, ivec2(side)));
}

// How much of the cell a thing fills (m of water): flat under it, soft at its rim.
float filled(vec2 at, vec4 place, vec2 half_size, float deep) {
	vec2 off = at - place.xy;
	vec2 inside = vec2(off.x * place.z + off.y * place.w, off.y * place.z - off.x * place.w);
	float far = dot(inside / half_size, inside / half_size);
	return deep * exp(-far * far);
}

void begin(ivec2 p) {
	vec2 at = push.corner + (vec2(p) + 0.5) * push.cell;
	ivec2 from = p + push.shift;
	vec3 had = is_out(from) ? vec3(0.0) : imageLoad(before, from).xyz;
	float bed = textureLod(sea_map, (at - push.map_corner) / push.map_side, 0.0).a;
	float depth = max(push.level - bed, 0.0);
	vec2 on_edges = (at - push.edge_corner) / push.edge_side;
	if (all(greaterThan(on_edges, vec2(0.0))) && all(lessThan(on_edges, vec2(1.0)))
			&& textureLod(edge_map, on_edges, 0.0).r < 0.06) {
		depth = 0.0;
	}
	float deep_enough = min(depth, 0.5) * 2.0;
	for (int i = 0; i < push.count; i++) {
		Thing t = things[i];
		if (distance(at, t.place.xy) > max(t.size.x, t.size.y) * 2.2 + 0.2) {
			continue;
		}
		float is = filled(at, t.place, t.size.xy, t.size.z);
		float was = filled(at, t.was, t.size.xy, t.size.w);
		had.x += clamp(is - was, -0.04, 0.04) * TAKES;
		had.z = max(had.z, t.foam.x * smoothstep(0.1, 0.5, filled(at, t.place, t.size.xy, 1.0)));
	}
	if (depth <= 0.005) {
		had = vec3(0.0);
	}
	// No wave stands higher than the water it is in.
	had.x = clamp(had.x, -0.3 * deep_enough, 0.3 * deep_enough);
	imageStore(now, p, vec4(had, depth));
}

// Height beside a cell: stone gives back what comes to it.
float high_at(ivec2 p, float mine) {
	if (is_out(p)) {
		return mine;
	}
	vec4 there = imageLoad(now, p);
	return there.w > 0.005 ? there.x : mine;
}

float gain_at(ivec2 p, float mine) {
	if (is_out(p) || imageLoad(now, p).w <= 0.005) {
		return mine;
	}
	return push.flip == 0 ? imageLoad(gains_a, p).r : imageLoad(gains_b, p).r;
}

const ivec2 BESIDE[4] = ivec2[](ivec2(1, 0), ivec2(-1, 0), ivec2(0, 1), ivec2(0, -1));

void solve(ivec2 p) {
	vec4 here = imageLoad(now, p);
	float found = 0.0;
	if (here.w > 0.005) {
		float bends = -4.0 * here.x;
		for (int i = 0; i < 4; i++) {
			bends += high_at(p + BESIDE[i], here.x);
		}
		float cell2 = push.cell * push.cell;
		// In the shallows all waves go alike, and slowly.
		float shallow = tanh(here.w * 3.0);
		float k = SPREAD * shallow * shallow / cell2;
		found = SPEED2 * tanh(here.w * 1.5) * bends / cell2;
		if (push.count >= 0) {
			float mine = push.flip == 0 ? imageLoad(gains_a, p).r : imageLoad(gains_b, p).r;
			for (int i = 0; i < 4; i++) {
				found += k * gain_at(p + BESIDE[i], mine);
			}
		}
		found /= 1.0 + 4.0 * k;
	}
	if (push.flip == 0) {
		imageStore(gains_b, p, vec4(found));
	} else {
		imageStore(gains_a, p, vec4(found));
	}
}

void end(ivec2 p) {
	vec4 here = imageLoad(now, p);
	float gain = push.flip == 0 ? imageLoad(gains_a, p).r : imageLoad(gains_b, p).r;
	float east = high_at(p + BESIDE[0], here.x);
	float west = high_at(p + BESIDE[1], here.x);
	float south = high_at(p + BESIDE[2], here.x);
	float north = high_at(p + BESIDE[3], here.x);
	// Toward the sides of the square the waves die out: none comes back from there.
	ivec2 in_from = min(p, ivec2(side - 1) - p);
	float rim = clamp(1.0 - float(min(in_from.x, in_from.y)) / 20.0, 0.0, 1.0);
	float dies = rim * rim * 6.0;
	float speed = (here.y + gain * push.delta) * exp(-(LOSS + dies) * push.delta);
	float high = here.x * (1.0 - dies * 0.5 * push.delta) + speed * push.delta;
	high += SMOOTH * (east + west + south + north - 4.0 * here.x);
	vec2 slope = vec2(east - west, south - north) / (2.0 * push.cell);
	float foam = here.z * exp(-push.delta / FOAM_LASTS);
	foam = max(foam, smoothstep(0.35, 0.8, length(slope)) * 0.7);
	if (here.w <= 0.005) {
		high = 0.0;
		speed = 0.0;
		foam = 0.0;
	}
	imageStore(before, p, vec4(high, speed, foam, here.w));
	imageStore(seen, p, vec4(slope, high, foam) * vec4(vec3(1.0 - rim), 1.0 - rim));
}

void main() {
	ivec2 p = ivec2(gl_GlobalInvocationID.xy);
	side = imageSize(now).x;
	if (push.what == 0) {
		begin(p);
	} else if (push.what == 1) {
		solve(p);
	} else {
		end(p);
	}
}
