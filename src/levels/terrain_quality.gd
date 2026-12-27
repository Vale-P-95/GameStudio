## Terrain3D quality options chosen for the lands: anti-repetition (detiling, macro variation,
## dual scaling) and a grey detail texture near the camera. Values come from the comparison in
## `tools/art/material_maker/quality_options.gd`; no extra video memory beyond the detail image.
class_name TerrainQuality
extends RefCounted

const DETILE_ROTATION := 0.25
const DETILE_SHIFT := 0.25
## Banks and terrace steps take the texture from the side, or it would smear. The plugin starts
## at 45 degrees of the smoothed normal, too late for a step one metre wide: `side_view` sets it,
## as the upward part of the normal. On a long gentle slope a lower value stretches less.
const PLUGIN_SIDE_VIEW := "i_normal.y <= 0.7071067811865475"
const SIDE_VIEW := "i_normal.y <= side_view"
## The plugin takes the texture of a steep side along the smoothed slope of each point. On a small
## knoll, or a step cut for a canal, the ground really faces elsewhere and the texture smears into
## stripes: there the side comes from the triangle itself, and a flat top keeps the view from
## above. On a sharp crest the smoothed normal looks up while both faces fall away: those are seen
## from the side too.
const SIDE_TEST := "if (i_normal.y <= side_view) {"
const SIDE_TEST_BY_FACE := """vec3 face = cross(base_ddy, base_ddx);
	face = normalize(face + vec3(0.0, 1e-9, 0.0));
	face *= face.y < 0.0 ? -1.0 : 1.0;
	if (face.y < side_view || (i_normal.y <= side_view && face.y < 0.88)) {"""
const SIDE_WAY := "round(normalize(-i_normal.xz) * 1.3065629648763765);"
const SIDE_WAY_BY_FACE := """round(normalize(
				i_normal.y > side_view || dot(normalize(i_normal.xz), normalize(face.xz)) < 0.8
				? -face.xz : -i_normal.xz)
				* 1.3065629648763765);"""
const DETAIL_METRES := 2.5
const DETAIL_STRENGTH := 0.55
const DETAIL_FADE := Vector2(4.0, 22.0)
const DUAL_SCALE_REDUCTION := 0.25
const DUAL_SCALE_NEAR := 30.0
const DUAL_SCALE_FAR := 90.0

## Where the four vertices around a pixel carry the same single texture and the same
## anti-repetition cell, the plugin's four passes give one value: one is enough. Same picture.
const ONE_GROUND := """
bool one_ground_here(uint control, ivec3 index[4]) {
	if (any(lessThan(ivec4(index[0].z, index[1].z, index[2].z, index[3].z), ivec4(0)))) {
		return false;
	}
	float blend = DECODE_BLEND(control);
	int base = DECODE_BASE(control);
	int over = DECODE_OVER(control);
	float away = length(v_vertex - v_camera_pos);
	float far_factor = smoothstep(dual_scale_near, dual_scale_far, away);
	int id = base;
	if (base != over) {
		if (blend <= 0.0) {
			if (far_factor > 0.0 && over == dual_scale_texture) {
				return false;
			}
		} else if (blend >= 1.0) {
			if (far_factor > 0.0 && base == dual_scale_texture) {
				return false;
			}
			id = over;
		} else {
			return false;
		}
	}
	float control_scale = DECODE_SCALE(control);
	float angle = DECODE_ANGLE(control);
	vec2 turn = vec2(cos(angle), sin(angle));
	float near_scale = _texture_uv_scale_array[id];
	float far_scale = near_scale;
	if (far_factor > 0.0 && id == dual_scale_texture) {
		far_scale = near_scale * dual_scale_reduction;
	}
	vec4 first = vec4(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 spot = fma(_region_locations[index[i].z], vec2(_region_size), vec2(index[i].xy));
		spot = rotate_vec2(spot * _vertex_spacing * control_scale, turn);
		vec4 cell = floor(vec4(spot * near_scale, spot * far_scale) + 0.5);
		if (i == 0) {
			first = cell;
		} else if (cell != first) {
			return false;
		}
	}
	return true;
}

"""
## The ground weighs every layer with a power of its share plus its height (40 at our sharpness):
## one whose share is this far behind cannot show, whatever its height, and is not read.
const LAYER_REACH := 0.7
const STORYBOOK_HEAD := """#include "res://assets/art/shaders/ground_patches.gdshaderinc"
uniform vec3 meadow_color : source_color = vec3(0.8, 0.65, 0.35);
uniform vec2 meadow_band = vec2(40.0, 110.0);
uniform float meadow_strength = 0.0;
uniform sampler2D road_map : filter_linear, repeat_disable;
uniform float land_size = 1.0;
uniform float relief = 0.0;
uniform vec3 wall_light : source_color = vec3(0.7, 0.5, 0.35);
uniform vec3 wall_mid : source_color = vec3(0.55, 0.38, 0.28);
uniform vec3 wall_dark : source_color = vec3(0.4, 0.28, 0.24);
uniform float wall_strength = 0.0;
// Hill whose steep sides are turf instead of layered rock: x, z and radius (m).
uniform vec3 turf_hill = vec3(0.0);
uniform vec3 shore_color : source_color = vec3(0.35, 0.28, 0.22);
uniform float shore_reach = 0.0;
uniform float shore_level = 0.0;
uniform vec3 ground_shadow : source_color = vec3(0.62, 0.57, 0.76);
uniform vec3 ground_mid : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 ground_light = vec3(1.30, 1.24, 1.12);
"""
## `straw` is the share of layer 0, the one that carries grass.
const STORYBOOK_PAINT := """
	vec4 straw_0 = vec4(equal(t_id[0], ivec4(0))) * weights_id_0;
	vec4 straw_1 = vec4(equal(t_id[1], ivec4(0))) * weights_id_1;
	float straw = bilerp ? dot(straw_0 + straw_1, vec4(1.0)) : straw_0[3] + straw_1[3];
	float eye = length(VERTEX);
	// A quarter of the meadow colour lies under the blades too: no bare ground shows through.
	float meadow_far = smoothstep(meadow_band.x, meadow_band.y, eye) * 0.75 + 0.25;
	meadow_far *= straw * meadow_strength;
	float tufts = 0.82 + 0.72 * patch_wash(v_vertex.xz * 1.1) * patch_wash(v_vertex.xz * 0.31);
	vec3 meadow = meadow_color * mix(tufts, 1.0, smoothstep(90.0, 260.0, eye));
	vec3 zone = zone_tint(color_map.rgb);
	vec3 painted = ALBEDO * zone / max(color_map.rgb, vec3(0.001));
	vec4 patch = ground_patch(v_vertex.xz);
	float grain = 0.55 + 0.9 * dot(mat.albedo_height.rgb, vec3(0.33));
	ALBEDO = mix(painted, meadow * zone, meadow_far);
	ALBEDO = mix(ALBEDO, bare_color * grain, patch.a * straw * 0.85);
	ALBEDO *= mix(vec3(1.0), patch.rgb, 0.35 + 0.65 * straw);
	float near = 1.0 - smoothstep(45.0, 110.0, eye);
	float bump = 0.0;
	if (near > 0.0) {
		// Roads: two ruts and a dusty crown between them, both a little unsteady.
		vec2 road = texture(road_map, v_vertex.xz / land_size + 0.5).rg * 8.0;
		float unsteady = patch_noise(v_vertex.xz * 0.21) * 0.7 - 0.5;
		unsteady += patch_noise(v_vertex.xz * 0.9) * 0.3;
		float cart = smoothstep(1.5, 2.0, road.y) * near;
		float rut = exp(-pow((road.x - 0.80 + unsteady * 0.62) / 0.22, 2.0)) * cart;
		rut *= 0.45 + 0.9 * patch_noise(v_vertex.xz * 0.8 + 3.0);
		float crown_dust = (1.0 - smoothstep(0.25, 0.60, road.x + unsteady * 0.2)) * cart;
		ALBEDO *= 1.0 - rut * 0.30;
		ALBEDO *= 1.0 + crown_dust * 0.14;
		// Hollows and clods, in metres, turned into a normal from the screen derivatives.
		float swell = patch_noise(v_vertex.xz * 0.55) * 0.14 + patch_noise(v_vertex.xz * 2.3) * 0.045;
		swell += patch_noise(v_vertex.xz * 7.0) * 0.012 * smoothstep(30.0, 8.0, eye);
		ALBEDO *= mix(1.0, 0.80 + 2.1 * swell, near * relief);
		bump = (swell * relief - rut * 0.09) * near;
	}
	// The mud of the shore: a worn band over the water, dark and glossy at the edge.
	if (shore_reach > 0.0) {
		float ragged = (patch_noise(v_vertex.xz * 0.45) - 0.5) * 0.5;
		ragged += (patch_noise(v_vertex.xz * 2.1) - 0.5) * 0.2;
		float over = (v_vertex.y - shore_level) / shore_reach + ragged;
		float mud = 1.0 - smoothstep(0.55, 1.0, over);
		vec3 wet_mud = shore_color * (0.55 + 0.9 * grain);
		ALBEDO = mix(ALBEDO, wet_mud, mud * 0.9);
		float wet = 1.0 - smoothstep(0.0, 0.5, over);
		ALBEDO *= 1.0 - 0.38 * wet;
		roughness = mix(roughness, 0.42, wet);
	}
	// Steep banks show layered rock: beds that wave a little. The modelled faces of
	// CliffDressing stand in front of it.
	float wall = (1.0 - smoothstep(0.66, 0.82, w_normal.y)) * wall_strength;
	if (turf_hill.z > 0.0) {
		wall *= smoothstep(0.8, 1.0, distance(v_vertex.xz, turf_hill.xy) / turf_hill.z);
	}
	if (wall > 0.0) {
		float sideways = abs(w_normal.x) > abs(w_normal.z) ? v_vertex.z : v_vertex.x;
		float bed = v_vertex.y / 1.6 + patch_wash(v_vertex.xz * 0.05) * 1.6;
		float layer = floor(bed);
		float inside = fract(bed);
		vec3 rock = mix(wall_mid, wall_light, patch_hash(vec2(layer, 7.0)));
		rock *= 0.66 + 0.40 * patch_wash(vec2(sideways * 2.2, bed * 7.0));
		rock = mix(rock, wall_dark, 0.55 * patch_wash(vec2(sideways * 0.7, v_vertex.y * 0.3)));
		rock *= 0.45 + 1.1 * grain;
		float seam = 1.0 - smoothstep(0.02, 0.20, inside);
		ALBEDO = mix(ALBEDO, mix(rock, wall_dark * 0.6, seam * 0.5), wall);
		float rough = patch_noise(vec2(sideways * 0.8, v_vertex.y * 1.1)) * 0.5;
		bump = mix(bump, rough * near, wall);
	}
	vec3 along_x = dFdx(VERTEX);
	vec3 along_y = dFdy(VERTEX);
	vec3 cross_x = cross(along_y, NORMAL);
	vec3 cross_y = cross(NORMAL, along_x);
	float area = dot(along_x, cross_x);
	vec3 slope = sign(area) * (dFdx(bump) * cross_x + dFdy(bump) * cross_y);
	NORMAL = normalize(abs(area) * NORMAL - slope);
	ALBEDO = ground_pigment(ALBEDO);
"""
const STORYBOOK_LIGHT := """
void light() {
	float lit = clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) * ATTENUATION;
	// The shadow of the sun fades between two finished tones (see storybook_ramp.gdshaderinc). It is
	// read back from `lit`: ground_relief.gd and horizon_shadow_code.gd put theirs in the line above.
	float side = LIGHT_IS_DIRECTIONAL ? clamp(dot(NORMAL, LIGHT) * 0.72 + 0.28, 0.0, 1.0) : lit;
	float t1 = smoothstep(0.08, 0.34, side);
	float t2 = smoothstep(0.46, 0.82, side);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	tone = LIGHT_IS_DIRECTIONAL ? mix(ground_shadow, tone, lit / max(side, 0.001)) : tone;
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}
"""

## The yard of a village on the land of another colour: `yard` is x, z, full radius and end of the
## border (m). Its trodden and cut earth (layers 2 and 5) and its sawdust (3) take a tint of their
## own; the cart road of RoadMap turns into pale mud with ruts side by side and long pools of rain.
const YARD_HEAD := """uniform vec4 yard = vec4(0.0, 0.0, 0.0, 1.0);
uniform vec3 yard_earth = vec3(1.0);
uniform vec3 yard_chips = vec3(1.0);
uniform vec3 yard_turf = vec3(1.0);
uniform vec3 yard_mud : source_color = vec3(0.48, 0.36, 0.28);
uniform vec3 yard_sky : source_color = vec3(0.55, 0.68, 0.80);
"""
const YARD_AT := "	// The mud of the shore: a worn band over the water"
const YARD_PAINT := """
	float yard_here = 1.0 - smoothstep(yard.z, yard.w, length(v_vertex.xz - yard.xy));
	if (yard_here > 0.0) {
		vec4 over_0 = (vec4(equal(t_id[0], ivec4(2))) + vec4(equal(t_id[0], ivec4(5)))) * weights_id_0;
		vec4 over_1 = (vec4(equal(t_id[1], ivec4(2))) + vec4(equal(t_id[1], ivec4(5)))) * weights_id_1;
		float trodden = bilerp ? dot(over_0 + over_1, vec4(1.0)) : over_0[3] + over_1[3];
		over_0 = vec4(equal(t_id[0], ivec4(3))) * weights_id_0;
		over_1 = vec4(equal(t_id[1], ivec4(3))) * weights_id_1;
		float chips = bilerp ? dot(over_0 + over_1, vec4(1.0)) : over_0[3] + over_1[3];
		ALBEDO *= mix(vec3(1.0), yard_earth, trodden * yard_here);
		ALBEDO *= mix(vec3(1.0), yard_chips, chips * yard_here);
		ALBEDO *= mix(vec3(1.0), yard_turf, straw * yard_here);
		vec2 track = texture(road_map, v_vertex.xz / land_size + 0.5).rg * 8.0;
		float edge = track.x + (patch_noise(v_vertex.xz * 0.55) - 0.5) * 1.1;
		edge += (patch_noise(v_vertex.xz * 2.3) - 0.5) * 0.45;
		float lane = 1.0 - smoothstep(track.y - 0.35, track.y + 0.25, edge);
		lane *= smoothstep(1.5, 2.0, track.y) * yard_here * (1.0 - chips * 0.8);
		if (lane > 0.0) {
			float clod = clamp(dot(mat.albedo_height.rgb, vec3(0.33)) / 0.075, 0.3, 1.8);
			float wash = patch_noise(v_vertex.xz * 0.45 + 17.0);
			vec3 mud = yard_mud * (0.55 + 0.35 * clod + 0.35 * wash);
			// Wheels never follow quite the same line; between the ruts the mud is pushed up.
			float across = track.x + (patch_noise(v_vertex.xz * 0.33 + 5.0) - 0.5) * 0.30;
			float deep = 0.65 + 0.6 * patch_noise(v_vertex.xz * 0.4 + 9.0);
			float wheel = exp(-pow((across - 0.76) / 0.13, 2.0));
			wheel += 0.85 * exp(-pow((across - 1.13) / 0.08, 2.0))
					* smoothstep(0.2, 0.6, patch_noise(v_vertex.xz * 0.23));
			wheel += 0.80 * exp(-pow((across - 0.45) / 0.07, 2.0))
					* smoothstep(0.3, 0.7, patch_noise(v_vertex.xz * 0.23 + 31.0));
			wheel += 0.70 * exp(-pow((across - 1.48) / 0.09, 2.0))
					* smoothstep(0.3, 0.7, patch_noise(v_vertex.xz * 0.23 + 57.0));
			wheel = min(wheel * deep, 1.0);
			// Thin strokes along the road: what every wheel leaves on the mud.
			float stroke = patch_noise(vec2(across * 13.0, dot(v_vertex.xz, vec2(0.45, 0.8))));
			float lip = exp(-pow((across - 0.95) / 0.06, 2.0)) + exp(-pow((across - 0.59) / 0.06, 2.0));
			float seen = mix(0.5, 1.0, near);
			mud *= 1.0 - 0.66 * wheel * seen;
			mud *= 1.0 + (0.38 * lip * deep + 0.36 * (stroke - 0.5)) * seen;
			// Long pools where a rut stays low, a wet rim and the sky laid on them in strokes.
			float low = 0.55 * exp(-pow((across - 0.76) / 0.26, 2.0));
			low += 0.62 * patch_noise(v_vertex.xz * 0.24 + 71.0);
			low += (patch_noise(v_vertex.xz * 2.1 + 13.0) - 0.5) * 0.18;
			low += (patch_noise(v_vertex.xz * 6.3) - 0.5) * 0.07;
			float pool = smoothstep(0.90, 0.94, low);
			mud *= 1.0 - 0.45 * smoothstep(0.76, 0.90, low);
			float gleam = patch_noise(vec2(across * 7.0, dot(v_vertex.xz, vec2(0.7, 1.3))));
			gleam = smoothstep(0.35, 0.70, gleam);
			mud = mix(mud, yard_sky * (0.16 + 0.60 * gleam * gleam), pool);
			ALBEDO = mix(ALBEDO, mud, lane * 0.94);
			bump += (0.03 * lip * deep - 0.05 * wheel) * lane * near;
			bump *= 1.0 - pool * lane;
			roughness = mix(roughness, mix(0.5, 0.08, pool), max(wheel, pool) * lane);
		}
	}
"""

## The ground at the bottom of the grass (LightInMatter): the blades that stand between it and the
## sun take light away, spots under the open sky keep it. Everything but one exponential is worked
## out per vertex, a metre apart. `meadow_clumped`: tufts leave more of the soil open than the
## same blades spread evenly would (Nilson 1971), and the soil we see lies in those holes.
const MEADOW_HEAD := """#include "res://assets/art/shaders/meadow_light.gdshaderinc"
uniform sampler2D meadow_map : filter_linear, repeat_disable, hint_default_black;
uniform float meadow_size = 1.0;
uniform vec2 meadow_soil_seen = vec2(13.0, 54.0);
uniform float meadow_clumped = 0.45;
varying vec2 v_grass_depth;
varying vec3 v_grass_bounced;
varying vec3 v_under_grass;
"""
const MEADOW_VERTEX_AT := "	VERTEX = (VIEW_MATRIX * vec4(v_vertex + displacement, 1.0)).xyz;"
## Half a metre of grass for all: the ground does not know its height, only how thick it is.
const MEADOW_VERTEX := """
	v_grass_depth = vec2(0.0);
	v_grass_bounced = vec3(0.0);
	vec3 grass_eye = v_camera_pos - v_vertex;
	float grass_left = 1.0 - smoothstep(meadow_soil_seen.x, meadow_soil_seen.y, length(grass_eye));
	if (grass_left > 0.0) {
		vec3 sun = sun_glint.xyz;
		float climb = meadow_climb(sun, vec2(0.0));
		vec2 shade_at = v_vertex.xz + meadow_toward(sun, climb, 0.5);
		float stands = textureLod(meadow_map, meadow_uv(shade_at, meadow_size), 0.0).r;
		float area = meadow_above(0.0, 0.5, MEADOW_MOST_AREA * meadow_clumped * stands * grass_left);
		vec3 eye = normalize(grass_eye);
		float eye_climb = max(eye.y, MEADOW_LOWEST);
		float facing = meadow_facing(sun, vec3(0.0, 1.0, 0.0));
		float to_eye = meadow_facing(eye, vec3(0.0, 1.0, 0.0)) * area / eye_climb;
		float apart = length(sun.xz / climb - eye.xz / eye_climb) * 0.5;
		float shade = -log(max(meadow_sunlit(facing * area / climb, to_eye, apart), 1e-4));
		v_grass_depth = vec2(shade * climb, area);
		v_grass_bounced = meadow_bounced(area, facing, climb, vec3(0.72, 0.66, 0.54));
	}
"""
## Bare earth holds few blades; a slope toward the sun lets it in sooner.
const MEADOW_PAINT := """
	float grass_here = 1.0 - 0.8 * patch.a;
	float grass_climb = meadow_climb(sun_glint.xyz, -w_normal.xz / w_normal.y);
	v_under_grass.x = exp(-v_grass_depth.x * grass_here / grass_climb);
	// 0.8: what pale blades and the soil itself hand back to the sky that got in.
	v_under_grass.y = meadow_sky(v_grass_depth.y * grass_here, 0.8);
	v_under_grass.z = grass_here;
"""
const MEADOW_AO_AT := "	AO = clamp(mat.ao, 0., 1.);"
const MEADOW_LIGHT_AT := "	float reach = LIGHT_IS_DIRECTIONAL"
const MEADOW_LIGHT := """	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(ground_shadow * v_under_grass.y, tone, v_under_grass.x);
		tone += v_grass_bounced * v_under_grass.z * ATTENUATION;
	}
"""


## Applies every option to `terrain`. `detail_png` is the grey detail texture of the flat layer;
## `flat_layer` is that layer's index (it becomes the dual-scale texture). Call after the
## terrain data exists, because the material builds its shader only then.
static func apply(terrain: Terrain3D, detail_png: String, flat_layer: int) -> void:
	_detile(terrain, flat_layer)
	if ResourceLoader.exists(detail_png):
		_detail(terrain, detail_png)


static func _detile(terrain: Terrain3D, flat_layer: int) -> void:
	for i in terrain.assets.get_texture_count():
		var asset: Terrain3DTextureAsset = terrain.assets.get_texture_asset(i)
		asset.detiling_rotation = DETILE_ROTATION
		asset.detiling_shift = DETILE_SHIFT
	var mat := terrain.material
	mat.projection_enabled = true
	mat.macro_variation_enabled = true
	mat.set_shader_param("macro_variation1", Color(0.93, 0.96, 0.9))
	mat.set_shader_param("macro_variation2", Color(1.0, 0.95, 0.88))
	mat.dual_scaling_enabled = true
	mat.set_shader_param("dual_scale_texture", flat_layer)
	mat.set_shader_param("dual_scale_reduction", DUAL_SCALE_REDUCTION)
	mat.set_shader_param("dual_scale_near", DUAL_SCALE_NEAR)
	mat.set_shader_param("dual_scale_far", DUAL_SCALE_FAR)


## Takes the side of every steep triangle from the triangle itself (SIDE_TEST_BY_FACE): for lands
## with steps and knolls a few metres wide. Runs after apply().
static func sides_by_face(terrain: Terrain3D) -> void:
	var shader := terrain.material.shader_override
	if shader != null and shader.code.contains(SIDE_TEST) and shader.code.contains(SIDE_WAY):
		shader.code = shader.code.replace(SIDE_TEST, SIDE_TEST_BY_FACE).replace(
			SIDE_WAY, SIDE_WAY_BY_FACE
		)


## Patches the albedo line of Terrain3D's own shader so a detail texture (1 = unchanged)
## multiplies the colour near the camera and fades out with distance.
static func _detail(terrain: Terrain3D, detail_png: String) -> void:
	var mat := terrain.material
	var params := {}
	for p in ["auto_base_texture", "auto_overlay_texture", "auto_slope"]:
		params[p] = mat.get_shader_param(p)
	mat.shader_override_enabled = true
	var code: String = mat.shader_override.code
	code = (
		code
		. replace(
			"varying vec3 v_vertex;",
			"""varying vec3 v_vertex;
uniform sampler2D detail_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float side_view = 0.84;
uniform float detail_metres = 2.5;
uniform float detail_strength = 0.5;
uniform vec2 detail_fade = vec2(4.0, 22.0);"""
		)
	)
	code = (
		code
		. replace(
			"ALBEDO = mat.albedo_height.rgb * color_map.rgb;",
			"""ALBEDO = mat.albedo_height.rgb * color_map.rgb;
	float detail_near = 1.0 - smoothstep(detail_fade.x, detail_fade.y, length(VERTEX));
	vec3 detail = texture(detail_tex, v_vertex.xz / detail_metres).rgb * 2.0;
	ALBEDO *= mix(vec3(1.0), detail, detail_strength * detail_near);"""
		)
	)
	var patched := Shader.new()
	code = one_ground(_inside_the_maps(code.replace(PLUGIN_SIDE_VIEW, SIDE_VIEW)))
	patched.code = only_seen_layers(code)
	mat.shader_override = patched
	for p in params:
		mat.set_shader_param(p, params[p])
	mat.set_shader_param("detail_tex", load(detail_png))
	mat.set_shader_param("detail_metres", DETAIL_METRES)
	mat.set_shader_param("detail_strength", DETAIL_STRENGTH)
	mat.set_shader_param("detail_fade", DETAIL_FADE)


## Lets the terrain shader do one texture pass where its four passes would all be equal
## (flat meadows, roads). Returns the code untouched if the plugin's shader has changed.
static func one_ground(code: String) -> String:
	var struct_line := "	// Struct to accumulate all texture data."
	var first_pass := "weights[3], index[3], control[3], t_weights[3]"
	var other_passes := "if (bilerp) {\n		accumulate_material("
	for needed: String in [
		struct_line, first_pass, other_passes, "void fragment() {", "dual_scale_far"
	]:
		if not code.contains(needed):
			push_warning("TerrainQuality: the terrain shader changed, it keeps its four passes")
			return code
	var steep := SIDE_VIEW.get_slice("<= ", 1)
	var test := (
		"""	bool one_ground = false;
	if (bilerp && control[0] == control[3] && control[1] == control[3] && control[2] == control[3]
			&& min(min(index_normal[0].y, index_normal[1].y),
					min(index_normal[2].y, index_normal[3].y)) > %s) {
		one_ground = one_ground_here(control[3], index);
	}

"""
		% steep
	)
	code = code.replace("void fragment() {", ONE_GROUND + "void fragment() {")
	code = code.replace(struct_line, test + struct_line)
	code = code.replace(
		first_pass, "one_ground ? 1.0 : weights[3], index[3], control[3], t_weights[3]"
	)
	return code.replace(other_passes, "if (bilerp && !one_ground) {\n		accumulate_material(")


## Leaves out the corners and the layers of a pixel that LAYER_REACH says cannot show: up to eight
## layers, two textures each, become five. Runs after one_ground(). Returns the code
## untouched if the plugin's shader has changed.
static func only_seen_layers(code: String) -> String:
	var struct_line := "	// Struct to accumulate all texture data."
	var first_line := "	vec3 i_vertex = v_vertex;\n\n	// Control map scale"
	var base_layer := "	if (blend < 1.0 \n"
	var over_layer := "	if (blend > 0.0 && texture_id[1] != texture_id[0]\n"
	for needed: String in [struct_line, first_line, base_layer, over_layer, "vec4 weights = vec4("]:
		if code.count(needed) != 1:
			push_warning("TerrainQuality: the terrain shader changed, it reads every layer")
			return code
	var reach := "%.2f" % LAYER_REACH
	var corners := """	if (bilerp) {
		float most = max(max(weights[0], weights[1]), max(weights[2], weights[3]));
		weights *= step(vec4(most - %s), weights);
	}

"""
	code = code.replace(struct_line, corners % reach + struct_line)
	code = code.replace(
		first_line, "	if (weight <= 0.0) {\n		return;\n	}\n" + first_line
	)
	code = code.replace(
		base_layer, "	if (blend < 1.0 && texture_weight[0] > texture_weight[1] - %s\n" % reach
	)
	return code.replace(
		over_layer,
		(
			"	if (blend > 0.0 && texture_id[1] != texture_id[0]"
			+ " && texture_weight[1] > texture_weight[0] - %s\n" % reach
		)
	)


## The plugin reads its region tables with index -1 past the border of the land: most drivers
## forgive it, others crash. The clamped reads give the same picture.
static func _inside_the_maps(code: String) -> String:
	return (
		code
		. replace(
			"_region_map[pos.y * _region_map_size + pos.x]",
			"_region_map[clamp(pos.y * _region_map_size + pos.x, 0, 1023)]"
		)
		. replace("_region_locations[layer_index]", "_region_locations[max(layer_index, 0)]")
		. replace("_region_locations[index.z]", "_region_locations[max(index.z, 0)]")
	)


## The storybook ground of a land: broad patches of colour, the colour of the grass where the
## meadow is too far to have blades, and the same three-tone light of trees and grass. `spec`
## is the `ground` block of the dressing file, `patches` the one of GroundPatches, `roads` the
## image of RoadMap. Call after `apply`.
static func paint_storybook(
	terrain: Terrain3D, spec: Dictionary, patches: Dictionary, roads: Image
) -> void:
	var mat := terrain.material
	if mat.shader_override == null:
		return
	var code: String = mat.shader_override.code
	code = code.replace("varying vec3 v_vertex;", STORYBOOK_HEAD + "varying vec3 v_vertex;")
	code = code.replace(
		"	ROUGHNESS = roughness;", STORYBOOK_PAINT + "	ROUGHNESS = roughness;"
	)
	mat.shader_override.code = code + STORYBOOK_LIGHT
	mat.set_shader_param("blend_sharpness", float(spec.get("blend_sharpness", 0.6)))
	mat.set_shader_param("meadow_color", Color(spec["meadow_color"]))
	var band: Array = spec["meadow_from_to"]
	mat.set_shader_param("meadow_band", Vector2(float(band[0]), float(band[1])))
	mat.set_shader_param("side_view", float(spec.get("side_view", 0.84)))
	mat.set_shader_param("meadow_strength", float(spec.get("meadow_strength", 0.7)))
	mat.set_shader_param("relief", float(spec.get("relief", 0.0)))
	if spec.has("wall"):
		var wall: Array = spec["wall"]
		for i in 3:
			mat.set_shader_param(["wall_light", "wall_mid", "wall_dark"][i], Color(wall[i]))
		mat.set_shader_param("wall_strength", 1.0)
	if spec.has("turf_hill"):
		var hill: Array = spec["turf_hill"]
		mat.set_shader_param("turf_hill", Vector3(float(hill[0]), float(hill[1]), float(hill[2])))
	if spec.has("tones"):  # shadow, middle and light of the ground, when the land is not earth
		var tones: Array = spec["tones"]
		for i in 3:
			var tone := Vector3(float(tones[i][0]), float(tones[i][1]), float(tones[i][2]))
			mat.set_shader_param(["ground_shadow", "ground_mid", "ground_light"][i], tone)
	if spec.has("shore"):
		var shore: Dictionary = spec["shore"]
		mat.set_shader_param("shore_color", Color(shore["color"]))
		mat.set_shader_param("shore_reach", float(shore["reach"]))
		mat.set_shader_param("shore_level", float(shore.get("level", 0.0)))
	mat.set_shader_param("road_map", ImageTexture.create_from_image(roads))
	mat.set_shader_param("land_size", float(roads.get_width()))
	var values := GroundPatches.values(patches)
	for key: String in values:
		mat.set_shader_param(key, values[key])


## The shade of the grass on the ground it stands on (LightInMatter), gone where the ground itself
## stands for the grass (MeadowMap.soil_seen). Call after `paint_storybook`; a land without the
## storybook ground is left as it is.
static func shade_under_grass(terrain: Terrain3D, meadow: MeadowMap) -> void:
	var mat := terrain.material
	if mat.shader_override == null:
		return
	var code := under_grass(mat.shader_override.code)
	if code == mat.shader_override.code:
		return
	mat.shader_override.code = code
	mat.set_shader_param("meadow_map", meadow.texture)
	mat.set_shader_param("meadow_size", float(meadow.texture.get_width()))
	mat.set_shader_param("meadow_soil_seen", meadow.soil_seen)


## Gives the yard of a village its own earth and its cart road (LandGround.cart_roads). `look`:
## `at` [x, z, full radius, end of the border], then `earth`, `chips` and `turf` (multipliers) and
## `mud` and `sky` (colours). Call last, after `shade_under_grass`: the other lands never get
## these lines.
static func dress_yard(terrain: Terrain3D, look: Dictionary) -> void:
	var mat := terrain.material
	if mat.shader_override == null:
		return
	var code: String = mat.shader_override.code
	if code.count(YARD_AT) != 1 or code.count(STORYBOOK_HEAD) != 1:
		push_warning("TerrainQuality: the ground shader changed, the yard keeps the common earth")
		return
	code = code.replace(STORYBOOK_HEAD, STORYBOOK_HEAD + YARD_HEAD)
	mat.shader_override.code = code.replace(YARD_AT, YARD_PAINT + YARD_AT)
	var at: Array = look["at"]
	mat.set_shader_param("yard", Vector4(at[0], at[1], at[2], at[3]))
	for key: String in ["earth", "chips", "turf"]:
		mat.set_shader_param("yard_" + key, look[key])
	mat.set_shader_param("yard_mud", look["mud"])
	mat.set_shader_param("yard_sky", look["sky"])


## The storybook ground shader with the lines of the grass, or the same code if it has changed.
static func under_grass(code: String) -> String:
	for needed: String in [
		STORYBOOK_HEAD, STORYBOOK_PAINT, MEADOW_VERTEX_AT, MEADOW_AO_AT, MEADOW_LIGHT_AT
	]:
		if code.count(needed) != 1:
			push_warning("TerrainQuality: the ground shader changed, no shade under the grass")
			return code
	code = code.replace(STORYBOOK_HEAD, STORYBOOK_HEAD + MEADOW_HEAD)
	code = code.replace(MEADOW_VERTEX_AT, MEADOW_VERTEX + MEADOW_VERTEX_AT)
	code = code.replace(STORYBOOK_PAINT, STORYBOOK_PAINT + MEADOW_PAINT)
	code = code.replace(MEADOW_AO_AT, "	AO = clamp(mat.ao, 0., 1.) * v_under_grass.y;")
	return code.replace(MEADOW_LIGHT_AT, MEADOW_LIGHT + MEADOW_LIGHT_AT)
