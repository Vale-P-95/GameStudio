// Pieces that GroundRelief sets into a copy of the finished terrain shader. Not a normal include:
// the script cuts it at the //@ lines. The rules that say which texture lies where (control map,
// auto shader, anti-repetition, blend by height) are those of the Terrain3D fragment().
//@HEAD
group_uniforms relief;
uniform sampler2DArray relief_low : filter_linear_mipmap, repeat_enable;   // horizons 0..135 degrees
uniform sampler2DArray relief_high : filter_linear_mipmap, repeat_enable;  // horizons 180..315 degrees
uniform vec4 relief_layer[32];            // depth (m), height at rest (0..1), painted hollows, joints
uniform vec2 relief_target;
uniform vec2 relief_fade = vec2(14.0, 22.0);
uniform float relief_gain = 1.0;
uniform float relief_rut = 0.10;          // depth of the cart ruts (m)
uniform float relief_swell = 0.35;        // share of the drawn hollows that becomes real
uniform vec3 relief_sun_dir = vec3(0.0, 1.0, 0.0); // world space, towards the sun
uniform float relief_floor = 0.40;        // sun left in the relief shadow
uniform float relief_form = 0.9;          // how much the slope of the relief shades the tone
uniform float relief_least = 0.65;        // sky left at the bottom of a joint
uniform float relief_finest = 0.015625;   // metres between the vertices of grid 0
uniform float relief_half = 48.0;         // cells from the centre to the border of a grid
uniform float relief_mip_bias = 0.0;      // bias of the viewport: samplers add it to textureLod too
uniform int relief_steps = 6;             // 0 = mesh only
uniform vec2 relief_march = vec2(7.0, 12.0);
uniform float relief_detail = 1.0;
uniform int relief_view = 0;              // 1 grey clay, 2 height reads / 20
group_uniforms;

const float RELIEF_LEFTOVER = 0.02;       // metres the full height may stray from the mesh
const float RELIEF_TILE_HALF = 0.501;     // not 0.5: corners on the line go the same way on the CPU
const float RELIEF_SOFT = 0.08;           // half width of the sun edge (radians)

varying float v_lift;                     // relief of the material the mesh already has (m)
varying float v_rise;                     // and the whole of it, ruts and hollows too
varying vec3 v_ground;                    // smooth normal of the land, not unit length
varying float v_low_up;                   // the steepest of the four corners around the vertex
varying float v_firm;                     // relief left by the slope and by the distance, 0..1
varying vec4 v_tint;                      // colour map

// A texture that shows at a point, with the rigid turn that places it.
struct Pick {
	int id;
	vec2 uv;
	vec2 turn;      // cos, sin from world xz to uv
	float scale;
	float weight;
	float height;   // 0..1, as read for the blend
};

// Everything the control map says about a point.
struct Soil {
	Pick first;
	Pick second;
	float lift;     // metres over the smooth ground
	float swell;    // share of the painted hollows
	float seam;     // 1 where two turns of a jointed texture meet: a joint is cut there
	ivec4 id_0;
	ivec4 id_1;
	vec4 share_0;
	vec4 share_1;
};

// Middle of the tile that turns as one. A texture that does not turn is one tile.
vec2 relief_tile(vec2 spot, int id) {
	return _texture_detile_array[id] == vec2(0.0) ? vec2(0.0) : floor(spot + RELIEF_TILE_HALF);
}

// Texture `id` at xz, with the turn painted on a corner and the chance of its tile.
Pick relief_pick(vec2 xz, float texels, int id, vec2 cs, float size, vec2 centre) {
	Pick pick;
	vec2 chance = (random(centre) * 2.0 - 1.0) * _texture_detile_array[id] * TAU;
	vec2 own = vec2(cos(chance.x), sin(chance.x));
	pick.id = id;
	pick.scale = _texture_uv_scale_array[id] * size;
	pick.uv = rotate_vec2(rotate_vec2(xz, cs) * pick.scale - centre, own) + centre + chance.y - 0.5;
	pick.turn = vec2(own.x * cs.x - own.y * cs.y, own.y * cs.x + own.x * cs.y);
	pick.height = textureLod(_texture_array_albedo, vec3(pick.uv, float(id)),
			log2(texels * pick.scale) - relief_mip_bias).a;
	pick.weight = 1.0;
	return pick;
}

float relief_texels() {
	return float(textureSize(_texture_array_albedo, 0).x);
}

vec4 relief_corners(vec2 at, out ivec3 index[4]) {
	vec2 corner = floor(at);
	vec2 f = at - corner;
	index[3] = get_index_coord(corner);
	if (index[3].z >= 0 && max(index[3].x, index[3].y) < int(_region_size) - 1) {
		index[0] = index[3] + ivec3(0, 1, 0);
		index[1] = index[3] + ivec3(1, 1, 0);
		index[2] = index[3] + ivec3(1, 0, 0);
	} else {
		index[0] = get_index_coord(corner + vec2(0.0, 1.0));
		index[1] = get_index_coord(corner + vec2(1.0, 1.0));
		index[2] = get_index_coord(corner + vec2(1.0, 0.0));
	}
	return vec4((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
}

uvec4 relief_control(ivec3 index[4]) {
	uvec4 control;
	for (int i = 0; i < 4; i++) {
		control[i] = index[i].z < 0 ? 1u : floatBitsToUint(texelFetch(_control_maps, index[i], 0).r);
	}
	return control;
}

uvec4 relief_auto(uvec4 control, float up, float height) {
	float blend = clamp(auto_slope * 2.0 * (up - 1.0) + 1.0
			- auto_height_reduction * 0.01 * height, 0.0, 1.0);
	uint by_slope = ((uint(auto_base_texture) & 0x1Fu) << 27u)
			| ((uint(auto_overlay_texture) & 0x1Fu) << 22u)
			| ((uint(blend * 255.0 + 0.5) & 0xFFu) << 14u);
	uvec4 is_auto = control & uvec4(1u);
	return control * (1u - is_auto) + by_slope * is_auto;
}

// The blend of the plugin with one read of height per texture that can show, colours left out.
// `foot` = metres one sample stands for.
Soil relief_soil(vec2 xz, float foot, vec4 w, ivec3 index[4], uvec4 control) {
	Soil soil;
	soil.first = Pick(0, vec2(0.0), vec2(1.0, 0.0), 1.0, 0.0, 0.0);
	soil.second = soil.first;
	soil.id_0 = ivec4(control >> uvec4(27u) & uvec4(0x1Fu));
	soil.id_1 = ivec4(control >> uvec4(22u) & uvec4(0x1Fu));
	vec4 over = vec4(control >> uvec4(14u) & uvec4(0xFFu)) * DIV_255;
	soil.share_0 = (1.0 - over) * w;
	soil.share_1 = over * w;
	soil.lift = 0.0;
	soil.swell = 0.0;
	soil.seam = 0.0;
	float texels = foot * relief_texels();
	// Most of the land: four corners with one texture, turned as one.
	if (all(equal(control, control.xxxx)) && (over.x <= 0.0 || over.x >= 1.0)) {
		int id = over.x <= 0.0 ? soil.id_0.x : soil.id_1.x;
		float size = DECODE_SCALE(control.x);
		float angle = DECODE_ANGLE(control.x);
		vec2 cs = vec2(cos(angle), sin(angle));
		vec2 tiles[4];
		for (int i = 0; i < 4; i++) {
			tiles[i] = relief_tile(rotate_vec2((_region_locations[max(index[i].z, 0)] * _region_size
					+ vec2(index[i].xy)) * _vertex_spacing * size, cs) * _texture_uv_scale_array[id], id);
		}
		if (tiles[0] == tiles[3] && tiles[1] == tiles[3] && tiles[2] == tiles[3]) {
			soil.first = relief_pick(xz, texels, id, cs, size, tiles[3]);
			soil.lift = (soil.first.height - relief_layer[id].y) * relief_layer[id].x;
			soil.swell = relief_layer[id].z;
			return soil;
		}
	}
	float sharpness = 60.0 * blend_sharpness + 4.0;
	float total = 0.0;
	ivec4 keys[2] = {ivec4(-2), ivec4(-2)};
	ivec4 last = ivec4(-1);
	Pick now = soil.first;
	for (int i = 0; i < 4; i++) {
		if (w[i] < 0.002) {
			continue;
		}
		float size = DECODE_SCALE(control[i]);
		float angle = DECODE_ANGLE(control[i]);
		vec2 cs = vec2(cos(angle), sin(angle));
		vec2 spot = rotate_vec2((_region_locations[max(index[i].z, 0)] * _region_size
				+ vec2(index[i].xy)) * _vertex_spacing * size, cs);
		for (int k = 0; k < 2; k++) {
			int id = k == 0 ? soil.id_0[i] : soil.id_1[i];
			if (k == 0 ? over[i] >= 1.0 : (over[i] <= 0.0 || id == soil.id_0[i])) {
				continue;
			}
			float share = dot(soil.share_0, vec4(equal(soil.id_0, ivec4(id))))
					+ dot(soil.share_1, vec4(equal(soil.id_1, ivec4(id))));
			// Under this share the weight by height never lets a texture come out.
			if (share < 0.06) {
				continue;
			}
			vec2 centre = relief_tile(spot * _texture_uv_scale_array[id], id);
			ivec4 key = ivec4(id, ivec2(centre), int(control[i] >> 7u & 0x7Fu));
			if (key != last) {
				now = relief_pick(xz, texels, id, cs, size, centre);
				last = key;
			}
			float height = now.height;
			float score = exp2(sharpness * log2(w[i] + share + height)) * w[i];
			total += score;
			soil.lift += score * (height - relief_layer[id].y) * relief_layer[id].x;
			soil.swell += score * relief_layer[id].z;
			now.weight = score;
			// Corners that carry the same texture in the same place are one.
			if (key == keys[0]) {
				soil.first.weight += score;
			} else if (key == keys[1]) {
				soil.second.weight += score;
				if (soil.second.weight > soil.first.weight) {
					Pick swap = soil.first;
					soil.first = soil.second;
					soil.second = swap;
					keys = {keys[1], keys[0]};
				}
			} else if (score > soil.first.weight) {
				soil.second = soil.first;
				soil.first = now;
				keys = {key, keys[0]};
			} else if (score > soil.second.weight) {
				soil.second = now;
				keys[1] = key;
			}
		}
	}
	total = max(total, 1e-9);
	soil.lift /= total;
	soil.swell /= total;
	soil.first.weight /= total;
	soil.second.weight /= total;
	// Two turns of the same slabs would run through each other: the lower ground of a joint
	// passes between them.
	vec4 layer = relief_layer[soil.first.id];
	float even = soil.second.weight / max(soil.first.weight + soil.second.weight, 1e-6);
	soil.seam = soil.first.id == soil.second.id ? layer.w * smoothstep(0.03, 0.30, even) : 0.0;
	soil.lift = mix(soil.lift, min(soil.lift, (0.08 - layer.y) * layer.x), soil.seam);
	return soil;
}

// 1 on flat ground, 0 where the terrain starts to take its textures from the side. One value for
// each corner, so that nothing steps where a square of the land ends.
float relief_firm(vec2 xz, vec4 ups, vec4 w) {
	return dot(smoothstep(vec4(side_view + 0.005), vec4(side_view + 0.08), ups), w)
			* (1.0 - smoothstep(relief_fade.x, relief_fade.y, distance(xz, relief_target)));
}

// The ruts and the hollows that STORYBOOK_PAINT draws, as metres. Same functions, same places.
float painted_relief(vec2 xz, float swell) {
	vec2 road = textureLod(road_map, xz / land_size + 0.5, 0.0).rg * 8.0;
	float rut = 0.0;
	if (road.y > 1.5) {
		float unsteady = patch_noise(xz * 0.21) * 0.7 - 0.5 + patch_noise(xz * 0.9) * 0.3;
		float aside = (road.x - 0.80 + unsteady * 0.62) / 0.22;
		rut = exp(-aside * aside) * smoothstep(1.5, 2.0, road.y);
		rut *= 0.45 + 0.9 * patch_noise(xz * 0.8 + 3.0);
	}
	float hollows = patch_noise(xz * 0.55) * 0.14 + patch_noise(xz * 2.3) * 0.045 - 0.0925;
	return hollows * relief * relief_swell * swell - rut * relief_rut;
}

// Horizon maps: tangents towards k * 45 degrees in the space of the image.
float relief_tangent(vec4 lo, vec4 hi, vec2 dir) {
	float a = fract(atan(dir.y, dir.x + 1e-5) / TAU + 1.0) * 8.0;
	int k = int(a) & 7;
	int n = (k + 1) & 7;
	return mix(k < 4 ? lo[k] : hi[k - 4], n < 4 ? lo[n] : hi[n - 4], fract(a));
}

float relief_sun(vec4 lo, vec4 hi, vec3 light, float softness) {
	float flat_len = max(length(light.xy), 1e-4);
	float t = relief_tangent(lo, hi, light.xy / flat_len);
	return smoothstep(-softness, softness, (light.z - t * flat_len) * inversesqrt(1.0 + t * t));
}

//@VERTEX
void vertex() {
	// VERTEX = (cell x, grid, cell z). A grid moves by two cells at a time: its vertices never
	// change place in the world, and the ones that the next grid lacks have already slid onto it.
	v_camera_pos = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	float s = relief_finest * exp2(VERTEX.y);
	vec2 cell = floor(relief_target / (2.0 * s)) * 2.0 + VERTEX.xz;
	vec2 d = abs(cell * s - relief_target) / s;
	float a = smoothstep(relief_half * 0.62, relief_half - 3.0, max(d.x, d.y));
	vec2 xz = (cell - mod(cell, 2.0) * a) * s;

	ivec3 index[4];
	vec2 at = xz * _vertex_density;
	vec4 w = relief_corners(at, index);
	vec2 corner = floor(at);
	float h[8];
	const vec2 AROUND[8] = {vec2(0, 1), vec2(1, 1), vec2(1, 0), vec2(0, 0),
			vec2(1, 2), vec2(2, 1), vec2(2, 0), vec2(0, 2)};
	for (int i = 0; i < 8; i++) {
		h[i] = texelFetch(_height_maps, i < 4 ? index[i] : get_index_coord(corner + AROUND[i]), 0).r;
	}
	float ground = dot(vec4(h[0], h[1], h[2], h[3]), w);
	vec3 n0 = normalize(vec3(h[0] - h[1], _vertex_spacing, h[0] - h[7]));
	vec3 n1 = normalize(vec3(h[1] - h[5], _vertex_spacing, h[1] - h[4]));
	vec3 n2 = normalize(vec3(h[2] - h[6], _vertex_spacing, h[2] - h[1]));
	vec3 n3 = normalize(vec3(h[3] - h[2], _vertex_spacing, h[3] - h[0]));
	v_ground = n0 * w[0] + n1 * w[1] + n2 * w[2] + n3 * w[3];
	v_low_up = min(min(n0.y, n1.y), min(n2.y, n3.y));
	v_tint = vec4(0.0);
	for (int i = 0; i < 4; i++) {
		v_tint += w[i] * (index[i].z < 0 ? COLOR_MAP_DEF : texelFetch(_color_maps, index[i], 0));
	}
	uvec4 control = relief_control(index);
	v_firm = relief_firm(xz, vec4(n0.y, n1.y, n2.y, n3.y), w);
	float strength = v_firm * relief_gain;
	v_lift = 0.0;
	v_rise = 0.0;
	if (strength > 0.0) {
		Soil soil = relief_soil(xz, s * exp2(a - 0.35), w, index,
				relief_auto(control, v_ground.y, ground));
		v_lift = soil.lift * strength;
		v_rise = v_lift + painted_relief(xz, soil.swell) * strength;
	}
	// v_vertex stays on the smooth ground: colours, zones and roads do not move.
	v_vertex = vec3(xz.x, ground, xz.y);
	v_vertex_xz_dist = distance(xz, v_camera_pos.xz);
	UV = at;
	UV2 = UV * _region_texel_size + 0.5 * _region_texel_size;
	if (any(notEqual(control & uvec4(4u), uvec4(0u)))) {
		v_vertex.x = 0.0 / 0.0;
	}
	VERTEX = (VIEW_MATRIX * vec4(v_vertex + vec3(0.0, v_rise, 0.0), 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
}

varying float v_sun;      // written by fragment() for light(): sun over the relief's horizon
varying vec3 v_cavity;    // occlusion already inside ALBEDO
varying vec3 v_even;      // view space normal of the smooth ground

// The three tones are flat over wide ranges of light: under a high sun every slope of the relief
// falls in the last one. This shades it by its slope against the smooth ground, so that the ground
// as a whole keeps the tone it has today.
float relief_shape(vec3 n, vec3 l) {
	return clamp(1.0 + relief_form * v_firm * (max(dot(n, l), 0.0) - max(dot(v_even, l), 0.0)), 0.62, 1.22);
}

// Colour, normal and roughness of one pick, as accumulate_material() reads them.
void relief_paint(Pick pick, vec3 ddx, vec3 ddy, inout material mat) {
	vec2 dx = rotate_vec2(ddx.xz, pick.turn) * pick.scale;
	vec2 dy = rotate_vec2(ddy.xz, pick.turn) * pick.scale;
	vec3 where = vec3(pick.uv, float(pick.id));
	vec4 alb = textureGrad(_texture_array_albedo, where, dx, dy);
	vec4 nrm = textureGrad(_texture_array_normal, where, dx, dy);
	alb.rgb *= _texture_color_array[pick.id].rgb;
	nrm.a = clamp(nrm.a + _texture_roughness_mod_array[pick.id], 0.0, 1.0);
	nrm.xyz = nrm.xzy * 2.0 - 1.0;
	float ao = length(nrm.xyz) * 2.0 - 1.0;
	float strong = _texture_ao_strength_array[pick.id];
	ao = mix(ao * ao * strong + 1.0 - strong, 1.0, alb.a * alb.a);
	nrm.xyz = normalize(nrm.xyz);
	nrm.xz = rotate_vec2(nrm.xz, pick.turn);
	mat.albedo_height += alb * pick.weight;
	mat.normal_rough += nrm * pick.weight;
	mat.normal_map_depth += _texture_normal_depth_array[pick.id] * pick.weight;
	mat.ao += ao * pick.weight;
	mat.ao_affect += _texture_ao_affect_array[pick.id] * pick.weight;
	mat.total_weight += pick.weight;
}

//@PIXEL
	ivec3 index[4];
	vec4 weights = relief_corners(uv, index);
	const bool bilerp = true;
	vec3 r_dx = dFdxCoarse(v_vertex);
	vec3 r_dy = dFdyCoarse(v_vertex);
	float bias = mix(mipmap_bias, depth_blur + 1.0,
			smoothstep(0.0, 1.0, (v_vertex_xz_dist - bias_distance) * DIV_1024));
	vec3 base_ddx = r_dx * bias;
	vec3 base_ddy = r_dy * bias;
	vec4 color_map = v_tint;
	vec3 w_normal = v_ground;
	vec3 w_tangent = normalize(cross(w_normal, vec3(0.0, 0.0, 1.0)));
	vec3 w_binormal = normalize(cross(w_normal, w_tangent));
	NORMAL = mat3(VIEW_MATRIX) * w_normal;
	TANGENT = mat3(VIEW_MATRIX) * w_tangent;
	BINORMAL = mat3(VIEW_MATRIX) * w_binormal;

	uvec4 control = relief_auto(relief_control(index), w_normal.y, v_vertex.y);
	float r_foot = max(sqrt(max(abs(r_dx.x * r_dy.z - r_dx.z * r_dy.x), 1e-12)), 0.0008);
	float r_strength = v_firm * relief_gain;
	Soil soil = relief_soil(v_vertex.xz, r_foot, weights, index, control);
	Pick top = soil.first;
	ivec4 t_id[2] = {soil.id_0, soil.id_1};
	vec4 weights_id_0 = soil.share_0;
	vec4 weights_id_1 = soil.share_1;
	float relief_reads = 0.0;
	material mat = material(vec4(0.0), vec4(0.0), 0.0, 0.0, 0.0, 0.0);
	if (v_low_up <= side_view) {
		// Steep ground takes its textures from the side, as the terrain does. No relief here.
		vec2 id = floor(uv);
		float h_a = get_height(id, vec2(1.0, 2.0));
		float h_b = get_height(id, vec2(2.0, 1.0));
		float h_c = get_height(id, vec2(2.0, 0.0));
		float h_d = get_height(id, vec2(0.0, 2.0));
		vec4 h = vec4(texelFetch(_height_maps, index[0], 0).r, texelFetch(_height_maps, index[1], 0).r,
				texelFetch(_height_maps, index[2], 0).r, texelFetch(_height_maps, index[3], 0).r);
		vec3 side[4] = {
			normalize(vec3(h[0] - h[1], _vertex_spacing, h[0] - h_d)),
			normalize(vec3(h[1] - h_b, _vertex_spacing, h[1] - h_a)),
			normalize(vec3(h[2] - h_c, _vertex_spacing, h[2] - h[1])),
			normalize(vec3(h[3] - h[2], _vertex_spacing, h[3] - h[0]))};
		mat3 TNB = mat3(w_tangent, w_normal, w_binormal);
		for (int i = 0; i < 4; i++) {
			ivec2 ids = ivec2(soil.id_0[i], soil.id_1[i]);
			vec2 shares = vec2(
					dot(soil.share_0, vec4(equal(soil.id_0, ids.xxxx))) + dot(soil.share_1, vec4(equal(soil.id_1, ids.xxxx))),
					dot(soil.share_0, vec4(equal(soil.id_0, ids.yyyy))) + dot(soil.share_1, vec4(equal(soil.id_1, ids.yyyy))));
			accumulate_material(base_ddx, base_ddy, TNB, weights[i], index[i], control[i], shares, ids,
					side[i], h[i], mat);
		}
	} else {
		vec3 eye_ray = v_vertex + vec3(0.0, v_rise, 0.0) - v_camera_pos;
		float away = length(eye_ray);
		eye_ray /= away;
		// The mesh carries the relief its grid can hold; a short march finds what it left out.
		// Only where one texture rules: a seam between two keeps the shape of the mesh.
		float near_by = (1.0 - smoothstep(relief_march.x, relief_march.y, away))
				* smoothstep(0.6, 0.95, top.weight) * min(r_strength, 1.0);
		if (relief_steps > 0 && near_by > 0.01) {
			float rate = max(-(eye_ray.y + dot(w_normal.xz, eye_ray.xz) / w_normal.y), 0.02);
			vec2 along = rotate_vec2(eye_ray.xz, top.turn) * top.scale;
			float depth = relief_layer[top.id].x * r_strength;
			float rest = relief_layer[top.id].y;
			float lod = log2(r_foot * relief_texels() * top.scale);
			// Metres between the ray at t and the full surface.
			#define OVER(t) (v_lift - rate * (t) - depth \
					* (textureLod(_texture_array_albedo, vec3(top.uv + along * (t), float(top.id)), lod).a - rest))
			// The blend has already read the surface under the mesh: over it or under it, the ray
			// goes the way that meets the full surface.
			float before = v_lift - depth * (top.height - rest);
			float way = before > 0.0 ? 1.0 : -1.0;
			float span = min(min(1.5 * abs(before) + 0.002, RELIEF_LEFTOVER) * near_by / rate, 0.12);
			int steps = clamp(int(ceil(span / 0.012)), 2, max(relief_steps, 2));
			float dt = 2.0 * span / float(steps) * way;
			float t = 0.0;
			float hit = 0.0;
			for (int i = 0; i < steps; i++) {
				t += dt;
				float gap = OVER(t);
				relief_reads += 1.0;
				hit = t;
				if (gap * way <= 0.0) {
					hit = t - dt * gap / (gap - before);
					break;
				}
				before = gap;
			}
			top.uv += along * hit;
		}
		relief_paint(top, base_ddx, base_ddy, mat);
		if (soil.second.weight > 0.04) {
			relief_paint(soil.second, base_ddx, base_ddy, mat);
		}
	}

//@SHADE
	v_sun = 1.0;
	v_cavity = vec3(1.0);
	v_even = mat3(VIEW_MATRIX) * normalize(w_normal);
	if (r_strength > 0.0) {
		vec2 r_du = rotate_vec2(r_dx.xz, top.turn) * top.scale;
		vec2 r_dv = rotate_vec2(r_dy.xz, top.turn) * top.scale;
		vec4 lo = textureGrad(relief_low, vec3(top.uv, float(top.id)), r_du, r_dv);
		vec4 hi = textureGrad(relief_high, vec3(top.uv, float(top.id)), r_du, r_dv);
		lo *= lo * 2.0 * r_strength;
		hi *= hi * 2.0 * r_strength;
		float texels = min(length(r_du), length(r_dv)) * float(textureSize(relief_low, 0).x);
		float blur = clamp(log2(max(texels, 1e-4)), 0.0, 8.0);
		float soft = RELIEF_SOFT + 0.1625 * blur * sqrt(dot(lo + hi, vec4(0.125)));
		vec3 sun_here = vec3(rotate_vec2(vec2(dot(relief_sun_dir, w_tangent),
				-dot(relief_sun_dir, w_binormal)), top.turn), dot(relief_sun_dir, normalize(w_normal)));
		v_sun = mix(relief_floor, 1.0, relief_sun(lo, hi, normalize(sun_here), soft));
		float open = dot(1.0 / (1.0 + lo * lo) + 1.0 / (1.0 + hi * hi), vec4(0.125));
		open *= 1.0 - 0.75 * soil.seam * r_strength;
		float sky = mix(relief_least, 1.0, open);
		if (relief_view == 1) {
			ALBEDO = vec3(0.42);
		}
		// Occlusion with the light that bounces inside the hollow (Jimenez 2016): dark but tinted.
		vec3 a = 2.0404 * ALBEDO - 0.3324;
		vec3 b = 4.7951 * ALBEDO - 0.6417;
		vec3 c = 2.7552 * ALBEDO + 0.6903;
		v_cavity = clamp(max(vec3(sky), ((sky * a - b) * sky + c) * sky), 0.05, 1.0);
		ALBEDO *= v_cavity;
		specular *= sky;
	}
	if (relief_view == 2) {
		ALBEDO = vec3(0.0);
		EMISSION = vec3(relief_reads / 20.0);
	}

//@END
