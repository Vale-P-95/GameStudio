shader_type spatial;
// The rain on all that stands in the open, in one pass over the finished picture: it darkens what
// drinks water, and lays on it a film that the engine lights as any other surface, so that sky and
// lanterns shine in it by themselves. Position and normals come from what is already drawn: no
// material has to know of the rain. Under a roof (map of tetti.py) it stays dry.
render_mode blend_premul_alpha, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;

#include "res://assets/art/shaders/harbour_roofs.gdshaderinc"

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform sampler2D normal_roughness : hint_normal_roughness_texture, filter_nearest;
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable, hint_default_black;
// How wet the harbour is by now, and how hard it is raining: stone stays wet after the rain.
uniform float soak : hint_range(0.0, 1.0) = 1.0;
uniform float rain : hint_range(0.0, 1.0) = 1.0;
// A grey sky lights everything the same from the engine: how much of that light is taken back where
// roofs hide the sky. 0 with the sun out.
uniform float shelter : hint_range(0.0, 1.0) = 0.0;
// How much darker the thirstiest stone gets.
uniform float darkening : hint_range(0.0, 1.0) = 0.7;
// How high standing water comes over the floors of the map (m), where there is the least and the
// most of it. The slabs lie 11 to 16 mm over them and the joints 3.
uniform vec2 standing = vec2(-0.004, 0.0165);
global uniform float sea_level;
// Height of the paving of the quay (m), for where a roof hides it from the map.
uniform float quay = 3.5;
// Heights (m) between which the beach, that drinks all the water, gives way to stone.
uniform vec2 beach = vec2(0.5, 1.0);
// Farther than this (m) the film is lost in the air.
uniform vec2 fades = vec2(70.0, 160.0);

global uniform vec3 sky_farside;

void vertex() {
	// The sheet covers the screen; what the engine lights is seen from the eye through each pixel.
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
	vec4 there = INV_PROJECTION_MATRIX * vec4(VERTEX.xy, 0.5, 1.0);
	VERTEX = there.xyz / there.w;
}

float dice(vec2 cell) {
	return fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
}

// Water that runs down a wall: here and there, from its top or from a joint, each run as long and as
// wide as it likes, wavering and thinning out as it goes. `down` metres from the top.
float runs(float across, float height, float down) {
	float wavers = (texture(grain, vec2(across * 0.35, height * 0.22)).r - 0.5) * 0.24;
	float most = 0.0;
	for (int i = 0; i < 2; i++) {
		float width = 0.31 + 0.42 * float(i);
		float place = (across + wavers) / width + float(i) * 7.3;
		float id = floor(place);
		float own = dice(vec2(id, 3.0 + float(i)));
		// One in three starts from the top, the others from a joint of their own.
		float from = own < 0.34 ? down : fract((-height + own * 9.0) / 2.7) * 2.7;
		float reach = mix(0.5, 2.6, dice(vec2(id, 8.0)));
		float body = smoothstep(0.0, 0.05, from) * (1.0 - smoothstep(reach * 0.25, reach, from));
		float half_wide = mix(0.12, 0.42, dice(vec2(id, 13.0))) * (1.0 - 0.5 * clamp(from / reach, 0.0, 1.0));
		float edge = 1.0 - smoothstep(half_wide * 0.4, half_wide, abs(fract(place) - 0.5));
		most = max(most, body * edge * step(0.35, dice(vec2(id, 21.0))));
	}
	return most;
}

// The slope (xz) a drop leaves on standing water: one ring per cell, each in its own time.
vec2 ring_slope(vec2 at, float time) {
	vec2 cell = floor(at);
	float beat = time * 1.5 + dice(cell);
	float age = fract(beat);
	vec2 middle = vec2(dice(cell + floor(beat)), dice(cell.yx + floor(beat) * 1.7)) * 0.4 + 0.3;
	vec2 out_from = fract(at) - middle;
	float far = length(out_from);
	float front = (far - age * 0.3) * 38.0;
	return out_from / max(far, 0.001) * sin(front) * exp(-front * front * 0.12) * (1.0 - age);
}

// The small crown where a drop has just hit.
float crown(vec2 at, float time) {
	vec2 cell = floor(at);
	float beat = time * 2.6 + dice(cell);
	float age = fract(beat) * 5.0;
	vec2 middle = vec2(dice(cell + floor(beat)), dice(cell.yx + floor(beat) * 1.7)) * 0.7 + 0.15;
	float far = length(fract(at) - middle);
	return age >= 1.0 ? 0.0 : smoothstep(0.02, 0.004, abs(far - 0.01 - age * 0.05)) * (1.0 - age);
}

// What stands behind standing water, in its mirror: rgb, and how sure it is. A few steps through the
// picture already drawn, growing with the way they have gone.
vec4 mirrored(vec3 from, vec3 way, mat4 projection, mat4 back, float dither) {
	float step_m = 0.12;
	float gone = step_m * (0.5 + dither * 0.6);
	for (int i = 0; i < 16; i++) {
		vec3 at = from + way * gone;
		vec4 clip = projection * vec4(at, 1.0);
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (clip.w <= 0.0 || any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
			break;
		}
		float depth = textureLod(depth_texture, uv, 0.0).r;
		vec4 hit = back * vec4(uv * 2.0 - 1.0, depth, 1.0);
		float behind = hit.z / hit.w - at.z;
		if (depth > 0.000001 && behind > 0.0 && behind < step_m * 1.6 + 0.15) {
			vec2 rim = smoothstep(vec2(0.0), vec2(0.08), uv) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - uv);
			return vec4(textureLod(screen, uv, 0.0).rgb, rim.x * rim.y);
		}
		step_m *= 1.28;
		gone += step_m;
	}
	return vec4(0.0);
}

// How much of the sky a wet face mirrors: 0 where a wall or the next step stands in the way of it.
float sky_mirrored(vec3 at, vec3 way) {
	float clear = 1.0;
	float gone = 0.3;
	for (int i = 0; i < 5; i++) {
		vec3 there = at + way * gone;
		clear = min(clear, 1.0 - smoothstep(0.02, 0.06 + gone * 0.45, highest_over(there.xz) - there.y));
		gone *= 2.1;
	}
	return clear;
}

void fragment() {
	float depth = texture(depth_texture, SCREEN_UV).r;
	if (depth <= 0.000001 || soak + shelter <= 0.0) {
		discard;
	}
	vec4 there = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	vec3 at_eye = there.xyz / there.w;
	vec3 at = (INV_VIEW_MATRIX * vec4(at_eye, 1.0)).xyz;
	vec4 drawn = texture(normal_roughness, SCREEN_UV);
	vec3 normal = normalize(drawn.xyz * 2.0 - 1.0);
	vec3 facing = mat3(INV_VIEW_MATRIX) * normal;
	float far = 1.0 - smoothstep(fades.x, fades.y, length(at_eye));
	// Beyond 25 m fewer looks at the roofs: the difference is under a pixel.
	bool distant = -at_eye.z > 25.0;
	float open = open_to_rain(at, facing, distant ? 2 : 1) * far * smoothstep(sea_level - 0.1, sea_level + 0.1, at.y);
	// In the open the sky is whole: only what a roof is near to has to look for it.
	float sky = open < 0.999 || facing.y < 0.5 ? sky_seen(at, facing, distant ? 2 : 1) : 1.0;
	// Wet walls outside are darker: what is under cover has to stay below them, or the edge between
	// the two goes and a round arch looks pointed (tools/godot/harbour_sky/sagome.py).
	float dark = min(shelter * (1.0 + 0.2 * soak), 0.9);
	float hidden = dark * far * (1.0 - smoothstep(0.15, 0.72, sky));
	// What looks down only sees the ground.
	hidden = max(hidden, dark * far * 0.85 * smoothstep(-0.1, -0.7, facing.y));
	float level = smoothstep(0.2, 0.75, facing.y);
	// A wall takes what the wind throws at it, what runs down from its top, and what bounces up from
	// the ground at its foot.
	float side_on = abs(facing.x) > abs(facing.z) ? at.z : at.x;
	float wall = smoothstep(-0.85, -0.15, facing.y);
	float bounced = 0.0;
	if (level < 1.0) {
		vec2 out_of = normalize(facing.xz + vec2(1e-4));
		float top = highest_over(at.xz - out_of * 0.3);
		float foot = highest_over(at.xz + out_of * 0.7);
		float bounce = 1.0 - smoothstep(0.15, 0.75 + 0.5 * texture(grain, vec2(side_on * 0.21, 0.3)).r, at.y - foot);
		wall *= max(0.62 + 0.38 * runs(side_on, at.y, top - at.y), bounce);
		// The splashes reach in under the eaves as well, if it rains before them.
		float before = open_to_rain(vec3(at.x + out_of.x * 0.8, foot + 0.05, at.z + out_of.y * 0.8), vec3(0.0, 1.0, 0.0), 2);
		bounced = bounce * step(foot, at.y + 0.1) * before * wall * far;
	}
	float wet = soak * open * mix(wall, 1.0, level);
	wet = max(wet, soak * bounced);
	// Water stands in broad shallow patches: it fills the joints first, then the slabs that lie low.
	float stone = smoothstep(beach.x, beach.y, at.y);
	float under = facing.y > -0.3 ? highest_over(at.xz) : at.y + 1.0;
	// Cracks and chipped edges of the paving are filled by the film: there the height tells it is
	// ground, not the way the stone turns, or each crack would show as a black line without a shine.
	float ground = step(abs(at.y - under), 0.03) * stone;
	float even = 0.0;
	if (ground > 0.0) {
		vec4 around = abs(vec4(
				highest_over(at.xz + vec2(0.3, 0.0)), highest_over(at.xz - vec2(0.3, 0.0)),
				highest_over(at.xz + vec2(0.0, 0.3)), highest_over(at.xz - vec2(0.0, 0.3))) - under);
		// A slope of a roof goes on on both sides; a floor beside a wall goes on on one.
		ground = step(min(around.x, around.y) + min(around.z, around.w), 0.02);
		// Right against the wall, though, the map is between two heights, and no water is read there.
		even = step(max(max(around.x, around.y), max(around.z, around.w)), 0.02);
	}
	// Under the eaves the map sees the roof: there the paving is known by its own height.
	ground = max(ground, step(abs(at.y - quay), 0.03) * step(-0.3, facing.y));
	float flat_ground = max(smoothstep(0.88, 0.97, facing.y), ground);
	// Under the eaves the floor is only damp: enough to shine at the lanterns.
	float damp = 0.0;
	if (open < 0.9 && at.y > beach.y) {
		damp = soak * far * (1.0 - open) * flat_ground * smoothstep(0.02, 0.4, sky);
	}
	float pool = ground * even * open;
	// Around the pools the film is thicker, and shines more.
	float film = 0.0;
	if (pool > 0.0) {
		float broad = texture(grain, at.xz * 0.045).r * 0.7 + texture(grain, at.xz * 0.16).g * 0.3;
		film = smoothstep(0.3, 0.56, broad) * pool * soak;
		float level_here = under + mix(standing.x, standing.y, smoothstep(0.38, 0.6, broad)) * soak;
		float blur = 0.0006 + length(at_eye) * 0.00012;
		pool *= smoothstep(-blur, 0.0012 + blur, level_here - at.y);
	}

	if (max(max(wet, damp), hidden) <= 0.003) {
		discard;
	}

	// What is rough is porous and drinks more; wood drinks too, however smooth.
	float thirst = smoothstep(0.3, 0.75, drawn.w);
	float near = 1.0 - smoothstep(9.0, 20.0, -at_eye.z);
	vec3 up = mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0);
	vec3 skin = normalize(mix(normal, up, max(smoothstep(0.05, 0.6, pool), flat_ground * mix(0.6, 0.82, film))));
	float hits = 0.0;
	if (near > 0.0 && rain > 0.0 && level > 0.5) {
		vec2 slope = ring_slope(at.xz * 2.7, TIME) + ring_slope(at.xz * 3.9 + 7.0, TIME * 1.17);
		skin = normalize(skin + mat3(VIEW_MATRIX) * vec3(slope.x, 0.0, slope.y) * 0.3 * max(pool, flat_ground * 0.35) * near * rain);
		hits = (crown(at.xz * 3.1, TIME) + crown(at.xz * 4.7 + 3.0, TIME * 1.13)) * near * rain * open;
	}
	vec4 mirror = vec4(0.0);
	if (pool > 0.04) {
		vec3 look = normalize(at_eye);
		float dither = dice(floor(FRAGCOORD.xy));
		mirror = mirrored(at_eye, reflect(look, skin), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, dither);
		float grazing = 1.0 - clamp(dot(-look, skin), 0.0, 1.0);
		mirror.a *= pool;
		mirror.rgb *= (0.03 + 0.97 * pow(grazing, 5.0)) * mirror.a;
	}
	NORMAL = skin;
	LIGHT_VERTEX = at_eye;
	ALBEDO = vec3(0.0);
	// Where something hides the sky, stone mirrors other stone, much like itself. Only the light of
	// the sky changes: the lanterns shine on it all the same.
	vec3 away = mat3(INV_VIEW_MATRIX) * reflect(normalize(at_eye), skin);
	RADIANCE = vec4(textureLod(screen, SCREEN_UV, 0.0).rgb * 0.7, 1.0 - sky_mirrored(at, away));
	EMISSION = sky_farside * hits * 0.35 + mirror.rgb;
	float drunk = clamp(wet * darkening * mix(0.85, 1.0, thirst) + damp * 0.2 + max(pool, film * 0.6) * 0.12, 0.0, 0.84);
	ALPHA = 1.0 - (1.0 - drunk) * (1.0 - hidden);
	// Thin rims and weave: where the surface turns within a pixel there is no mirror to see. The
	// ground is broad, and keeps its own up to the joints.
	float broken = max(1.0 - smoothstep(0.15, 0.7, length(fwidth(facing))), ground);
	SPECULAR = 0.42 * broken * max(damp * 0.8, max(wet * mix(0.22, 1.0, flat_ground * stone), pool)) * (1.0 - mirror.a);
	ROUGHNESS = mix(mix(0.5, mix(0.27, 0.15, film), flat_ground * stone), 0.05, pool);
}
