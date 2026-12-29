shader_type spatial;
// On trial: sabbia.gdshader without the sums that do not reach the picture. Only harbour_trials
// uses it, to compare and time the two on a graphics card.
// The sand of the harbour, dry beach and bed alike, laid in the world (neither mesh has UVs).
// Five states picked by height over the sea and by how wet the swell left it, and the prints of
// who walks on it, only in light and shade so that feet and ground still meet.

#include "res://assets/art/shaders/harbour_shore.gdshaderinc"

const int PRINTS = 48;
// Metres covered by one tile of the textures.
const float TILE = 1.9;
// Metres covered by the picture of one print, and the height its red channel spans (m).
const vec2 SOLE = vec2(0.22, 0.44);

uniform sampler2D dry_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dry_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D firm_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D firm_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ripple_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ripple_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D shell_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D shell_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D trod_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D trod_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sole_dry : filter_linear_mipmap, repeat_disable;
uniform sampler2D sole_wet : filter_linear_mipmap, repeat_disable;

// The gravel of a built shore and the damp sand by its pools, by the colour of its vertices: red is
// how far the pools are (up to a half), green how damp, blue the gravel. The bed has none: white.
uniform sampler2D gravel_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pool_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pool_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_spots : hint_default_black, filter_linear_mipmap, repeat_enable;

// x, z, heading (rad), and how much is left of it, plus 2 for a left foot; below zero it was
// trodden on wet sand.
uniform vec4 prints[PRINTS];
uniform int print_count = 0;
// x, z of the two corners of the ground the prints can touch.
uniform vec4 print_box = vec4(-1e9, -1e9, 1e9, 1e9);

varying vec3 world_at;
varying vec3 world_normal;

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

// Height (m), broken sand and how wet it was when trodden, at a point.
vec3 trodden(vec2 at) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < print_count; i++) {
		vec2 off = at - prints[i].xy;
		if (dot(off, off) > 0.07) {
			continue;
		}
		float c = cos(prints[i].z);
		float s = sin(prints[i].z);
		// Toes towards the heading, which is the top of the picture.
		vec2 uv = vec2(off.x * c - off.y * s, -(off.x * s + off.y * c)) / SOLE + 0.5;
		if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) {
			continue;
		}
		bool wet = prints[i].w < 0.0;
		float left = abs(prints[i].w);
		// The picture is a right boot: the left one is its mirror.
		if (left > 1.5) {
			left -= 2.0;
			uv.x = 1.0 - uv.x;
		}
		vec2 there = wet ? textureLod(sole_wet, uv, 0.0).rg : textureLod(sole_dry, uv, 0.0).rg;
		sum.x += (there.r - 0.5) * (wet ? 0.026 : 0.042) * left;
		sum.y = max(sum.y, there.g * left);
		sum.z = max(sum.z, wet ? smoothstep(0.0, -0.004, (there.r - 0.5) * 0.026) * left : 0.0);
	}
	return sum;
}

// Adds one state, taken twice so that its tile does not show from above: `turned` chooses
// between the tile as it is and the same one turned and a little larger.
void lay(sampler2D albedo, sampler2D bumps_of, float weight, vec2 uv, vec2 other, float turned,
		vec4 grads, vec4 other_grads, inout vec3 colour, inout vec2 tilt) {
	if (weight < 0.004) {
		return;
	}
	if (turned < 0.996) {
		float w = weight * (1.0 - turned);
		colour += textureGrad(albedo, uv, grads.xy, grads.zw).rgb * w;
		tilt += (textureGrad(bumps_of, uv, grads.xy, grads.zw).xy * 2.0 - 1.0) * w;
	}
	if (turned > 0.004) {
		float w = weight * turned;
		colour += textureGrad(albedo, other, other_grads.xy, other_grads.zw).rgb * w;
		vec2 n = textureGrad(bumps_of, other, other_grads.xy, other_grads.zw).xy * 2.0 - 1.0;
		// Turned back with the tile: 38 degrees.
		tilt += vec2(n.x * 0.788 - n.y * 0.616, n.x * 0.616 + n.y * 0.788) * w;
	}
}

void fragment() {
	vec2 at = world_at.xz;
	vec3 left = shore_at(world_at, at, world_normal.y);
	float over = world_at.y - sea_level;
	float rough_edge = (shore_noise(at * 1.3) - 0.5) * 0.07 + (shore_noise(at * 5.0) - 0.5) * 0.025;

	float under = 1.0 - smoothstep(-0.14, 0.0, over + rough_edge);
	float firm = max(left.x, 1.0 - smoothstep(0.07, 0.17, over + rough_edge)) * (1.0 - under);
	// Shell grit lies in drifts where the higher waves give up.
	float shells = 1.0 - smoothstep(0.025, 0.065, abs(over + rough_edge - 0.17));
	if (shells > 0.0) {
		shells *= smoothstep(0.42, 0.68, shore_noise(at * 0.55 + 7.0) * 0.7 + shore_noise(at * 2.1) * 0.3);
	}
	float high = (1.0 - firm) * (1.0 - under) * (1.0 - shells);
	float walked = 0.0;
	if (high > 0.0) {
		walked = smoothstep(0.62, 0.8, shore_noise(at * 0.45 + 19.0) * 0.75 + shore_noise(at * 1.9) * 0.25);
	}
	firm *= 1.0 - shells;

	vec2 uv = at / TILE;
	vec2 other = vec2(uv.x * 0.788 + uv.y * 0.616, -uv.x * 0.616 + uv.y * 0.788) * 0.83 + 0.37;
	float turned = 0.0;
	if (firm + shells + high > 0.0) {
		turned = smoothstep(0.4, 0.6, shore_noise(at * 0.6 + 3.0) * 0.75 + shore_noise(at * 2.7) * 0.25);
	}
	vec4 grads = vec4(dFdx(uv), dFdy(uv));
	vec4 other_grads = vec4(dFdx(other), dFdy(other));
	float total = max(under + firm + shells + high, 0.001);
	vec3 colour = vec3(0.0);
	vec2 tilt = vec2(0.0);
	lay(ripple_albedo, ripple_normal, under / total, uv, other, 0.0, grads, other_grads, colour, tilt);
	lay(firm_albedo, firm_normal, firm / total, uv, other, turned, grads, other_grads, colour, tilt);
	lay(shell_albedo, shell_normal, shells / total, uv, other, turned, grads, other_grads, colour, tilt);
	lay(dry_albedo, dry_normal, high * (1.0 - walked) / total, uv, other, turned, grads, other_grads, colour, tilt);
	lay(trod_albedo, trod_normal, high * walked / total, uv, other, turned, grads, other_grads, colour, tilt);
	if (COLOR.r < 0.999) {
		// The same tones as spiaggia.gdshader, or the edge of the pools would show as a line.
		float pools = 1.0 - min(COLOR.r * 2.0, 1.0);
		float damp = COLOR.g + (texture(gravel_spots, at / 3.7).g - 0.5) * 0.35;
		vec3 mud = texture(pool_albedo, at / 1.9).rgb * vec3(0.62, 0.66, 0.70);
		mud *= mix(0.98, 0.34, smoothstep(0.18, 0.75, damp));
		colour = mix(colour, mud, pools);
		tilt = mix(tilt, (texture(pool_normal, at / 1.9).xy * 2.0 - 1.0) * 1.9, pools);
		float spots = texture(gravel_spots, at / 3.7).g * 0.5 + (texture(gravel_spots, at / 0.9).b - 0.5) * 0.35;
		float stones = smoothstep(0.5, 0.68, COLOR.b * 0.75 + spots);
		colour = mix(colour, texture(gravel_albedo, at / 1.3).rgb, stones);
		tilt = mix(tilt, texture(gravel_normal, at / 1.3).xy * 2.0 - 1.0, stones);
	}
	// Broad patches of tone.
	colour *= 0.92 + 0.16 * shore_noise(at * 0.27 + 11.0);

	vec3 mark = vec3(0.0);
	vec2 slope = vec2(0.0);
	if (print_count > 0 && all(greaterThanEqual(at, print_box.xy))
			&& all(lessThanEqual(at, print_box.zw))) {
		mark = trodden(at);
		float e = 0.005;
		slope = vec2(trodden(at + vec2(e, 0.0)).x - trodden(at - vec2(e, 0.0)).x,
				trodden(at + vec2(0.0, e)).x - trodden(at - vec2(0.0, e)).x) / (2.0 * e);
	}

	// Under the sea there is no film to shine: the water over it has its own mirror.
	float film = left.y * left.y * smoothstep(-0.25, 0.0, over);
	// The wet state is already darker than the dry one: only a little more for the water in it.
	colour *= mix(1.0, 0.72, left.x);
	colour *= 1.0 - 0.06 * mark.y * (1.0 - left.x) - clamp(-mark.x * 9.0, 0.0, 0.2) - 0.14 * mark.z;

	vec2 lean = vec2(tilt.x, -tilt.y) * (1.0 - 0.55 * film) - slope * 1.2;
	vec3 face = normalize(world_normal + vec3(lean.x, 0.0, lean.y));
	float shine = mix(mix(0.93, 0.6, left.x), 0.1, film);
	// The water standing in a print is not a mirror: it would read as a white sticker.
	shine = mix(shine, max(shine, 0.4), mark.z);
	NORMAL = normalize((VIEW_MATRIX * vec4(face, 0.0)).xyz);
	ALBEDO = mix(colour, vec3(0.86, 0.89, 0.88), left.z * 0.85);
	ROUGHNESS = mix(shine, 0.7, left.z);
	SPECULAR = 0.35;
}
