## Terrain3D quality options chosen for the lands: anti-repetition (detiling, macro variation,
## dual scaling) and a grey detail texture near the camera. Values come from the comparison in
## `tools/art/material_maker/quality_options.gd`; no extra video memory beyond the detail image.
class_name TerrainQuality
extends RefCounted

const DETILE_ROTATION := 0.25
const DETILE_SHIFT := 0.25
## Banks and terrace steps take the texture from the side, or it would smear. The plugin starts
## at 45 degrees of the smoothed normal, too late for a step one metre wide.
const PLUGIN_SIDE_VIEW := "i_normal.y <= 0.7071067811865475"
const SIDE_VIEW := "i_normal.y <= 0.84"
const DETAIL_METRES := 2.5
const DETAIL_STRENGTH := 0.55
const DETAIL_FADE := Vector2(4.0, 22.0)
const DUAL_SCALE_REDUCTION := 0.25
const DUAL_SCALE_NEAR := 30.0
const DUAL_SCALE_FAR := 90.0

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
uniform vec3 shore_color : source_color = vec3(0.35, 0.28, 0.22);
uniform float shore_reach = 0.0;
uniform float shore_level = 0.0;
uniform vec3 ground_shadow : source_color = vec3(0.62, 0.57, 0.76);
uniform vec3 ground_mid : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 ground_light = vec3(1.30, 1.24, 1.12);
"""
## The last texels read for one kind of sample: where, and what they were.
const SHARED_FETCH := """
struct Fetched { vec3 at; vec4 dd; vec4 alb; vec4 nrm; };

void shared_fetch(const vec3 at, const vec4 dd, inout Fetched last, out vec4 alb, out vec4 nrm) {
	if (at != last.at || dd != last.dd) {
		last.at = at;
		last.dd = dd;
		last.alb = textureGrad(_texture_array_albedo, at, dd.xy, dd.zw);
		last.nrm = textureGrad(_texture_array_normal, at, dd.xy, dd.zw);
	}
	alb = last.alb;
	nrm = last.nrm;
}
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
	float t1 = smoothstep(0.08, 0.34, lit);
	float t2 = smoothstep(0.46, 0.82, lit);
	vec3 tone = mix(mix(ground_shadow, ground_mid, t1), ground_light, t2);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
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
	patched.code = share_fetches(_inside_the_maps(code.replace(PLUGIN_SIDE_VIEW, SIDE_VIEW)))
	mat.shader_override = patched
	for p in params:
		mat.set_shader_param(p, params[p])
	mat.set_shader_param("detail_tex", load(detail_png))
	mat.set_shader_param("detail_metres", DETAIL_METRES)
	mat.set_shader_param("detail_strength", DETAIL_STRENGTH)
	mat.set_shader_param("detail_fade", DETAIL_FADE)


## The plugin blends the four corners of every metre of ground, and on most of them the four read
## the same texels: each is now read once and used again, which gives the same picture for a
## quarter of the reads. The code comes back untouched if the plugin no longer looks as expected.
static func share_fetches(code: String) -> String:
	var read := (
		RegEx
		. create_from_string(
			(
				"(vec4 )?(\\w*alb) = textureGrad\\(_texture_array_albedo, (vec3\\([^;]*\\)), (\\w+)\\.xy, "
				+ "\\4\\.zw\\);\\s*(?:vec4 )?(\\w*nrm) = textureGrad\\(_texture_array_normal, [^;]*;"
			)
		)
	)
	var reads := read.search_all(code)
	var head := "void accumulate_material("
	var tail := "inout material mat) {"
	if reads.size() != 3 or not code.contains(head) or not code.contains(tail):
		push_warning("TerrainQuality: the terrain shader changed, its reads are not shared")
		return code
	var caches := {"far_alb": "far_seen", "alb": "base_seen"}
	var mains := 0
	for i in reads.size():
		var found := reads[i]
		var alb := found.get_string(2)
		var cache: String = caches[alb]
		if alb == "alb":
			mains += 1
			cache = "base_seen" if mains == 1 else "over_seen"
		var declare := "vec4 alb;\n\t\tvec4 nrm;\n\t\t" if found.get_string(1) != "" else ""
		code = code.replace(
			found.get_string(),
			(
				"%sshared_fetch(%s, %s, %s, %s, %s);"
				% [
					declare,
					found.get_string(3),
					found.get_string(4),
					cache,
					alb,
					found.get_string(5)
				]
			)
		)
	code = code.replace(head, SHARED_FETCH + "\n" + head)
	code = (
		code
		. replace(
			tail,
			"inout material mat, inout Fetched base_seen, inout Fetched over_seen, inout Fetched far_seen) {"
		)
	)
	code = code.replace("h[3], mat);", "h[3], mat, base_seen, over_seen, far_seen);")
	code = code.replace("h[2], mat);", "h[2], mat, base_seen, over_seen, far_seen);")
	code = code.replace("h[1], mat);", "h[1], mat, base_seen, over_seen, far_seen);")
	code = code.replace("h[0], mat);", "h[0], mat, base_seen, over_seen, far_seen);")
	return code.replace(
		"material mat = material(",
		(
			"Fetched base_seen = Fetched(vec3(-1.0e9), vec4(0.0), vec4(0.0), vec4(0.0));\n"
			+ "\tFetched over_seen = base_seen;\n\tFetched far_seen = base_seen;\n"
			+ "\tmaterial mat = material("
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
	mat.set_shader_param("meadow_strength", float(spec.get("meadow_strength", 0.7)))
	mat.set_shader_param("relief", float(spec.get("relief", 0.0)))
	if spec.has("wall"):
		var wall: Array = spec["wall"]
		for i in 3:
			mat.set_shader_param(["wall_light", "wall_mid", "wall_dark"][i], Color(wall[i]))
		mat.set_shader_param("wall_strength", 1.0)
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
