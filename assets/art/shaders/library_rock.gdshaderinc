// A rock of the 3D library (assets/art/environments/library3d/) laid over a stone that has a paint
// of its own: colour, slope and height from three sides, no UV. The eye looks into the breaks on the
// side that weighs most and the sun leaves them in the shade. The paint of the host stays in charge
// of tint, tide, moss and vertex colour: `rock_paint` turns the texture into light and dark around it.
//
// Use, in a spatial shader without uniforms of these names (it declares the global `sun_glint`):
//   vertex()    v_rock_turn = rock_turn(MODEL_MATRIX);             // a varying mat3
//               v_rock_at = rock_at(MODEL_MATRIX, VERTEX);         // before the host moves VERTEX
//               v_rock_up = rock_up(MODEL_MATRIX, NORMAL);
//   fragment()  if (library_share > 0.0) {
//                   vec3 bump; float sunlit;
//                   vec3 sight = -VIEW * mat3(VIEW_MATRIX);         // to the world: v * M = transpose(M) * v
//                   vec4 rock = library_rock(v_rock_at, v_rock_up, sight * v_rock_turn,
//                       sun_glint.xyz * v_rock_turn, length(VERTEX), bump, sunlit);
//                   paint = rock_paint(paint, rock);
//                   NORMAL = rock_normal(NORMAL, v_rock_turn, VIEW_MATRIX, bump);
//                   AO = rock_shade(sunlit); AO_LIGHT_AFFECT = 0.8 * library_share;
//               }
// Everything the function takes is in the space of the stone, so a scattered boulder keeps its
// drawing however it is turned. A wall whose pieces must share one drawing passes world position,
// world normal, sight and sun, with mat3(1.0) as its turn.
//
// Cost per pixel: 2 reads for each side seen (most pixels: 1 side, at most 3), 1 for the mean colour,
// and up to LOOK_STEPS + SUN_STEPS single-mip reads nearer than library_fade.y.

// Direction to the sun or the moon, set by DayNightCycle.
global uniform vec4 sun_glint;

// Colour with the height in alpha (1 = furthest out) and OpenGL normal with the roughness in alpha.
uniform sampler2D library_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D library_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
// 0 = the painted stone of the host as it was, nothing is read; 1 = all the rock of the library.
uniform float library_share : hint_range(0.0, 1.0) = 0.0;
// Side of the drawing on a stone of scale 1 (m) and depth of its breaks (m).
uniform float library_metres = 2.0;
uniform float library_depth : hint_range(0.0, 0.6) = 0.08;
// How much the drawing follows the scale of an instance: 0 = the same grain on pebble and boulder,
// 1 = a small stone is a small boulder. The depth shrinks with it.
uniform float library_grow : hint_range(0.0, 1.0) = 0.7;
// How much of the hue of the texture shows over the paint of the host.
uniform float library_hue : hint_range(0.0, 1.0) = 0.35;
uniform float library_relief : hint_range(0.0, 2.0) = 1.0;
// The breaks close between these distances from the eye (m); the slopes last three times as far.
uniform vec2 library_fade = vec2(12.0, 26.0);

// Below this weight a side changes less than one step of an 8 bit screen.
const float ROCK_UNSEEN = 0.004;
const int LOOK_STEPS = 8;
const int SUN_STEPS = 3;
// Past the last mip of any texture: the mean of the whole drawing.
const float ROCK_MEAN = 16.0;

vec3 rock_scale(mat4 model) {
	return max(vec3(length(model[0].xyz), length(model[1].xyz), length(model[2].xyz)), vec3(1e-4));
}

// Turn from the space of the stone to the world, without its scale.
mat3 rock_turn(mat4 model) {
	vec3 size = rock_scale(model);
	return mat3(model[0].xyz / size.x, model[1].xyz / size.y, model[2].xyz / size.z);
}

// Place of a vertex on the stone (m of the drawing). The foot of the stone moves the drawing, so two
// stones of the same mesh never show the same breaks.
vec3 rock_at(mat4 model, vec3 vertex) {
	vec3 size = rock_scale(model);
	float grown = pow((size.x + size.y + size.z) / 3.0, library_grow);
	return vertex * size / grown + model[3].xyz * 0.37;
}

vec3 rock_up(mat4 model, vec3 normal) {
	return normalize(normal / rock_scale(model));
}

// Height (0..1) on the side that weighs most.
float rock_height(vec3 p, vec3 share, float lod) {
	vec2 uv = share.x > max(share.y, share.z) ? p.zy : (share.y > share.z ? p.xz : p.xy);
	return textureLod(library_albedo, uv, lod).a;
}

// Walks along `sight` from the skin down to the drawn rock. Returns the way made, in tiles, and in
// `sunlit` how much sun gets there. `depth` is in tiles too.
vec3 rock_look(vec3 p, vec3 up, vec3 sight, vec3 sun, vec3 share, float lod, float depth, out float sunlit) {
	vec3 way = sight / max(-dot(sight, up), 0.30) * depth;
	float gap = 1.0 - rock_height(p, share, lod);
	float before = gap;
	float above = 0.0;
	float down = 0.0;
	for (int i = 1; i <= LOOK_STEPS && gap > 0.0; i++) {
		above = down;
		before = gap;
		down = float(i) / float(LOOK_STEPS);
		gap = 1.0 - down - rock_height(p - way * down, share, lod);
	}
	down = mix(above, down, clamp(before / max(before - gap, 1e-4), 0.0, 1.0));
	vec3 moved = way * down;
	sunlit = 1.0;
	float high = dot(sun, up);
	if (high > 0.02) {
		vec3 out_there = sun / max(high, 0.25) * depth;
		float hidden = 0.0;
		for (int i = 1; i <= SUN_STEPS; i++) {
			// Closer together near the break, where its lip stands.
			float t = float(i) / float(SUN_STEPS);
			t *= t * down;
			hidden = max(hidden, rock_height(p - moved - out_there * t, share, lod) - (1.0 - down) - t);
		}
		sunlit = 1.0 - smoothstep(0.02, 0.20, hidden);
	}
	return moved;
}

// Reads the rock at `at` (m) on a face that looks `up`; `sight` runs from the eye, `sun` towards the
// sun (all in the space of the stone, unit length), `eye` is the distance from the camera (m).
// Returns the colour with the height in alpha; `bump` is the lean of the drawn slopes, `sunlit` is 0
// in the breaks the sun does not reach. Call it only inside a branch on uniforms: it takes derivatives.
vec4 library_rock(vec3 at, vec3 up, vec3 sight, vec3 sun, float eye, out vec3 bump, out float sunlit) {
	up = normalize(up);
	vec3 share = up * up;
	share *= share * share;
	share /= share.x + share.y + share.z;
	// x runs along -z or -x of the stone and the top of the picture is up.
	vec3 p = -at / library_metres;
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	sunlit = 1.0;
	// No depth where two sides weigh the same: the walk would jump from one to the other.
	float most = max(share.x, max(share.y, share.z));
	float open = (1.0 - smoothstep(library_fade.x, library_fade.y, eye)) * smoothstep(0.50, 0.80, most);
	if (open * library_depth > 0.002) {
		float across = length(cross(dx, dy));
		float side = float(textureSize(library_albedo, 0).x);
		float lod = max(0.5 * log2(max(across, 1e-12)) + log2(side), 0.0);
		float depth = library_depth / library_metres * open;
		p -= rock_look(p, up, sight, sun, share, lod, depth, sunlit);
		sunlit = mix(1.0, sunlit, open);
	}
	vec4 rock = vec4(0.0);
	float taken = 0.0;
	bump = vec3(0.0);
	float near = library_relief * (1.0 - smoothstep(library_fade.y, library_fade.y * 3.0, eye));
	if (share.x > ROCK_UNSEEN) {
		rock += textureGrad(library_albedo, p.zy, dx.zy, dy.zy) * share.x;
		taken += share.x;
		if (near > 0.0) {
			vec2 slope = textureGrad(library_normal, p.zy, dx.zy, dy.zy).rg * 2.0 - 1.0;
			bump += vec3(0.0, slope.y, -slope.x) * share.x;
		}
	}
	if (share.y > ROCK_UNSEEN) {
		rock += textureGrad(library_albedo, p.xz, dx.xz, dy.xz) * share.y;
		taken += share.y;
		if (near > 0.0) {
			vec2 slope = textureGrad(library_normal, p.xz, dx.xz, dy.xz).rg * 2.0 - 1.0;
			bump += vec3(-slope.x, 0.0, slope.y) * share.y;
		}
	}
	if (share.z > ROCK_UNSEEN) {
		rock += textureGrad(library_albedo, p.xy, dx.xy, dy.xy) * share.z;
		taken += share.z;
		if (near > 0.0) {
			vec2 slope = textureGrad(library_normal, p.xy, dx.xy, dy.xy).rg * 2.0 - 1.0;
			bump += vec3(-slope.x, slope.y, 0.0) * share.z;
		}
	}
	bump *= near;
	return rock / taken;
}

// The paint of the host carrying the light, the dark and some of the hue of the rock. The texture is
// weighed against its own mean, so any rock of the library keeps the tone the land has chosen.
vec3 rock_paint(vec3 paint, vec4 rock) {
	const vec3 GREY = vec3(0.30, 0.55, 0.15);
	vec3 mean = max(textureLod(library_albedo, vec2(0.5), ROCK_MEAN).rgb, vec3(0.01));
	vec3 tone = mix(vec3(dot(rock.rgb, GREY) / dot(mean, GREY)), rock.rgb / mean, library_hue);
	tone = clamp(tone, vec3(0.20), vec3(2.2)) * mix(0.62, 1.08, smoothstep(0.10, 0.62, rock.a));
	return paint * mix(vec3(1.0), tone, library_share);
}

// Leans the view-space `normal` of the host by `bump`, which lives in the space of the stone.
vec3 rock_normal(vec3 normal, mat3 turn, mat4 view, vec3 bump) {
	return normalize(normal + mat3(view) * (turn * bump) * library_share);
}

// Occlusion of a break the sun does not reach.
float rock_shade(float sunlit) {
	return mix(1.0, mix(0.40, 1.0, sunlit), library_share);
}
