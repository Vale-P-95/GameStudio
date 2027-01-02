#[compute]
#version 450

// Draws a small square of the footprint map from the list of prints that cross it. The list is the
// truth and the map only shows it: a print grows, softens and fades because the square is drawn
// again with the clock of now, so nothing is copied, blurred or lost when the viewer comes back.
// The map wraps around: every texel stands for one place of the ground near the viewer.

layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;

// r = height over the untouched ground, in units of `deepest`. gb = slope along world x and z, in
// units of `steepest`. a = how trodden (0..1): above zero in snow and dry sand, below zero in mud
// and wet sand. Zero is the byte
// 128: the engine does not show scripts a format with a sign.
layout(set = 0, binding = 0, rgba8) uniform restrict writeonly image2D prints_map;

struct Print {
	vec2 at;
	vec2 way; // where the toes point
	vec2 size; // width and length (m)
	float born;
	float life; // seconds, 0 = for ever
	float depth; // (m)
	float kind; // 0 boot, 1 paw, 2 hoof, 3 furrow; negative (-1 - kind) for a left foot
	float surface; // 0 snow, 1 mud, 2 dry sand to 3 wet sand
	float seed;
	float lifted; // when the foot left and when the water came: below zero, not yet
	float washed;
	float push; // 0..1 how hard the foot pushed off
	float spare;
};

layout(set = 0, binding = 1, std430) restrict readonly buffer Prints {
	Print prints[];
} list;

layout(push_constant, std430) uniform Order {
	ivec2 corner; // of the square, in texels of the world
	ivec2 size;
	int first;
	int count;
	float texel; // (m)
	float now;
	float press_seconds;
	float deepest; // what fills a channel of the map
	float steepest;
	float wash_seconds;
} order;

// By surface, snow then mud: half width of a fresh wall, of an old one, width of the raised edge
// (m), height of that edge as a share of the depth.
const vec4 GROUND[2] = vec4[2](vec4(0.016, 0.060, 0.036, 0.20), vec4(0.011, 0.042, 0.022, 0.42));

// How much of the depth the ground between the toes sinks.
const float LEAN = 0.28;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
	vec2 cell = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x),
			mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x), f.y);
}

float ellipse(vec2 p, vec2 middle, vec2 radius) {
	return (length((p - middle) / radius) - 1.0) * min(radius.x, radius.y);
}

float bump(float x, float middle, float width) {
	float t = (x - middle) / width;
	return exp(-t * t);
}

// Distance from the edge of the shape (m, negative inside) and how much of the depth it reaches.
// `p` is in metres with the toes towards +y and the inner side of the foot towards -x.
vec2 boot(vec2 p, vec2 size, float detail) {
	float t = p.y / size.y;
	float radius = size.x * (0.37 - 0.09 * bump(t, -0.10, 0.10) + 0.13 * smoothstep(-0.05, 0.20, t));
	float side = p.x - size.x * 0.10 * (bump(t, -0.08, 0.14) - bump(t, 0.42, 0.20));
	float past = p.y - clamp(p.y, size.y * -0.5 + size.x * 0.37, size.y * 0.5 - size.x * 0.44);
	// The arch hardly touches; heel and toes dig in.
	float dig = 1.0 - 0.55 * bump(t, -0.11, 0.055) + 0.12 * bump(t, 0.40, 0.12);
	float bars = smoothstep(0.35, 0.65, abs(fract(p.y / 0.042) - 0.5) * 2.0);
	dig -= 0.20 * bars * detail * smoothstep(0.0, 0.012, radius - abs(side));
	return vec2(length(vec2(side, past)) - radius, dig);
}

vec2 paw(vec2 p, vec2 size) {
	vec2 q = vec2(abs(p.x), p.y);
	vec2 s = size;
	// The heel pad is wide behind and has three lobes; the claws stand apart from the toes.
	float pad = ellipse(p, vec2(0.0, -0.20) * s, vec2(0.31, 0.19) * s);
	pad = min(pad, ellipse(q, vec2(0.19, -0.30) * s, vec2(0.15, 0.13) * s));
	pad = min(pad, ellipse(p, vec2(0.0, -0.08) * s, vec2(0.19, 0.14) * s));
	float toes = ellipse(q, vec2(0.155, 0.25) * s, vec2(0.105, 0.145) * s);
	toes = min(toes, ellipse(q, vec2(0.38, 0.06) * s, vec2(0.105, 0.140) * s));
	float claws = ellipse(q, vec2(0.165, 0.455) * s, vec2(0.030, 0.060) * s);
	claws = min(claws, ellipse(q, vec2(0.435, 0.255) * s, vec2(0.030, 0.055) * s));
	float dig = toes < pad ? 1.0 : 0.88;
	return claws < min(toes, pad) ? vec2(claws, 0.6) : vec2(min(toes, pad), dig);
}

vec2 hoof(vec2 p, vec2 size) {
	vec2 q = vec2(abs(p.x) - size.x * 0.26 + p.y * 0.10, p.y);
	return vec2(ellipse(q, vec2(0.0), vec2(0.21, 0.50) * size), 1.0 + 0.2 * p.y / size.y);
}

vec2 furrow(vec2 p, vec2 size) {
	float past = p.y - clamp(p.y, (size.x - size.y) * 0.5, (size.y - size.x) * 0.5);
	// Shallow where the foot leaves the snow.
	return vec2(length(vec2(p.x, past)) - size.x * 0.5, 0.75 - 0.5 * p.y / size.y);
}

// A boot in sand. Damp, it is cut clean and keeps the bars of the sole. Dry, it stands only while the
// foot is in it: then every bit of wall lets go in its own moment, until no slope is steeper than
// sand can hold (about 34 degrees), and the bottom fills with what came down.
void sand_boot(Print one, vec2 at, vec2 p, float age, inout float height, inout float tread) {
	float wet = clamp(one.surface - 2.0, 0.0, 1.0);
	float along = p.y / one.size.y;
	// The heel comes first and the toes after it.
	float left = smoothstep(0.0, order.press_seconds, age - clamp(along + 0.5, 0.0, 1.0) * 0.05);
	float old = one.life > 0.0 ? clamp(age / one.life, 0.0, 1.0) : 0.0;
	float washed = one.washed < 0.0 ? 0.0 : clamp((order.now - one.washed) / order.wash_seconds, 0.0, 1.0);
	left *= one.washed < 0.0 ? 1.0 - smoothstep(0.55, 1.0, old) : 1.0 - washed;

	float slid = 0.0;
	if (one.lifted >= 0.0) {
		float waits = noise(at * 41.0 + one.seed * 50.0) * 0.32 + noise(at * 9.0) * 0.14;
		slid = smoothstep(0.0, 1.0, (order.now - one.lifted - waits) / 0.5);
	}
	slid = max(slid * mix(1.0, 0.06, wet), washed);
	float push = one.push * (one.lifted < 0.0 ? 0.0 : 1.0) * (1.0 - wet * 0.6);

	float fine = 1.0 - smoothstep(0.012, 0.030, order.texel);
	vec2 shape = boot(p, one.size, wet * fine * (1.0 - old));
	// Sand does not keep a smooth outline: the drier and the looser, the more it is broken.
	float torn = (noise(at * 31.0 + 7.0) - 0.5) * 0.7 + (noise(at * 73.0 + 19.0) - 0.5) * 0.5;
	shape.x += torn * mix(mix(0.008, 0.020, slid), 0.004, wet);
	// The toes dig in as they leave, and throw what they take behind them.
	float depth = one.depth * (1.0 + (one.seed - 0.5) * 0.3);
	float toes = smoothstep(0.02, 0.34, along);
	depth *= mix(shape.y, 1.0, slid * 0.7) * (1.0 + push * (0.55 * toes - 0.20 * (1.0 - toes)));
	depth *= 1.0 - 0.24 * slid;

	float wall = mix(mix(0.018, max(depth * 1.25, 0.018), slid), 0.007, wet);
	wall = max(wall, order.texel * 0.75);
	float press = 1.0 - smoothstep(-wall, wall * 0.9, shape.x);

	float lump = noise(at * 15.0 + one.seed * 9.0);
	float edge = mix(mix(0.022, 0.036, slid), 0.010, wet) + wall * 0.4;
	float past_edge = (shape.x - edge) / edge;
	float rim = exp(-past_edge * past_edge) * mix(mix(0.42, 0.30, slid), 0.22, wet) * one.depth;
	rim *= 0.55 + 0.9 * lump;
	rim *= 1.0 - (0.22 + 0.45 * push) * clamp(along * 2.0, -1.0, 1.0);
	// The little heap behind the toes of who runs.
	vec2 heap = (p - vec2(0.0, -0.62) * one.size) / (one.size * vec2(0.62, 0.20));
	rim += push * 0.5 * one.depth * exp(-dot(heap, heap)) * (0.5 + lump);

	height += rim * left * (1.0 - press) * step(-0.006, height);
	height = mix(height, min(height, -depth * left), press);
	float mark = left * max(press, 0.35 * clamp(rim / max(one.depth * 0.4, 0.001), 0.0, 1.0));
	if (mark > abs(tread)) {
		tread = wet > 0.5 ? -mark : mark;
	}
}

// Height (m) and tread at a place of the ground.
vec2 ground_at(vec2 at) {
	float height = 0.0;
	float tread = 0.0;
	// The crumbs belong to the place and not to the print, so they stay still while it softens.
	float grain = noise(at * 17.0 + 40.0) - 0.5;
	float lump = noise(at * 11.0);
	vec2 ragged = vec2(noise(at * 23.0 + 7.0), noise(at * 23.0 + 91.0)) - 0.5;
	for (int i = order.first; i < order.first + order.count; i++) {
		Print one = list.prints[i];
		vec2 off = at - one.at;
		float reach = length(one.size) * 0.5 + 0.12;
		float age = order.now - one.born;
		if (dot(off, off) > reach * reach || (one.life > 0.0 && age >= one.life)) {
			continue;
		}
		int kind = int(one.kind < 0.0 ? -1.0 - one.kind : one.kind);
		if (one.surface > 1.5) {
			vec2 q = vec2(dot(off, vec2(-one.way.y, one.way.x)), dot(off, one.way));
			q.x *= one.kind < 0.0 ? -1.0 : 1.0;
			sand_boot(one, at, q, age, height, tread);
			continue;
		}
		vec4 soil = GROUND[one.surface > 0.5 ? 1 : 0];
		// A print loses its edges soon and its depth slowly; the last part of its life fills it.
		float old = one.life > 0.0 ? clamp(age / one.life, 0.0, 1.0) : 0.12;
		float soft = 1.0 - pow(1.0 - old, 2.5);
		float left = (1.0 - 0.45 * old) * (1.0 - smoothstep(0.72, 1.0, old));
		left *= smoothstep(0.0, order.press_seconds, age);

		off += ragged * mix(0.011, 0.004, one.surface);
		vec2 p = vec2(dot(off, vec2(-one.way.y, one.way.x)), dot(off, one.way));
		p.x *= one.kind < 0.0 ? -1.0 : 1.0;
		// The bars of a sole are lost where the texels are too large to hold them.
		float detail = (1.0 - smoothstep(0.0, 0.25, old)) * (1.0 - smoothstep(0.012, 0.030, order.texel));
		vec2 shape = kind == 0 ? boot(p, one.size, detail)
				: kind == 1 ? paw(p, one.size)
				: kind == 2 ? hoof(p, one.size) : furrow(p, one.size);

		float wall = max(mix(soil.x, soil.y, soft), order.texel * 0.75);
		float press = 1.0 - smoothstep(-wall, wall * 0.7, shape.x);
		float depth = one.depth * shape.y * (1.0 + (one.seed - 0.5) * 0.25);
		depth += grain * 0.012 * (1.0 - soft);
		// The whole foot leans on the ground: what stands between the toes sinks a little too.
		float around = kind == 1 ? ellipse(p, vec2(0.0), one.size * vec2(0.52, 0.54)) : shape.x;
		float lean = kind == 1 ? (1.0 - smoothstep(-0.05, 0.015, around)) * LEAN : 0.0;
		float down = max(press, lean);

		float edge = soil.z + wall * 0.5;
		float past_edge = (around - edge) / edge;
		float rim = exp(-past_edge * past_edge) * soil.w * one.depth;
		rim *= (0.55 + 0.9 * lump) * (1.0 - 0.75 * soft);
		// The foot leaves by pushing back.
		rim *= 1.0 - 0.45 * p.y / one.size.y;
		height += rim * left * (1.0 - down) * step(-0.02, height);
		// A new foot flattens the edges that were there and never fills a deeper hole.
		height = mix(height, min(height, -depth * left), press);
		height = min(height, mix(height, -depth * left * LEAN, lean / LEAN));
		float mark = left * mix(1.0, 0.65, old) * max(press, lean);
		if (mark > abs(tread)) {
			tread = one.surface > 0.5 ? -mark : mark;
		}
	}
	return vec2(height, tread);
}

void main() {
	ivec2 inside = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(inside, order.size))) {
		return;
	}
	ivec2 cell = order.corner + inside;
	ivec2 side = imageSize(prints_map);
	ivec2 slot = cell - side * ivec2(floor(vec2(cell) / vec2(side)));
	vec4 kept = vec4(0.0);
	if (order.count > 0) {
		vec2 at = (vec2(cell) + 0.5) * order.texel;
		float reach = order.texel * 0.5;
		vec2 east = ground_at(at + vec2(reach, 0.0));
		vec2 west = ground_at(at - vec2(reach, 0.0));
		vec2 south = ground_at(at + vec2(0.0, reach));
		vec2 north = ground_at(at - vec2(0.0, reach));
		vec2 mean = (east + west + south + north) * 0.25;
		vec2 slope = vec2(east.x - west.x, south.x - north.x) / order.texel;
		kept = clamp(vec4(mean.x / order.deepest, slope / order.steepest, mean.y), -1.0, 1.0);
	}
	imageStore(prints_map, slot, (round(kept * 127.0) + 128.0) / 255.0);
}
