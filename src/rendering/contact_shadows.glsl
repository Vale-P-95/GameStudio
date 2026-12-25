#[versions]

plain = "";
many_points = "#define MANY_POINTS";

#[compute]
#version 450

#VERSION_DEFINES

// Small shadows of the sun, found in the depth of the picture itself. The screen is swept
// along lines that all pass through the point where the sun would be drawn: seen from there,
// "towards the sun" is just "along the line". A group reads one stretch of a line once and its
// 64 pixels share the readings, so a long march costs two or three readings a pixel, not sixty.
//
// The idea of the shared line is that of Bend Studio (Days Gone, SIGGRAPH 2023); the way the
// lines are laid out, the test and the code are ours.

layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;

// Reversed Z, this frame. With MSAA one point of each pixel is read: the depth the engine makes
// of all of them is their average, a thing that floats between the blade and the ground.
#ifdef MANY_POINTS
layout(set = 0, binding = 0) uniform sampler2DMS depth_now;
#else
layout(set = 0, binding = 0) uniform sampler2D depth_now;
#endif
layout(r8, set = 0, binding = 1) uniform restrict writeonly image2D shade_out;  // 1 = sun

layout(push_constant, std430) uniform Params {
	vec2 sun;  // where the lines meet, in pixels, first the axis of the march
	ivec2 size;  // of the picture, in the same order
	int upright;  // 1 = the lines run down the screen, 0 = across
	int start;  // first column (or row) of the block, on the side away from the sun
	int onward;  // +1 or -1: which way the sun is
	int first_line;
	float anchor;  // distance from `sun` at which the lines are one pixel apart
	float depth_far;  // depth = depth_far + depth_scale / metres
	float depth_scale;
	float sunward;  // metres of depth gained for every metre towards the sun
	int steps;  // most pixels marched
	float reach;  // metres
	float thickness;  // metres
	float distance_end;  // metres
	float strength;
	float pixel_angle;  // size of a pixel one metre away
	float solid;  // 1 = only what fills its pixels, for the ground and the things on it
	float spare_1;
}
p;

const int GROUP = 64;
const int MOST = 128;  // GROUP plus the longest march
// Two neighbours further apart than this share are two things, not one slope.
const float TORN = 0.025;
// Width (m) of what is found torn, a blade: where a pixel is wider its shadow pales.
const float FINE = 0.01;
const float BROAD = 0.04;  // the same when only solid things count

shared float near_by[MOST];  // 1 / metres, times depth_scale
shared float covers[MOST];  // how much of the line that thing covers there

ivec2 on_screen(int along, int across) {
	return p.upright == 1 ? ivec2(across, along) : ivec2(along, across);
}

float reading(int along, int across) {
	ivec2 at = clamp(ivec2(along, across), ivec2(0), p.size - 1);
	ivec2 pixel = on_screen(at.x, at.y);
	float depth = texelFetch(depth_now, pixel, 0).r;
#ifdef MANY_POINTS
	if (p.solid > 0.5) {
		// The farthest point of the pixel: a blade that does not fill it is not there, neither to
		// give a shadow nor to take one, and what would flicker is left out.
		for (int i = 1; i < textureSamples(depth_now); i++) {
			depth = min(depth, texelFetch(depth_now, pixel, i).r);
		}
	}
#endif
	return depth - p.depth_far;
}

// The depth where the line crosses this column. Between two pixels of one surface it is weighed;
// between two things, `own` is that of the pixel itself and the answer that of the nearer one,
// so that a blade as thin as a pixel does not slip between the lines: it `covers` a part of it.
float on_line(int along, float line, out float own, out float part_covered) {
	float across = p.sun.y + line * (float(along) + 0.5 - p.sun.x) / p.anchor - 0.5;
	int low = int(floor(across));
	float part = across - float(low);
	float a = reading(along, low);
	float b = reading(along, low + 1);
	if (abs(a - b) > TORN * max(a, b)) {
		own = part < 0.5 ? a : b;
		float metres = p.depth_scale / max(max(a, b), 1e-9);
		part_covered = min(1.0, 1.5 * (a > b ? 1.0 - part : part));
		part_covered *= min(1.0, (p.solid > 0.5 ? BROAD : FINE) / (metres * p.pixel_angle));
		return max(a, b);
	}
	own = mix(a, b, part);
	part_covered = 1.0;
	return own;
}

void main() {
	int me = int(gl_LocalInvocationID.x);
	float line = float(p.first_line + int(gl_WorkGroupID.x));
	int along = p.start + p.onward * me;
	float here;
	float covered;
	near_by[me] = on_line(along, line, here, covered);
	covers[me] = covered;
	if (me < p.steps) {
		int ahead = along + p.onward * GROUP;
		float unused;
		// Past the edge of the picture nothing is known: nothing shades.
		near_by[me + GROUP] = ahead < 0 || ahead >= p.size.x ? 0.0 : on_line(ahead, line, unused, covered);
		covers[me + GROUP] = covered;
	}
	memoryBarrierShared();
	barrier();

	if (along < 0 || along >= p.size.x) {
		return;
	}
	float away = float(along) + 0.5 - p.sun.x;
	if (away * p.anchor <= 0.0) {
		return;  // the other side of the sun: another block does it
	}
	int across = int(floor(p.sun.y + line * away / p.anchor));
	if (across < 0 || across >= p.size.y) {
		return;
	}
	float aside = float(across) + 0.5 - p.sun.y;
	bool mine = p.upright == 1 ? abs(aside) < abs(away) : abs(aside) <= abs(away);
	// Where lines run closer than pixels, one of them writes and the others leave.
	if (!mine || abs(aside * p.anchor / away - line) > 0.5) {
		return;
	}

	float shade = 0.0;
	float metres = here > 0.0 ? p.depth_scale / here : 1e9;
	if (metres < p.distance_end) {
		// How many pixels the reach covers, seen from here.
		float gone = metres + p.reach * p.sunward;
		float pixels = gone > 0.0 ? abs(away) * abs(1.0 - metres / gone) : float(p.steps);
		pixels = min(pixels, float(p.steps));
		float to_metres = metres * metres / p.depth_scale;
		float pixel = metres * p.pixel_angle;
		float bias = pixel * 1.5;
		float slope = here * float(p.onward) / away;
		// A ray that runs into the picture leaps in depth from pixel to pixel: allow for it.
		float thick = p.thickness + abs(slope) * to_metres;
		int last = min(int(ceil(pixels)), p.steps);
		for (int i = 1; i <= last && shade < 0.98; i++) {
			// Along a ray 1 / metres changes evenly on the screen: one line, no divisions.
			float ray = here + slope * float(i);
			float front = (near_by[me + i] - ray) * to_metres - bias;
			// In front of the ray, but not so far in front as to be another thing altogether.
			float hit = covers[me + i] * clamp(front / (pixel + 0.004), 0.0, 1.0);
			hit *= clamp((thick - front) / (thick * 0.4), 0.0, 1.0);
			float along_ray = float(i) / (pixels + 1.0);
			shade = max(shade, hit * clamp(2.0 - 2.0 * along_ray, 0.0, 1.0));
		}
		shade *= clamp(4.0 - 4.0 * metres / p.distance_end, 0.0, 1.0) * p.strength;
	}
	imageStore(shade_out, on_screen(along, across), vec4(1.0 - shade));
}
