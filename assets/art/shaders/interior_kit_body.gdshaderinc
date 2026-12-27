// Furnished interiors of Hollow Plains (tools/blender/hollow_plains_interior_light.py writes the data).
// COLOR = tint, UV2 = (metal, roughness; metal -1 = cloth), CUSTOM0 = (firelight RGB, edge/cavity),
// CUSTOM1 = daylight RGB, stored white: InteriorRoom multiplies it by the colour of the hour.
// The bounced light and the daylight are traced offline and stored in the vertices: the real lights of
// the room (fire, lanterns) add direct light, highlights and shadows on top. No lightmap, no SDFGI.
#include "res://assets/art/shaders/far_fade.gdshaderinc"

uniform sampler2D albedo_atlas : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_atlas : hint_normal, filter_linear_mipmap_anisotropic;
// R = occlusion, G = roughness, B = metal (iron only), and the shared grain of the village materials.
uniform sampler2D orm_atlas : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D grain_albedo : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D grain_normal : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float grain_scale = 1.6;
// The shared 4K surfaces, 1024 px a layer (tools/art/interior_detail.py): 0 wicker, 1 log end,
// 2 beaten iron, 3 linen, 4 plaster. The first two replace their cell of the atlas; the others
// are shades around DETAIL_GREY that multiply the colour under them.
uniform sampler2DArray detail_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_normal : filter_linear_mipmap_anisotropic, repeat_enable;
const float DETAIL_GREY = 0.40;
// R = soft clouds, G = fine grain, B = long scratches. Tiles in every direction.
uniform sampler2D wear_noise : filter_linear_mipmap, repeat_enable;
uniform float bounce_energy : hint_range(0.0, 4.0) = 1.55;
instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);
instance uniform float fire_level = 1.0;
// The cool air of the room: it fills what fire and windows leave dark, and nothing else.
instance uniform vec3 shade = vec3(0.0);
// Loose objects carry no baked light: the room gives them what arrives where they stand (w = 1).
instance uniform vec4 local_fire = vec4(0.0);
instance uniform vec4 local_day = vec4(0.0);
uniform float normal_depth : hint_range(0.0, 2.0) = 0.42;
uniform float grime_amount : hint_range(0.0, 1.0) = 0.55;
uniform float edge_wear : hint_range(0.0, 1.0) = 0.55;
uniform vec3 grime_color : source_color = vec3(0.56, 0.45, 0.38);
// Worn, waxed floors catch the fire: how much smoother the trodden parts get.
uniform float floor_polish : hint_range(0.0, 0.6) = 0.30;

varying vec3 world_pos;
varying vec3 world_normal;
varying vec4 baked;
varying vec3 baked_day;

void vertex() {
	VERTEX *= far_shown(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
	baked = CUSTOM0;
	baked_day = CUSTOM1.rgb;
	if (local_fire.w > 0.5) {
		float sky = 0.72 + 0.38 * world_normal.y;
		baked.rgb = local_fire.rgb * sky;
		baked_day = local_day.rgb * sky;
	}
}

void fragment() {
#ifdef LENS_FADE
	// The floor is in the same mesh: the camera is kept above it.
	bool underfoot = world_normal.y > 0.95 && world_pos.y - MODEL_MATRIX[3].y < 0.1;
	if (!IN_SHADOW_PASS && !underfoot && lens_dissolves(length(VERTEX), FRAGCOORD.xy)) {
		discard;
	}
#endif
	vec3 axis = abs(normalize(world_normal));
	vec2 plane = axis.y > axis.x && axis.y > axis.z
			? world_pos.xz : (axis.x > axis.z ? world_pos.zy : world_pos.xy);
	vec3 broad = texture(wear_noise, plane * 0.31).rgb;
	vec3 close = texture(wear_noise, plane.yx * 1.9 + 0.37).rgb;
	float metal = max(UV2.x, 0.0);
	float cloth = max(-UV2.x, 0.0);
	vec3 orm = texture(orm_atlas, UV).rgb;
	vec3 base = texture(albedo_atlas, UV).rgb * COLOR.rgb * mix(1.0, orm.r, 0.5);
	vec4 grain = texture(grain_albedo, plane * grain_scale);
	base *= mix(vec3(1.0), grain.rgb * 2.0, grain.a * 0.8);

	// Which shared surface this point is made of, from its cell in the atlas and its material.
	float layer = -1.0;
	vec2 spot = vec2(0.0);
	float share = 1.0;
	float tile = 1.0;
	bool lower = UV.y > 0.75 && UV.y < 0.875;
	if (lower && UV.x > 0.875) {
		layer = 0.0;
		spot = (UV - vec2(0.875, 0.75)) * 8.0;
	} else if (lower && UV.x > 0.5 && UV.x < 0.75) {
		layer = 1.0;
		spot = fract((UV - vec2(0.5, 0.75)) * 8.0);
	} else if (metal > 0.5) {
		layer = 2.0;
		tile = 2.0;
		share = 0.75;
	} else if (cloth > 0.5) {
		layer = 3.0;
		tile = 1.4;
		share = 0.85;
	} else if (UV.x < 0.5 && UV.y > 0.5 && UV.y < 0.75) {
		layer = 4.0;
		tile = 0.42;
		share = 0.8;
	}
	if (layer > 1.5) {
		spot = plane * tile;
	}
	vec2 detail_bump = vec2(0.5);
	// The gradients come from the unbroken coordinates: no seams where the cell or the plane changes.
	bool own_cell = layer == 0.0 || layer == 1.0;
	vec3 across = dFdx(world_pos) * tile;
	vec3 along = dFdy(world_pos) * tile;
	bool flat_lying = axis.y > axis.x && axis.y > axis.z;
	vec2 step_x = own_cell ? dFdx(UV) * 8.0
			: (flat_lying ? across.xz : (axis.x > axis.z ? across.zy : across.xy));
	vec2 step_y = own_cell ? dFdy(UV) * 8.0
			: (flat_lying ? along.xz : (axis.x > axis.z ? along.zy : along.xy));
	if (layer >= 0.0) {
		vec3 detail = textureGrad(detail_albedo, vec3(spot, layer), step_x, step_y).rgb;
		detail_bump = textureGrad(detail_normal, vec3(spot, layer), step_x, step_y).rg;
		base = layer < 1.5 ? detail * COLOR.rgb : base * mix(vec3(1.0), detail / DETAIL_GREY, share);
	}

	// Dirt settles in hollows, near the floor and in broad uneven patches.
	float hollow = clamp(baked.a, 0.0, 1.0);
	float edge = clamp(-baked.a, 0.0, 1.0);
	float wall_foot = (1.0 - smoothstep(0.0, 0.55, world_pos.y)) * (1.0 - axis.y);
	float grime = smoothstep(0.42, 0.88, broad.r * 0.75 + close.g * 0.25 + hollow * 0.35 + wall_foot * 0.22);
	base *= mix(vec3(1.0), grime_color, grime * grime_amount * (1.0 - cloth * 0.5));
	base *= 0.90 + 0.20 * close.g;
	// Corners rubbed by hands and years: paler wood and stone, bare bright metal.
	float rub = smoothstep(0.30, 0.62, edge * (0.55 + 0.9 * broad.g)) * edge_wear * (1.0 - cloth);
	base = mix(base, base * 1.55 + vec3(0.030, 0.022, 0.014), rub);
	float scratch = smoothstep(0.62, 0.90, close.b) * axis.y * (1.0 - cloth);
	base *= 1.0 - scratch * 0.14;

	float rough = mix(UV2.y, orm.g, 0.45 * (1.0 - cloth) * (1.0 - metal)) + (broad.r - 0.5) * 0.30 + (close.g - 0.5) * 0.18 + grime * 0.12;
	rough -= smoothstep(0.94, 0.99, world_normal.y) * step(UV2.y, 0.7) * floor_polish * smoothstep(0.35, 0.75, 1.0 - broad.r) * (1.0 - metal);
	rough -= rub * metal * 0.15;
	// Rough-sawn ceilings, beams and walls do not shine: only what is worn from above does.
	float matte = smoothstep(0.55, -0.1, world_normal.y) * (1.0 - metal) * step(0.4, UV2.y);
	rough = clamp(mix(rough, max(rough, 0.86), matte), 0.16, 1.0);

	ALBEDO = base;
	METALLIC = metal * (1.0 - grime * 0.35);
	ROUGHNESS = rough;
	SPECULAR = mix(mix(0.42, 0.20, matte), 0.18, cloth);
	vec2 relief = (own_cell ? vec2(0.5) : texture(normal_atlas, UV).rg) + (detail_bump - 0.5) * 1.3 + (texture(grain_normal, plane * grain_scale).rg - 0.5) * 0.7;
	NORMAL_MAP = vec3(clamp(relief, 0.0, 1.0), 1.0);
	NORMAL_MAP_DEPTH = normal_depth * (1.0 - cloth * 0.4);

	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	// Fuzz on wool and linen; a hint of the room mirrored in metal and glaze.
	float fuzz = cloth * pow(1.0 - facing, 3.0) * 0.55;
	float gloss = (1.0 - rough) * mix(pow(1.0 - facing, 4.0) * 0.5, 0.85, metal);
	vec3 light = (max(baked.rgb, vec3(0.0)) * fire_level + max(baked_day, vec3(0.0)) * day_tint) * bounce_energy;
	light += shade * (1.0 - smoothstep(0.0, 0.30, dot(light, vec3(0.3, 0.6, 0.1)))) * (1.0 - hollow * 0.6);
	EMISSION = light * (base * (1.0 - metal * 0.6) + fuzz * (base + 0.05) + gloss * mix(vec3(0.6), base * 1.6, metal));
}
