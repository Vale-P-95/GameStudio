// Footprints on snow and mud, read from the map of FootprintField. Include it in the shader of a
// ground and call `footprints_on(...)` at the end of fragment(), when colour and normal are ready.
// It never moves a vertex: the relief is made of a bent normal, a short search along the look for
// the bottom of the print, and a short search towards the sun for its shadow.
//
// Reads of the map for each pixel: none outside the window, 1 on ground nobody walked on, and
// 1 + dig_steps + 1 + shade_steps inside a print.

uniform sampler2D footprint_map : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_transparent;
// xy = middle, z = metres from it where the prints end (0 = no field), w = 1 / width of the map.
uniform vec4 footprint_window = vec4(0.0);
// Towards the sun or the moon, in world space; zero when there is none.
uniform vec3 footprint_sun = vec3(0.0);
uniform float footprint_relief : hint_range(0.0, 2.0) = 1.0;
// How much of its true depth the bottom slides under the edge. All of it hides the toes from an eye
// that looks along the ground, and the print is no longer recognised.
uniform float footprint_dig : hint_range(0.0, 1.0) = 0.5;
uniform int footprint_dig_steps : hint_range(0, 12) = 4;
uniform int footprint_shade_steps : hint_range(0, 8) = 4;
// Metres from the eye where the bottom of a print stops sliding under its edge, and its reads end.
uniform vec2 footprint_dig_fade = vec2(5.0, 9.0);
// Snow pressed at the bottom of a print, and mud that lets the water out. They multiply the ground.
uniform vec3 footprint_snow_tint : source_color = vec3(0.74, 0.83, 0.95);
uniform vec3 footprint_mud_tint : source_color = vec3(0.50, 0.47, 0.46);
uniform vec3 footprint_shade_tint : source_color = vec3(0.66, 0.70, 0.86);
uniform float footprint_mud_roughness : hint_range(0.0, 1.0) = 0.38;

const float FOOTPRINT_DEEPEST = 0.25;
const float FOOTPRINT_STEEPEST = 2.5;

struct Footprint {
	float height; // over the untouched ground (m)
	vec2 slope; // of that height, along world x and z
	float tread; // 0..1 how trodden
	float mud; // 0 snow, 1 mud
	float shade; // 0..1 how much the walls of the print hide the sun
};

vec4 footprint_read(vec2 spot, vec2 along_x, vec2 along_y) {
	vec4 kept = textureGrad(footprint_map, spot * footprint_window.w, along_x, along_y);
	return (kept * 255.0 - 128.0) / 127.0;
}

// What is pressed in the ground at `spot` (world xz), seen from `away` (eye to spot, world).
Footprint footprint_at(vec2 spot, vec3 away) {
	Footprint found = Footprint(0.0, vec2(0.0), 0.0, 0.0, 0.0);
	vec2 along_x = dFdx(spot) * footprint_window.w;
	vec2 along_y = dFdy(spot) * footprint_window.w;
	vec2 from_middle = abs(spot - footprint_window.xy);
	float far = max(from_middle.x, from_middle.y);
	if (far >= footprint_window.z) {
		return found;
	}
	vec4 kept = footprint_read(spot, along_x, along_y);
	if (abs(kept.r) + abs(kept.a) < 0.006) {
		return found;
	}
	vec2 at = spot;
	float deep = max(-kept.r, 0.0);
	float eye = length(away);
	float dig = footprint_dig * (1.0 - smoothstep(footprint_dig_fade.x, footprint_dig_fade.y, eye));
	if (footprint_dig_steps > 0 && deep > 0.0 && dig > 0.0) {
		// The look enters the print here and goes down to its bottom, at most as far as a wall
		// seen at 14 degrees.
		vec2 run = away.xz / max(-away.y, 0.25 * eye) * FOOTPRINT_DEEPEST * dig;
		float upper = 0.0;
		float upper_gap = deep;
		float lower = deep * 1.6;
		float stride = lower / float(footprint_dig_steps);
		float reached = 0.0;
		for (int i = 0; i < footprint_dig_steps; i++) {
			reached += stride;
			float gap = -footprint_read(spot + run * reached, along_x, along_y).r - reached;
			if (gap <= 0.0) {
				reached = mix(upper, reached, upper_gap / max(upper_gap - gap, 1e-4));
				break;
			}
			upper = reached;
			upper_gap = gap;
		}
		at = spot + run * reached;
		kept = footprint_read(at, along_x, along_y);
	}
	if (footprint_shade_steps > 0 && footprint_sun.y > 0.02) {
		// From the bottom towards the sun: whatever stands over the ray hides it.
		vec2 run = footprint_sun.xz / max(footprint_sun.y, 0.08);
		float to_top = 0.22 - kept.r;
		float stride = to_top / float(footprint_shade_steps);
		run *= FOOTPRINT_DEEPEST;
		float longest = 0.34 / max(length(run), 1e-4);
		stride = min(stride, longest / float(footprint_shade_steps));
		float over = 0.0;
		for (int i = 0; i < footprint_shade_steps; i++) {
			float climbed = stride * (float(i) + 0.7);
			float wall = footprint_read(at + run * climbed, along_x, along_y).r;
			over = max(over, wall - kept.r - climbed);
		}
		found.shade = smoothstep(0.0, 0.16, over);
	}
	float near = 1.0 - smoothstep(footprint_window.z * 0.78, footprint_window.z, far);
	found.height = kept.r * FOOTPRINT_DEEPEST * near;
	found.slope = kept.gb * FOOTPRINT_STEEPEST * footprint_relief * near;
	found.tread = abs(kept.a) * near;
	found.mud = step(kept.a, -0.004);
	found.shade *= near;
	return found;
}

// Presses the prints in a ground already painted. `spot` and `eye` are world positions, `view` is
// VIEW_MATRIX, `normal` is in view space like NORMAL.
void footprints_on(vec3 spot, vec3 eye, mat4 view, inout vec3 colour, inout vec3 normal,
		inout float rough) {
	if (footprint_window.z <= 0.0) {
		return;
	}
	Footprint print = footprint_at(spot.xz, spot - eye);
	normal = normalize(normal + mat3(view) * vec3(-print.slope.x, 0.0, -print.slope.y));
	vec3 tint = mix(footprint_snow_tint, footprint_mud_tint, print.mud);
	// The deeper, the less sky reaches it.
	float closed = clamp(-print.height / 0.16, 0.0, 1.0);
	colour *= mix(vec3(1.0), tint, print.tread * (0.55 + 0.45 * closed));
	// A wall that already looks away from the sun has no light left to lose.
	float lit = clamp(dot(normal, mat3(view) * footprint_sun) * 3.0 + 1.0, 0.0, 1.0);
	colour *= mix(vec3(1.0), footprint_shade_tint, print.shade * lit);
	rough = mix(rough, footprint_mud_roughness, print.tread * print.mud);
}
