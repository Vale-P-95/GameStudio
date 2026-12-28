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
uniform float sea_level = -0.3;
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
	float open = open_to_rain(at, facing) * far * smoothstep(sea_level - 0.1, sea_level + 0.1, at.y);
	float hidden = 0.0;
	if (shelter > 0.0) {
		hidden = shelter * far * (1.0 - smoothstep(0.0, 0.55, sky_seen(at, facing)));
	}
	if (open * soak <= 0.003) {
		if (hidden <= 0.003) {
			discard;
		}
		open = 0.0;
	}
	float level = smoothstep(0.2, 0.75, facing.y);
	// A wall only takes what the wind throws at it, and by streaks.
	float streaks = texture(grain, vec2((at.x + at.z) * 0.45, at.y * 0.05)).r;
	float wall = mix(0.6, 1.0, smoothstep(0.3, 0.7, streaks)) * smoothstep(-0.85, -0.15, facing.y);
	float wet = soak * open * mix(wall, 1.0, level);

	// Water stands in broad shallow patches: it fills the joints first, then the slabs that lie low.
	float stone = smoothstep(beach.x, beach.y, at.y);
	float flat_ground = smoothstep(0.88, 0.97, facing.y);
	float pool = flat_ground * stone * open;
	if (pool > 0.0) {
		float under = highest_over(at.xz);
		float broad = texture(grain, at.xz * 0.045).r * 0.7 + texture(grain, at.xz * 0.16).g * 0.3;
		float level_here = under + mix(standing.x, standing.y, smoothstep(0.42, 0.66, broad)) * soak;
		// Beside a wall or on a stair the map is between two heights: no floor to read there.
		float uneven = abs(highest_over(at.xz + vec2(0.3, 0.0)) - highest_over(at.xz - vec2(0.3, 0.0)))
				+ abs(highest_over(at.xz + vec2(0.0, 0.3)) - highest_over(at.xz - vec2(0.0, 0.3)));
		float blur = 0.0006 + length(at_eye) * 0.00012;
		pool *= smoothstep(-blur, 0.0012 + blur, level_here - at.y) * step(uneven, 0.02);
	}

	// What is rough is porous and drinks more; wood drinks too, however smooth.
	float thirst = smoothstep(0.3, 0.75, drawn.w);
	float near = 1.0 - smoothstep(9.0, 20.0, -at_eye.z);
	vec3 up = mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0);
	vec3 skin = normalize(mix(normal, up, max(smoothstep(0.05, 0.6, pool), flat_ground * 0.6)));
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
	EMISSION = sky_farside * hits * 0.35 + mirror.rgb;
	float drunk = clamp(wet * darkening * mix(0.72, 1.0, thirst) + pool * 0.12, 0.0, 0.8);
	ALPHA = 1.0 - (1.0 - drunk) * (1.0 - hidden);
	SPECULAR = 0.42 * max(wet * mix(0.22, 1.0, flat_ground * stone), pool) * (1.0 - mirror.a);
	ROUGHNESS = mix(mix(0.5, 0.3, flat_ground * stone), 0.05, pool);
}
