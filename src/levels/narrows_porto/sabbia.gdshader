shader_type spatial;
// The sand of the harbour, dry beach and bed alike, laid in the world (neither mesh has UVs).
// Five states picked by height over the sea and by how wet the swell left it, and the prints of
// who walks on it, only in light and shade so that feet and ground still meet.

#include "res://assets/art/shaders/harbour_shore.gdshaderinc"
#include "res://src/levels/narrows_porto/sand_prints.gdshaderinc"

// Metres covered by one tile of the textures.
const float TILE = 1.9;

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

// The gravel of a built shore and the damp sand by its pools, by the colour of its vertices: red is
// how far the pools are (up to a half), green how damp, blue the gravel. The bed has none: white.
uniform sampler2D gravel_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pool_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pool_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_spots : hint_default_black, filter_linear_mipmap, repeat_enable;

// The last two feet on wet sand: x, z, how much it is still squeezed dry round them (0-1).
uniform vec4 squeezed[2];

// How high the sea stood in the last hours (m, HarbourSea.stood): under x the sand it left is still
// soaked, over y it is dry again. Both are the level of now, or lower, where no tide falls.
uniform vec2 stood = vec2(-100.0);
// Metres under y where the sand is as dark as it gets: as EBB_FADES in harbour_sand.gd.
const float EBB_FADES = 0.45;

varying vec3 world_at;
varying vec3 world_normal;

void vertex() {
	world_at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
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
	SandPrint mark = print_at(at, world_at - CAMERA_POSITION_WORLD);
	vec3 left = shore_at(world_at, at, world_normal.y);
	float over = world_at.y - sea_level;
	float rough_edge = (shore_noise(at * 1.3) - 0.5) * 0.07 + (shore_noise(at * 5.0) - 0.5) * 0.025;

	float under = 1.0 - smoothstep(-0.14, 0.0, over + rough_edge);
	// What the tide uncovered: damp from the top down, soaked where the sea has just been.
	float ebbed = 0.0;
	float soaked = 0.0;
	float ripples_left = 0.0;
	if (stood.y > sea_level + 0.02 && world_at.y < stood.y + 0.3) {
		float broad = shore_noise(at * 0.33 + 5.0) * 0.7 + shore_noise(at * 1.1) * 0.3 - 0.5;
		float high_by = world_at.y + broad * 0.5 + rough_edge;
		ebbed = (1.0 - smoothstep(stood.y - EBB_FADES, stood.y, high_by)) * smoothstep(0.02, 0.3, stood.y - sea_level);
		soaked = ebbed * (1.0 - smoothstep(stood.x - 0.25, stood.x + 0.25, high_by));
		// The ripples of the bed stay as the water left them, and wear down where it has been gone longer.
		ripples_left = ebbed * smoothstep(0.3, 0.55, 0.5 - broad + 0.25 * soaked);
		under = max(under, ripples_left);
	}
	float firm = max(max(left.x, ebbed), 1.0 - smoothstep(0.07, 0.17, over + rough_edge)) * (1.0 - under);
	// Shell grit lies in drifts where the higher waves give up.
	float shells = 1.0 - smoothstep(0.025, 0.065, abs(over + rough_edge - 0.17));
	shells *= 1.0 - ebbed;
	if (shells > 0.0) {
		shells *= smoothstep(0.42, 0.68, shore_noise(at * 0.55 + 7.0) * 0.7 + shore_noise(at * 2.1) * 0.3);
	}
	float high = (1.0 - firm) * (1.0 - under) * (1.0 - shells);
	float walked = 0.0;
	if (high > 0.0) {
		walked = smoothstep(0.62, 0.8, shore_noise(at * 0.45 + 19.0) * 0.75 + shore_noise(at * 1.9) * 0.25);
	}
	firm *= 1.0 - shells;

	// Dry sand that was moved is loose: it has the grain of the trodden one.
	if (mark.dry > 0.1) {
		walked = max(walked, smoothstep(0.1, 0.7, mark.dry));
	}
	vec2 uv = (at + mark.shift) / TILE;
	vec2 other = vec2(uv.x * 0.788 + uv.y * 0.616, -uv.x * 0.616 + uv.y * 0.788) * 0.83 + 0.37;
	float turned = 0.0;
	if (firm + shells + high > 0.0) {
		turned = smoothstep(0.4, 0.6, shore_noise(at * 0.6 + 3.0) * 0.75 + shore_noise(at * 2.7) * 0.25);
	}
	// Of the flat sand: in a hole the point seen jumps from wall to bottom.
	vec4 grads = vec4(dFdx(at), dFdy(at)) / TILE;
	vec4 other_grads = vec4(grads.x * 0.788 + grads.y * 0.616, -grads.x * 0.616 + grads.y * 0.788,
			grads.z * 0.788 + grads.w * 0.616, -grads.z * 0.616 + grads.w * 0.788) * 0.83;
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
		vec3 mud = texture(pool_albedo, at / 1.9).rgb;
		// Dry, it is the same pale sand as the beach: only what the pools wet is dark.
		mud *= mix(vec3(2.10, 2.20, 2.70), vec3(0.62, 0.66, 0.70), smoothstep(0.27, 0.52, damp));
		mud *= mix(0.98, 0.34, smoothstep(0.18, 0.75, damp));
		colour = mix(colour, mud, pools);
		tilt = mix(tilt, (texture(pool_normal, at / 1.9).xy * 2.0 - 1.0) * 1.9, pools);
		float spots = texture(gravel_spots, at / 3.7).g * 0.5 + (texture(gravel_spots, at / 0.9).b - 0.5) * 0.35;
		float stones = smoothstep(0.5, 0.68, COLOR.b * 0.75 + spots);
		colour = mix(colour, texture(gravel_albedo, at / 1.3).rgb, stones);
		tilt = mix(tilt, texture(gravel_normal, at / 1.3).xy * 2.0 - 1.0, stones);
	}
	// The sea leaves its last water between the ripples: their hollows are the darker part of the texture.
	float left_over = 0.0;
	if (soaked * ripples_left > 0.01) {
		const vec3 GREY = vec3(0.33);
		float about = dot(textureLod(ripple_albedo, uv, 5.0).rgb, GREY);
		left_over = soaked * ripples_left * smoothstep(0.0, 0.11, 1.0 - dot(colour, GREY) / max(about, 0.01));
	}
	// Broad patches of tone.
	colour *= 0.92 + 0.16 * shore_noise(at * 0.27 + 11.0);

	// Under the sea there is no film to shine: the water over it has its own mirror.
	float film = max(left.y * left.y, left_over * 0.9) * smoothstep(-0.25, 0.0, over);
	// The wet state is already darker than the dry one: only a little more for the water in it.
	float wet = max(left.x, ebbed * 0.7 + soaked * 0.7);
	colour *= mix(1.0, 0.72, wet);
	// Weight on wet sand opens its grains and the water sinks in: it pales round the foot, then
	// darkens again.
	float pale = 0.0;
	if (wet > 0.0 && squeezed[0].z + squeezed[1].z > 0.0) {
		for (int i = 0; i < 2; i++) {
			if (squeezed[i].z > 0.0) {
				pale = max(pale, squeezed[i].z * (1.0 - smoothstep(0.10, 0.24, length(at - squeezed[i].xy))));
			}
		}
		pale *= wet;
		film *= 1.0 - pale;
		colour *= 1.0 + 0.30 * pale;
	}
	vec2 lean = vec2(tilt.x, -tilt.y) * (1.0 - 0.55 * film);
	if (mark.dry + mark.wet + abs(mark.height) + abs(mark.slope.x) + abs(mark.slope.y) > 0.0) {
		// Under the dry crust the sand is damp, and less sky gets down there.
		float deep = clamp(-mark.height / 0.05, 0.0, 1.0);
		colour *= mix(vec3(1.0), vec3(0.80, 0.76, 0.72), mark.dry * deep);
		colour *= 1.0 - mark.wet * (0.10 + 0.20 * clamp(-mark.height / 0.010, 0.0, 1.0)) * (1.0 - pale);
		// What a shadow takes away is the sun alone: much at noon, little when it is low over the sea.
		float sunny = near_sun.y / (near_sun.y + 0.28);
		// A wall that turns away from it and one that another wall hides are the same shadow, once.
		vec3 pressed = normalize(vec3(-mark.slope.x, 1.0, -mark.slope.y));
		float away = clamp(1.0 - dot(pressed, near_sun) / max(near_sun.y, 0.05), 0.0, 1.0);
		float hidden = max(mark.shade, near_sun.y > 0.02 ? away : 0.0);
		colour *= mix(vec3(1.0), vec3(0.10, 0.12, 0.16), hidden * sunny);
		lean -= mark.slope * (1.0 - hidden * sunny);
	}
	vec3 face = normalize(world_normal + vec3(lean.x, 0.0, lean.y));
	float shine = mix(mix(0.93, 0.6, wet), 0.1, film);
	// Soaked sand shines on the side of each ripple, not as a mirror.
	shine = mix(shine, min(shine, 0.38), soaked * (1.0 - pale));
	// The water standing in a print is not a mirror: it would read as a white sticker.
	shine = mix(shine, max(shine, 0.4), mark.wet);
	NORMAL = normalize((VIEW_MATRIX * vec4(face, 0.0)).xyz);
	ALBEDO = mix(colour, vec3(0.86, 0.89, 0.88), left.z * 0.85);
	ROUGHNESS = mix(shine, 0.7, left.z);
	SPECULAR = 0.35;
}
