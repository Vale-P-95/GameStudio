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
// 2 beaten iron, 3 linen. The first two replace their cell of the atlas; the others are shades
// around DETAIL_GREY that multiply the colour under them.
uniform sampler2DArray detail_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray detail_normal : filter_linear_mipmap_anisotropic, repeat_enable;
const float DETAIL_GREY = 0.40;
// What rooms are built of, 1024 px a metre (tools/art/interior_volume.py): 0 planed wood, 1 hewn
// wood, 2 dressed stone, 3 trowelled plaster. RG = slope, B = height, A = tone around 0.5.
// The atlas under them only gives the colour of each piece: its drawing was stretched or blurred.
uniform sampler2DArray volume : filter_linear_mipmap_anisotropic, repeat_enable;
const float VOLUME_METRES = 2.0;
const float VOLUME_SLOPE = 0.8;
// Levels of the atlas that keep the colour of a piece (of a wall, for plaster) and lose its drawing.
const float PIECE_LOD = 5.0;
const float WALL_LOD = 7.0;
const float ATLAS_SIZE = 4096.0;
uniform float relief : hint_range(0.0, 4.0) = 2.8;
uniform float hollow_shade : hint_range(0.0, 1.0) = 0.55;
// How much of the bounced light still comes from where its source stands.
uniform float rake : hint_range(0.0, 2.0) = 1.5;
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
// Where the bounced light comes from: xyz = place in the world, w = 1 when the room has it. Last: the other materials of the
// same mesh number the shared ones above in this order.
instance uniform vec4 key_fire = vec4(0.0);
instance uniform vec4 key_lamp = vec4(0.0);
instance uniform vec4 key_day = vec4(0.0);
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

// Baked light has no direction: this gives back what the relief gains or loses towards a source.
float leaning(vec4 key, vec3 at, vec3 flat_normal, vec3 bumped) {
	vec3 way = normalize(key.xyz - at);
	// A face turned away gets its light from the room: grazing, from the same side.
	way = normalize(way + flat_normal * max(0.35 - dot(way, flat_normal), 0.0));
	float gain = (dot(bumped, way) - dot(flat_normal, way)) / max(dot(flat_normal, way), 0.35);
	return clamp(1.0 + gain * rake * key.w, 0.35, 1.9);
}

vec4 grain(vec3 at, vec2 at_x, vec2 at_y, vec2 size) {
	return textureGrad(volume, vec3(at.xy * size, at.z), at_x * size, at_y * size);
}

void fragment() {
#ifdef LENS_FADE
	// The floor is in the same mesh: the camera is kept above it.
	bool underfoot = world_normal.y > 0.95 && world_pos.y - MODEL_MATRIX[3].y < 0.1;
	if (!IN_SHADOW_PASS && !underfoot && lens_dissolves(length(VERTEX), FRAGCOORD.xy)) {
		discard;
	}
#endif
	vec3 facet = normalize(world_normal);
	vec3 axis = abs(facet);
	vec2 plane = axis.y > axis.x && axis.y > axis.z
			? world_pos.xz : (axis.x > axis.z ? world_pos.zy : world_pos.xy);
	vec3 broad = texture(wear_noise, plane * 0.31).rgb;
	vec3 close = texture(wear_noise, plane.yx * 1.9 + 0.37).rgb;
	float metal = max(UV2.x, 0.0);
	float cloth = max(-UV2.x, 0.0);
	vec3 across_world = dFdx(world_pos);
	vec3 along_world = dFdy(world_pos);
	vec2 uv_x = dFdx(UV);
	vec2 uv_y = dFdy(UV);
	bool flat_lying = axis.y > axis.x && axis.y > axis.z;
	bool facing_x = axis.x > axis.z;

	// What this point is made of: wood, stone and plaster have their own volume, in real metres.
	float matter = -1.0;
	if (metal < 0.5 && cloth < 0.5) {
		if (UV.y < 0.25) {
			matter = UV2.y > 0.74 ? 1.0 : 0.0;
		} else if (UV.y < 0.5) {
			matter = 2.0;
		} else if (UV.x < 0.5 && UV.y < 0.75) {
			matter = 3.0;
		}
	}
	vec3 base;
	vec3 climb = vec3(0.0);
	float orm_rough = 0.8;
	if (matter >= 0.0) {
		vec2 at;
		vec2 at_x;
		vec2 at_y;
		vec3 axis_u;
		vec3 axis_v;
		float drawn = 0.0;
		vec2 twin = vec2(0.0);
		vec2 twin_scale = vec2(1.0);
		if (matter > 1.5) {
			at = plane;
			at_x = flat_lying ? across_world.xz : (facing_x ? across_world.zy : across_world.xy);
			at_y = flat_lying ? along_world.xz : (facing_x ? along_world.zy : along_world.xy);
			axis_u = !flat_lying && facing_x ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
			axis_v = flat_lying ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
			if (matter < 2.5) {
				// Every stone has its cell in the atlas: the same cell, the same piece of rock.
				vec2 cell = floor(UV * 8.0);
				at += fract(sin(vec2(dot(cell, vec2(12.99, 78.23)), dot(cell, vec2(39.35, 11.14)))) * 437.58) * 2.0;
			}
		} else {
			// The grain follows the atlas coordinates, so every board keeps its own piece of wood, but
			// its size is measured on the surface. Steps of an octave: the same on a whole face.
			vec3 side_a = normalize(across_world);
			vec3 side_b = cross(facet, side_a);
			mat2 pixel = mat2(vec2(dot(across_world, side_a), dot(across_world, side_b)),
					vec2(dot(along_world, side_a), dot(along_world, side_b)));
			// Climb of u and v for every metre of surface: safe also where one of the two stands still.
			mat2 rise = mat2(uv_x, uv_y) * inverse(pixel);
			vec2 climb_u = vec2(rise[0].x, rise[1].x);
			vec2 climb_v = vec2(rise[0].y, rise[1].y);
			vec2 metres = 1.0 / clamp(vec2(length(climb_u), length(climb_v)), vec2(0.02), vec2(2.0));
			axis_u = normalize(side_a * climb_u.x + side_b * climb_u.y + 1e-7);
			axis_v = normalize(side_a * climb_v.x + side_b * climb_v.y + 1e-7);
			// Where the atlas is neither stretched nor blurred its drawing stays, under the new relief.
			vec2 texels = ATLAS_SIZE / metres;
			float tightest = min(texels.x, texels.y);
			drawn = smoothstep(130.0, 330.0, tightest) * smoothstep(0.18, 0.40, tightest / max(texels.x, texels.y));
			vec2 octave = log2(metres);
			vec2 step_at = floor(octave + 0.5);
			vec2 scale = exp2(step_at);
			// Near the limit of a step both sizes are mixed: no flicker between one and the other.
			vec2 over = octave - step_at;
			twin = smoothstep(vec2(0.34), vec2(0.5), abs(over)) * 0.5;
			twin_scale = exp2(sign(over));
			at = UV * scale;
			at_x = uv_x * scale;
			at_y = uv_y * scale;
			// A side painted with one line of the atlas has no second direction: it is taken from space.
			bool lost_u = length(climb_u) < 0.02;
			bool lost_v = !lost_u && (length(climb_v) < 0.02 || abs(dot(axis_u, axis_v)) > 0.9);
			if (lost_u && length(climb_v) < 0.02) {
				// Painted with a single point of the atlas: upright grain, all from space.
				axis_u = flat_lying ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
				axis_v = !flat_lying && facing_x ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
				at = vec2(dot(world_pos, axis_u), dot(world_pos, axis_v));
				at_x = vec2(dot(across_world, axis_u), dot(across_world, axis_v));
				at_y = vec2(dot(along_world, axis_u), dot(along_world, axis_v));
				twin = vec2(0.0);
			} else if (lost_u) {
				axis_u = cross(facet, axis_v);
				at.x = dot(world_pos, axis_u);
				at_x.x = dot(across_world, axis_u);
				at_y.x = dot(along_world, axis_u);
				twin.x = 0.0;
			} else if (lost_v) {
				axis_v = cross(facet, axis_u);
				at.y = dot(world_pos, axis_v);
				at_x.y = dot(across_world, axis_v);
				at_y.y = dot(along_world, axis_v);
				twin.y = 0.0;
			}
		}
		at /= VOLUME_METRES;
		at_x /= VOLUME_METRES;
		at_y /= VOLUME_METRES;
		vec4 body = textureGrad(volume, vec3(at, matter), at_x, at_y);
		// The two directions change step on their own: mixing them together left specks on the beams.
		if (twin.x > 0.0) {
			body = mix(body, grain(vec3(at, matter), at_x, at_y, vec2(twin_scale.x, 1.0)), twin.x);
		}
		if (twin.y > 0.0) {
			vec4 other = grain(vec3(at, matter), at_x, at_y, vec2(1.0, twin_scale.y));
			if (twin.x > 0.0) {
				other = mix(other, grain(vec3(at, matter), at_x, at_y, twin_scale), twin.x);
			}
			body = mix(body, other, twin.y);
		}
		// Far away the relief sinks into the colour, or its lit side would sparkle point by point.
		float texels_seen = max(length(at_x), length(at_y)) * 2048.0;
		float shown = relief * mix(1.0, 0.3, smoothstep(1.2, 5.0, texels_seen)) * (matter > 2.5 ? 0.6 : (matter > 0.5 && matter < 1.5 ? 0.7 : 1.0));
		vec2 slope = (body.rg - 0.5) * 2.0 * VOLUME_SLOPE * shown;
		climb = axis_u * slope.x + axis_v * slope.y;
		base = textureLod(albedo_atlas, UV, matter > 2.5 ? WALL_LOD : PIECE_LOD).rgb;
		if (matter < 2.5) {
			drawn = matter > 1.5 ? 0.55 : drawn * 0.8;
			base = mix(base, textureGrad(albedo_atlas, UV, uv_x, uv_y).rgb, drawn);
		}
		float depth = matter > 2.5 ? hollow_shade * 0.3 : hollow_shade;
		base *= COLOR.rgb * body.a * 2.0 * mix(1.0 - depth, 1.0 + depth * 0.5, body.b);
		orm_rough = UV2.y + (0.5 - body.b) * 0.25;
	} else {
		vec3 orm = texture(orm_atlas, UV).rgb;
		orm_rough = orm.g;
		base = texture(albedo_atlas, UV).rgb * COLOR.rgb * mix(1.0, orm.r, 0.5);
		vec4 grain = texture(grain_albedo, plane * grain_scale);
		base *= mix(vec3(1.0), grain.rgb * 2.0, grain.a * 0.8);
	}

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
	}
	if (layer > 1.5) {
		spot = plane * tile;
	}
	vec2 detail_bump = vec2(0.5);
	// The gradients come from the unbroken coordinates: no seams where the cell or the plane changes.
	bool own_cell = layer == 0.0 || layer == 1.0;
	vec3 across = across_world * tile;
	vec3 along = along_world * tile;
	vec2 step_x = own_cell ? uv_x * 8.0
			: (flat_lying ? across.xz : (facing_x ? across.zy : across.xy));
	vec2 step_y = own_cell ? uv_y * 8.0
			: (flat_lying ? along.xz : (facing_x ? along.zy : along.xy));
	if (layer >= 0.0) {
		vec3 detail = textureGrad(detail_albedo, vec3(spot, layer), step_x, step_y).rgb;
		detail_bump = textureGrad(detail_normal, vec3(spot, layer), step_x, step_y).rg;
		base = layer < 1.5 ? detail * COLOR.rgb : base * mix(vec3(1.0), detail / DETAIL_GREY, share);
	}

	// Dirt settles in hollows, near the floor and in broad uneven patches.
	float hollow = clamp(baked.a, 0.0, 1.0);
	float edge = clamp(-baked.a, 0.0, 1.0);
	float wall_foot = (1.0 - smoothstep(0.0, 0.55, world_pos.y - MODEL_MATRIX[3].y)) * (1.0 - axis.y);
	float grime = smoothstep(0.42, 0.88, broad.r * 0.75 + close.g * 0.25 + hollow * 0.35 + wall_foot * 0.22);
	base *= mix(vec3(1.0), grime_color, grime * grime_amount * (1.0 - cloth * 0.5));
	base *= 0.90 + 0.20 * close.g;
	// Corners rubbed by hands and years: paler wood and stone, bare bright metal.
	float rub = smoothstep(0.30, 0.62, edge * (0.55 + 0.9 * broad.g)) * edge_wear * (1.0 - cloth);
	base = mix(base, base * 1.55 + vec3(0.030, 0.022, 0.014), rub);
	float scratch = smoothstep(0.62, 0.90, close.b) * axis.y * (1.0 - cloth);
	base *= 1.0 - scratch * 0.14;

	float rough = mix(UV2.y, orm_rough, 0.45 * (1.0 - cloth) * (1.0 - metal)) + (broad.r - 0.5) * 0.30 + (close.g - 0.5) * 0.18 + grime * 0.12;
	rough -= smoothstep(0.94, 0.99, world_normal.y) * step(UV2.y, 0.7) * floor_polish * smoothstep(0.35, 0.75, 1.0 - broad.r) * (1.0 - metal);
	rough -= rub * metal * 0.15;
	// Rough-sawn ceilings, beams and walls do not shine: only what is worn from above does.
	float matte = smoothstep(0.55, -0.1, world_normal.y) * (1.0 - metal) * step(0.4, UV2.y);
	rough = clamp(mix(rough, max(rough, 0.86), matte), 0.16, 1.0);

	ALBEDO = base;
	METALLIC = metal * (1.0 - grime * 0.35);
	ROUGHNESS = rough;
	SPECULAR = mix(mix(0.42, 0.20, matte), 0.18, cloth);
	if (matter < 0.0) {
		vec2 bump = (own_cell ? vec2(0.5) : texture(normal_atlas, UV).rg) + (detail_bump - 0.5) * 1.3
				+ (texture(grain_normal, plane * grain_scale).rg - 0.5) * 0.7;
		bump = (clamp(bump, 0.0, 1.0) - 0.5) * 2.0 * normal_depth * (1.0 - cloth * 0.4);
		climb = -(INV_VIEW_MATRIX * vec4(TANGENT * bump.x + BINORMAL * bump.y, 0.0)).xyz;
	}
	vec3 bumped = normalize(facet - climb);
	NORMAL = normalize((VIEW_MATRIX * vec4(FRONT_FACING ? bumped : -bumped, 0.0)).xyz);

	float facing = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	// Fuzz on wool and linen; a hint of the room mirrored in metal and glaze.
	float fuzz = cloth * pow(1.0 - facing, 3.0) * 0.55;
	float gloss = (1.0 - rough) * mix(pow(1.0 - facing, 4.0) * 0.5, 0.85, metal);
	float from_fire = leaning(key_fire, world_pos, facet, bumped);
	if (key_lamp.w > 0.0) {
		vec3 one = key_fire.xyz - world_pos;
		vec3 two = key_lamp.xyz - world_pos;
		float near_one = key_fire.w / (0.3 + dot(one, one));
		float near_two = key_lamp.w / (0.3 + dot(two, two));
		from_fire = mix(from_fire, leaning(key_lamp, world_pos, facet, bumped), near_two / (near_one + near_two));
	}
	float from_day = leaning(key_day, world_pos, facet, bumped);
	vec3 light = (max(baked.rgb, vec3(0.0)) * fire_level * from_fire
			+ max(baked_day, vec3(0.0)) * day_tint * from_day) * bounce_energy;
	light += shade * (1.0 - smoothstep(0.0, 0.30, dot(light, vec3(0.3, 0.6, 0.1)))) * (1.0 - hollow * 0.6);
	EMISSION = light * (base * (1.0 - metal * 0.6) + fuzz * (base + 0.05) + gloss * mix(vec3(0.6), base * 1.6, metal));
}
