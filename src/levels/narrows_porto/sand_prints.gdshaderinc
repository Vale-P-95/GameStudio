// The prints on the sand of the harbour, read from two FootprintField: a fine map near the eye and a
// wide one that carries the trail away. They never move a vertex: the hole is a search along the
// look for its bottom, its shadow a search towards the sun.
//
// Reads for each pixel: none in a square of the maps without prints; 1 near one; inside a print near the eye up to
// 2 + PRINT_DIG_STEPS + PRINT_SHADE_STEPS, far from it 1.

const int PRINT_DIG_STEPS = 6;
const int PRINT_SHADE_STEPS = 5;
// What fills the channels of both maps (HarbourSand.DEEPEST, STEEPEST): metres, rise over run.
const float PRINT_DEEPEST = 0.10;
const float PRINT_STEEPEST = 2.0;
// Metres from the eye where a hole stops having a bottom and a shadow of its own.
const vec2 PRINT_DIG_FADE = vec2(6.0, 9.0);

uniform sampler2D near_map : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_transparent;
uniform sampler2D wide_map : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_transparent;
// xy = middle, z = metres from it where the prints end (0 = none), w = 1 / width of the map.
uniform vec4 near_window = vec4(0.0);
uniform vec4 wide_window = vec4(0.0);
// The squares of each map that hold a print, a bit each, and how many squares on a side.
uniform uvec2 near_trodden = uvec2(0u);
uniform uvec2 wide_trodden = uvec2(0u);
const int NEAR_SQUARES = 8;
const int WIDE_SQUARES = 6;
// Towards the sun, in world space; zero when there is none.
uniform vec3 near_sun = vec3(0.0);

struct SandPrint {
	float height; // over the untouched sand (m)
	vec2 slope;
	float dry; // 0..1 how trodden, in dry sand and in wet
	float wet;
	float shade; // 0..1 how much its walls hide the sun
	vec2 shift; // from the point on the flat sand to the one seen in the hole (m)
};

vec4 print_read(sampler2D map, vec2 uv, vec2 along_x, vec2 along_y) {
	return (textureGrad(map, uv, along_x, along_y) * 255.0 - 128.0) / 127.0;
}

float print_inside(vec2 spot, vec4 window) {
	vec2 away = abs(spot - window.xy);
	return 1.0 - smoothstep(window.z * 0.85, window.z, max(away.x, away.y));
}

bool print_square(vec2 uv, uvec2 trodden, int squares) {
	ivec2 slot = min(ivec2(fract(uv) * float(squares)), ivec2(squares - 1));
	int bit = slot.y * squares + slot.x;
	uint word = bit < 32 ? trodden.x : trodden.y;
	return ((word >> uint(bit & 31)) & 1u) != 0u;
}

// What is pressed in the sand at `spot` (world xz), seen along `look` (eye to spot, world).
SandPrint print_at(vec2 spot, vec3 look) {
	SandPrint found = SandPrint(0.0, vec2(0.0), 0.0, 0.0, 0.0, vec2(0.0));
	vec2 step_x = dFdx(spot);
	vec2 step_y = dFdy(spot);
	float near = near_window.z > 0.0 ? print_inside(spot, near_window) : 0.0;
	float wide = near < 1.0 && wide_window.z > 0.0 ? print_inside(spot, wide_window) : 0.0;
	bool in_near = near > 0.0 && print_square(spot * near_window.w, near_trodden, NEAR_SQUARES);
	bool in_wide = wide > 0.0 && print_square(spot * wide_window.w, wide_trodden, WIDE_SQUARES);
	if (!in_near && !in_wide) {
		return found;
	}
	vec4 kept = vec4(0.0);
	if (in_near) {
		float scale = near_window.w;
		vec2 along_x = step_x * scale;
		vec2 along_y = step_y * scale;
		kept = print_read(near_map, spot * scale, along_x, along_y);
		float eye = length(look);
		float dig = 1.0 - smoothstep(PRINT_DIG_FADE.x, PRINT_DIG_FADE.y, eye);
		if (abs(kept.r) + abs(kept.a) > 0.012 && dig > 0.0) {
			vec2 at = spot;
			float deep = max(-kept.r, 0.0);
			if (deep > 0.0) {
				// Down the look to the bottom, at most as along a look of 14 degrees.
				vec2 run = look.xz / max(-look.y, 0.25 * eye) * PRINT_DEEPEST * dig;
				float upper = 0.0;
				float upper_gap = deep;
				float stride = deep * 1.5 / float(PRINT_DIG_STEPS);
				float reached = 0.0;
				for (int i = 0; i < PRINT_DIG_STEPS; i++) {
					reached += stride;
					float gap = -print_read(near_map, (spot + run * reached) * scale, along_x, along_y).r - reached;
					if (gap <= 0.0) {
						reached = mix(upper, reached, upper_gap / max(upper_gap - gap, 1e-4));
						break;
					}
					upper = reached;
					upper_gap = gap;
				}
				found.shift = run * reached;
				at = spot + found.shift;
				kept = print_read(near_map, at * scale, along_x, along_y);
			}
			if (near_sun.y > 0.02) {
				// From there towards the sun: what stands over the ray hides it.
				vec2 run = near_sun.xz / max(near_sun.y, 0.1) * PRINT_DEEPEST;
				float stride = (0.3 - kept.r) / float(PRINT_SHADE_STEPS);
				stride = min(stride, 0.22 / max(length(run), 1e-4) / float(PRINT_SHADE_STEPS));
				float over = 0.0;
				for (int i = 0; i < PRINT_SHADE_STEPS; i++) {
					float climbed = stride * (float(i) + 0.6);
					float wall = print_read(near_map, (at + run * climbed) * scale, along_x, along_y).r;
					over = max(over, wall - kept.r - climbed);
				}
				found.shade = smoothstep(0.01, 0.20, over) * dig * near;
			}
		}
		kept *= near;
	}
	if (in_wide) {
		kept += print_read(wide_map, spot * wide_window.w, step_x * wide_window.w, step_y * wide_window.w)
				* wide * (1.0 - near);
	}
	found.height = kept.r * PRINT_DEEPEST;
	found.slope = kept.gb * PRINT_STEEPEST;
	found.dry = max(kept.a, 0.0);
	found.wet = max(-kept.a, 0.0);
	return found;
}
