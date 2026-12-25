// PROTOTYPE - NOT FOR PRODUCTION
// Pieces that terrain_relief.gd sets into a copy of the finished terrain shader. Not a normal
// include: the script cuts it at the //@ lines. Everything that says which texture lies where
// (control map, auto shader, anti-repetition, weights by height) follows the plugin's fragment().
//@HEAD
#include "res://prototypes/rilievo-vero/luce/relief_light.gdshaderinc"

group_uniforms relief;
uniform sampler2DArray relief_heights : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray relief_or0 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray relief_or1 : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 relief_layer[32];            // depth (m), height at rest (0..1), share of the swell
uniform vec2 relief_target;
uniform vec2 relief_fade = vec2(20.0, 30.0);
uniform float relief_gain = 1.0;
uniform float relief_rut = 0.12;         // depth of the cart ruts (m)
uniform float relief_swell = 0.35;        // share of the drawn hollows that becomes real
uniform vec3 relief_sun_dir = vec3(0.0, 1.0, 0.0); // world space, towards the sun
uniform float relief_floor = 0.12;        // sun left in the relief shadow
uniform float relief_form = 0.9;          // how much the slope of the relief shades the tone
uniform float relief_least = 0.45;        // sky left at the bottom of a joint
uniform float relief_finest = 0.015625;   // metres between the vertices of grid 0
uniform float relief_half = 64.0;         // cells from the centre to the border of a grid
uniform int relief_steps = 6;             // 0 = mesh only
uniform vec2 relief_march = vec2(9.0, 14.0);
uniform float relief_detail = 1.0;
uniform int relief_view = 0;              // 1 grey clay, 2 height reads / 20
group_uniforms;

const float RELIEF_TEXELS = 1024.0;
const float RELIEF_LEFTOVER = 0.03;       // metres the full height may stray from the mesh

varying float v_lift;                     // relief of the material the mesh already has (m)
varying float v_rise;                     // and the whole of it, ruts and hollows too

// The texture that shows at a point, with the rigid turn that places it.
struct Top {
	int id;
	vec2 uv;
	vec2 turn;      // cos, sin from world xz to uv
	float scale;
	float share;    // part of the blend it has, 0..1
};

// Relief in metres of the blend at `xz`, over the smooth ground. `foot` = metres one sample
// stands for. `up` = y of the smooth normal, `swell` = share of the painted hollows.
float material_relief(vec2 xz, float foot, out Top top, out float ground, out float up,
		out float swell, out bool hole) {
	top = Top(0, vec2(0.0), vec2(1.0, 0.0), 1.0, 0.0);
	swell = 0.0;
	vec2 at = xz * _vertex_density;
	vec2 corner = floor(at);
	vec2 f = at - corner;
	vec4 w = vec4((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
	ivec3 index[4];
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
	vec4 h;
	uvec4 control;
	for (int i = 0; i < 4; i++) {
		h[i] = texelFetch(_height_maps, index[i], 0).r;
		control[i] = floatBitsToUint(texelFetch(_control_maps, index[i], 0).r);
	}
	ground = dot(h, w);
	vec2 fall = vec2(mix(h[2] - h[3], h[1] - h[0], f.y), mix(h[0] - h[3], h[1] - h[2], f.x));
	up = inversesqrt(1.0 + dot(fall, fall) * _vertex_density * _vertex_density);
	hole = any(notEqual(control & uvec4(4u), uvec4(0u)));
	float auto_blend = clamp(auto_slope * 2.0 * (up - 1.0) + 1.0
			- auto_height_reduction * 0.01 * ground, 0.0, 1.0);
	uint by_slope = ((uint(auto_base_texture) & 0x1Fu) << 27u)
			| ((uint(auto_overlay_texture) & 0x1Fu) << 22u)
			| ((uint(auto_blend * 255.0 + 0.5) & 0xFFu) << 14u);
	uvec4 is_auto = control & uvec4(1u);
	control = control * (1u - is_auto) + by_slope * is_auto;

	ivec4 id_0 = ivec4(control >> uvec4(27u) & uvec4(0x1Fu));
	ivec4 id_1 = ivec4(control >> uvec4(22u) & uvec4(0x1Fu));
	vec4 over = vec4(control >> uvec4(14u) & uvec4(0xFFu)) * DIV_255;
	float sharpness = 60.0 * blend_sharpness + 4.0;
	float total = 0.0;
	float lift = 0.0;
	float best = 0.0;
	ivec3 last = ivec3(-1);
	vec2 uv = vec2(0.0);
	vec2 turn = vec2(1.0, 0.0);
	float scale = 1.0;
	float height = 0.0;
	ivec3 best_key = ivec3(-2);
	for (int i = 0; i < 4; i++) {
		if (w[i] < 0.002) {
			continue;
		}
		for (int k = 0; k < 2; k++) {
			int id = k == 0 ? id_0[i] : id_1[i];
			if (k == 1 && id == id_0[i]) {
				continue;
			}
			float share = dot(w, vec4(equal(id_0, ivec4(id))) * (1.0 - over)
					+ vec4(equal(id_1, ivec4(id))) * over);
			// Under this share the weight by height never lets a texture come out.
			if (share < 0.06 || (k == 0 ? over[i] >= 1.0 : over[i] <= 0.0)) {
				continue;
			}
			float size = DECODE_SCALE(control[i]);
			float angle = DECODE_ANGLE(control[i]);
			vec2 cs = vec2(cos(angle), sin(angle));
			float s = _texture_uv_scale_array[id];
			vec2 spot = (_region_locations[max(index[i].z, 0)] * _region_size + vec2(index[i].xy))
					* _vertex_spacing * size;
			vec2 centre = floor(rotate_vec2(spot, cs) * s + 0.5);
			ivec3 key = ivec3(id, ivec2(centre));
			if (key != last) {
				vec2 chance = (random(centre) * 2.0 - 1.0) * _texture_detile_array[id] * TAU;
				vec2 own = vec2(cos(chance.x), sin(chance.x));
				uv = rotate_vec2(rotate_vec2(xz * size, cs) * s - centre, own) + centre + chance.y - 0.5;
				turn = vec2(own.x * cs.x - own.y * cs.y, own.y * cs.x + own.x * cs.y);
				scale = s * size;
				height = textureLod(relief_heights, vec3(uv, float(id)),
						log2(foot * RELIEF_TEXELS * scale)).r;
				last = key;
			}
			float score = exp2(sharpness * log2(w[i] + share + height)) * w[i];
			total += score;
			lift += score * (height - relief_layer[id].y) * relief_layer[id].x;
			swell += score * relief_layer[id].z;
			if (key == best_key) {
				best += score;
			} else if (score > best) {
				best = score;
				best_key = key;
				top = Top(id, uv, turn, scale, 0.0);
			}
		}
	}
	total = max(total, 1e-9);
	top.share = best / total;
	swell /= total;
	return lift / total;
}

float relief_strength(vec2 xz, float up) {
	return relief_gain * (1.0 - smoothstep(relief_fade.x, relief_fade.y, distance(xz, relief_target)))
			* smoothstep(0.85, 0.93, up);
}

// The ruts and the hollows that STORYBOOK_PAINT draws, as metres. Same functions, same places.
float painted_relief(vec2 xz, float swell) {
	vec2 road = textureLod(road_map, xz / land_size + 0.5, 0.0).rg * 8.0;
	float unsteady = patch_noise(xz * 0.21) * 0.7 - 0.5 + patch_noise(xz * 0.9) * 0.3;
	float aside = (road.x - 0.80 + unsteady * 0.62) / 0.22;  // squared by hand: pow(-x, 2.0) is NaN
	float rut = exp(-aside * aside) * smoothstep(1.5, 2.0, road.y);
	rut *= 0.45 + 0.9 * patch_noise(xz * 0.8 + 3.0);
	float hollows = patch_noise(xz * 0.55) * 0.14 + patch_noise(xz * 2.3) * 0.045 - 0.0925;
	return hollows * relief * relief_swell * swell - rut * relief_rut;
}

//@VERTEX
void vertex() {
	// UV = cell of its grid, UV2 = (grid, 1 on the inner border). See suolo/ring.gdshader.
	v_camera_pos = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	float s = relief_finest * exp2(UV2.x);
	bool inner = UV2.y > 0.5;
	float jump = inner ? s : 2.0 * s;
	vec2 cell = floor(relief_target / jump) * (jump / s) + UV;
	vec2 d = abs(cell * s - relief_target) / s;
	float a = inner ? 0.0 : smoothstep(relief_half * 0.62, relief_half - 3.0, max(d.x, d.y));
	vec2 xz = (cell - mod(cell, 2.0) * a) * s;
	Top top;
	float ground;
	float up;
	float swell;
	bool hole;
	float lift = material_relief(xz, s * exp2(a - 0.35), top, ground, up, swell, hole);
	float strength = relief_strength(xz, up);
	v_lift = lift * strength;
	v_rise = v_lift + (strength > 0.0 ? painted_relief(xz, swell) * strength : 0.0);
	// v_vertex stays on the smooth ground: colours, zones and roads do not move.
	v_vertex = vec3(xz.x, ground, xz.y);
	v_vertex_xz_dist = distance(xz, v_camera_pos.xz);
	UV = xz * _vertex_density;
	UV2 = UV * _region_texel_size + 0.5 * _region_texel_size;
	if (hole) {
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
	return clamp(1.0 + relief_form * (max(dot(n, l), 0.0) - max(dot(v_even, l), 0.0)), 0.62, 1.22);
}

//@PIXEL
	// The mesh carries the relief its grid can hold; a short march finds what it left out.
	vec3 shift = vec3(0.0);
	Top top;
	float relief_reads = 0.0;
	float r_ground;
	float r_up;
	float r_swell;
	bool r_hole;
	vec3 r_dx = dFdx(v_vertex);
	vec3 r_dy = dFdy(v_vertex);
	float r_foot = max(sqrt(max(abs(r_dx.x * r_dy.z - r_dx.z * r_dy.x), 1e-12)), 0.0015);
	material_relief(v_vertex.xz, r_foot, top, r_ground, r_up, r_swell, r_hole);
	float r_strength = relief_strength(v_vertex.xz, r_up);
	{
		vec3 eye_ray = v_vertex + vec3(0.0, v_rise, 0.0) - v_camera_pos;
		float away = length(eye_ray);
		eye_ray /= away;
		// Only where one texture rules: a seam between two keeps the shape of the mesh.
		float near_by = (1.0 - smoothstep(relief_march.x, relief_march.y, away))
				* smoothstep(0.6, 0.95, top.share) * min(r_strength, 1.0);
		if (relief_steps > 0 && near_by > 0.01) {
			float rate = max(-(eye_ray.y + dot(w_normal.xz, eye_ray.xz) / w_normal.y), 0.02);
			vec2 along = rotate_vec2(eye_ray.xz, top.turn) * top.scale;
			float depth = relief_layer[top.id].x * r_strength;
			float rest = relief_layer[top.id].y;
			float lod = log2(r_foot * RELIEF_TEXELS * top.scale);
			// Metres between the ray at t and the full surface.
			#define OVER(t) (v_lift - rate * (t) - depth \
					* (textureLod(relief_heights, vec3(top.uv + along * (t), float(top.id)), lod).r - rest))
			float off = abs(OVER(0.0));
			float span = min(min(1.5 * off + 0.003, RELIEF_LEFTOVER) * near_by / rate, 0.16);
			int steps = clamp(int(ceil(span / 0.014)), 3, relief_steps);
			float dt = 2.0 * span / float(steps);
			float t = -span;
			float gap = OVER(t);
			relief_reads += 2.0;
			for (int i = 0; i < 2 && gap <= 0.0; i++) {
				t -= dt;
				gap = OVER(t);
				relief_reads += 1.0;
			}
			float hit = t;
			float before = gap;
			int spare = near_by > 0.5 ? 4 : 0;
			for (int i = 0; i < steps + spare && gap > 0.0; i++) {
				dt *= i >= steps ? 1.35 : 1.0;
				t += dt;
				before = gap;
				gap = OVER(t);
				relief_reads += 1.0;
				hit = t;
			}
			if (gap <= 0.0 && before > 0.0) {
				hit = t - dt * gap / (gap - before);
			}
			shift = vec3(eye_ray.x, 0.0, eye_ray.z) * hit;
			top.uv += along * hit;
		}
	}

//@SHADE
	{
		vec4 r_dd = vec4(rotate_vec2(r_dx.xz, top.turn), rotate_vec2(r_dy.xz, top.turn)) * top.scale;
		vec4 lo = textureGrad(relief_or0, vec3(top.uv, float(top.id)), r_dd.xy, r_dd.zw);
		vec4 hi = textureGrad(relief_or1, vec3(top.uv, float(top.id)), r_dd.xy, r_dd.zw);
		lo *= lo * 2.0 * r_strength;
		hi *= hi * 2.0 * r_strength;
		vec2 texels = vec2(length(r_dd.xy), length(r_dd.zw)) * RELIEF_TEXELS;
		float blur = max(log2(max(min(texels.x, texels.y), 1e-4)), 0.0);
		float soft = 0.05 + 0.1625 * min(blur, 8.0) * sqrt(dot(lo + hi, vec4(0.125)));
		vec3 sun_here = vec3(rotate_vec2(vec2(dot(relief_sun_dir, w_tangent),
				-dot(relief_sun_dir, w_binormal)), top.turn), dot(relief_sun_dir, w_normal));
		v_sun = mix(relief_floor, 1.0, relief_sun(lo, hi, normalize(sun_here), soft));
		v_even = mat3(VIEW_MATRIX) * w_normal;
		float sky = mix(relief_least, 1.0, relief_sky(lo, hi));
		if (relief_view == 1) {
			ALBEDO = vec3(0.42);
		}
		v_cavity = max(relief_bounce(sky, ALBEDO), vec3(0.05));
		ALBEDO *= v_cavity;
		specular *= sky;
		if (relief_view == 2) {
			ALBEDO = vec3(0.0);
			EMISSION = vec3(relief_reads / 20.0);
		}
	}

//@END
