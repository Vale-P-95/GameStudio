// PROTOTYPE - NOT FOR PRODUCTION
// Whole material around relief_march. Variants, defined before the include (see materiale.gd):
//   RELIEF_EDGE   flat piece with ragged sides; needs CUSTOM0..2 from bordi.gd
//   RELIEF_SHELL  round piece (trunk, column) with a ragged outline; no extra data
//   RELIEF_ATLAS, RELIEF_CONES   see relief_march
// Without EDGE or SHELL there is no discard: early depth test stays on.
#include "res://luce/relief_light.gdshaderinc"
#include "res://pixel/relief_march.gdshaderinc"

uniform sampler2D colour_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : filter_linear_mipmap_anisotropic, repeat_enable;  // +Y, roughness in A
uniform sampler2D height_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D horizon_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D horizon_b : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float depth_m = 0.1;
uniform float stride_m = 0.03;
uniform int steps_low = 5;
uniform int steps_high = 24;
uniform float worn_m = 0.0;
uniform bool corner_wrap = true;  // RELIEF_EDGE: U runs on around the corners
uniform float inflate_m = 0.0;  // RELIEF_SHELL: the mesh grows by this much
uniform vec4 atlas_box = vec4(0.0);
uniform vec2 atlas_wrap = vec2(0.0);
uniform float cone_max = 0.25;
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);  // world, towards the sun
// Switches of the bench, not for the game.
uniform bool relief_on = true;
uniform int truth_steps = 0;
uniform int shadow_mode = 0;  // 0 horizon, 1 march with 8 reads, 2 march with 128 reads, 3 none
uniform bool bend_shadows = true;
uniform int view_mode = 0;  // 1 reads, 2 distance walked, 3 fade

#ifdef RELIEF_EDGE
varying vec4 edge_m;
varying vec4 grad_u;  // model space uv per metre, w = metres below the outer face
varying vec4 grad_v;  // w = handedness, doubled on the sides of a slab
#endif
varying float own_sun;

void vertex() {
#ifdef RELIEF_EDGE
	edge_m = CUSTOM0;
	grad_u = CUSTOM1;
	grad_v = CUSTOM2;
#endif
#ifdef RELIEF_SHELL
	VERTEX += NORMAL * inflate_m;
#endif
}

void fragment() {
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec3 n = normalize(NORMAL);
	vec3 face_n = n;
	vec3 mesh_n = n;
	vec3 gu;
	vec3 gv;
	float z0 = 1.0;
	float curve = 0.0;
	float depth = depth_m;
	vec2 fold = vec2(0.0);
	mat3 to_view = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX);
#ifdef RELIEF_EDGE
	gu = to_view * grad_u.xyz;
	gv = to_view * grad_v.xyz;
	n = normalize(cross(gv, gu)) * sign(grad_v.w);
	bool on_side = abs(grad_v.w) > 1.5;
	mesh_n = n;
#else
	relief_gradients(VERTEX, UV, n, gu, gv);
	bool on_side = false;
#endif
	vec3 u_dir = normalize(gu + n * 1e-9);
	vec3 v_dir = normalize(gv + n * 1e-9);
	float pixel_rad = 0.5 * abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y;  // negative under Vulkan
	float away = length(VERTEX);
	vec3 towards = normalize(n * dot(VIEW, n) - VIEW);
#ifdef RELIEF_SHELL
	{
		// curvature of the mesh along the ray, from its smooth normals
		vec3 px = dFdx(VERTEX);
		vec3 py = dFdy(VERTEX);
		vec3 a = cross(py, n);
		vec3 b = cross(n, px);
		float det = dot(px, a);
		vec3 bend = dFdx(NORMAL) * dot(towards, a) + dFdy(NORMAL) * dot(towards, b);
		curve = max(dot(bend, towards) / (abs(det) > 1e-20 ? det : 1e-20), 0.0);
	}
#endif
	float slant = length(VIEW - n * dot(VIEW, n));
	float shown = relief_pixels(depth, max(slant, on_side ? 0.5 : 0.0), away, pixel_rad);
	float fade = relief_on ? smoothstep(3.0, 6.0, shown) : 0.0;
	if (truth_steps > 0) {
		fade = step(3.0, shown) * fade;
	}
	float s = 0.0;
	float to_corner = 1e3;  // metres from the point found to the free side beside it
	vec3 corner_out = n;
	float under = 0.0;  // metres from the point found to the mesh, along mesh_n
	float z = 1.0;
	float cover = 1.0;
	int reads = 0;
	vec2 uv = UV;
	vec2 height_size = vec2(textureSize(height_map, 0));
	float lod = relief_lod(height_size, dx, dy, 0.25);
	ReliefBox box;
	box.box = atlas_box;
	box.wrap = atlas_wrap;
	box.inset = vec2(0.5 * exp2(lod)) / height_size;
	bool cut = false;
#ifdef RELIEF_EDGE
	if (on_side) {
		// the uv of a side do not move with depth: use the density of the outer face
		float texels = length(gu) * height_size.x * away / pixel_rad;
		lod = max(floor(log2(max(texels, 1e-6)) + 0.75), 0.0);
		vec3 inward = -normalize(face_n - n * dot(face_n, n));
		fold = vec2(dot(inward, gu), dot(inward, gv)) * grad_u.w;
		depth = max(depth * fade, 0.002);
		z0 = 1.0 - grad_u.w / depth;
		dx = vec2(dot(dFdx(VERTEX), gu), dot(dFdx(VERTEX), gv)) + dFdx(fold);
		dy = vec2(dot(dFdy(VERTEX), gu), dot(dFdy(VERTEX), gv)) + dFdy(fold);
		cut = fade > 0.0;
		if (z0 <= 0.0) {
			cut = false;  // plain thickness of the slab, under the relief
			z = 0.5;
		}
	}
#endif
	float sun_part = 0.0;
	if (fade > 0.0 && !(on_side && !cut) && !IN_SHADOW_PASS) {
		if (!on_side) {
			depth *= fade;
		}
		ReliefRay ray = relief_ray(UV, VIEW, n, gu, gv, z0, curve, depth);
#ifdef RELIEF_EDGE
		vec4 rate;
		vec3 next_n = n;
		{
			// the sides are planes across the face: their distance changes at a constant rate,
			// found on the mesh and turned into metres along the ray
			vec3 px = dFdx(VERTEX);
			vec3 py = dFdy(VERTEX);
			vec3 m = on_side ? face_n : n;
			vec3 a = cross(py, m);
			vec3 b = cross(m, px);
			float inv = 1.0 / dot(px, a);
			vec4 ex = dFdx(edge_m) * inv;
			vec4 ey = dFdy(edge_m) * inv;
			rate = -(ex * dot(VIEW, a) + ey * dot(VIEW, b));
			if (on_side) {
				// the plane of the side itself is not seen by the derivatives
				rate += step(edge_m, vec4(1e-3)) * dot(VIEW, face_n);
			}
			relief_ray_edges(ray, edge_m, rate, worn_m, depth);
			if (corner_wrap && !on_side) {
				vec4 near = min(edge_m, edge_m + rate * ray.len);
				// only the sides that U crosses
				near += step(abs(ex * dot(a, u_dir) + ey * dot(b, u_dir)), vec4(0.7)) * 1e3;
				vec4 pick = near.x <= min(near.y, min(near.z, near.w)) ? vec4(1.0, 0.0, 0.0, 0.0)
						: (near.y <= min(near.z, near.w) ? vec4(0.0, 1.0, 0.0, 0.0)
						: (near.z <= near.w ? vec4(0.0, 0.0, 1.0, 0.0) : vec4(0.0, 0.0, 0.0, 1.0)));
				if (dot(pick, near) < depth) {
					vec3 inward = normalize(a * dot(pick, ex) + b * dot(pick, ey));
					relief_ray_corner(ray, dot(pick, edge_m), dot(pick, rate), vec2(dot(inward, gu), dot(inward, gv)));
					next_n = -inward;
				}
			}
		}
#endif
		int steps = truth_steps > 0 ? truth_steps : relief_steps(ray, stride_m, steps_low, steps_high);
		ReliefHit hit = relief_march(height_map, ray, box, lod, steps, cone_max);
		reads = hit.reads;
		s = hit.s;
		z = hit.z;
		under = depth * (1.0 - relief_ray_height(ray, s));
		uv = relief_hit_uv(ray, s);
#ifdef RELIEF_EDGE
		if (ray.corner) {
			to_corner = max(ray.corner_edge + ray.corner_rate * s, 0.0);
			corner_out = next_n;
		}
		if (hit.beyond) {
			corner_out = n;
			uv = relief_corner_uv(ray, s);
			float across = dot(u_dir, -next_n);
			u_dir += (n + next_n) * across;
			across = dot(v_dir, -next_n);
			v_dir += (n + next_n) * across;
			n = next_n;
			mesh_n = next_n;
			float swap = to_corner;
			to_corner = max(under, 0.0);
			under = swap;
		}
#endif
		if (!hit.hit) {
			// clearance in pixels: the outline gets the soft edge that MSAA cannot give it
			cover = clamp(1.0 - relief_pixels(hit.gap * depth, max(ray.side, 0.3), away, pixel_rad), 0.0, 1.0);
		}
		if (curve > 0.0) {
			// the surface turns under the ray: so do its axes
			float turn = curve * ray.side * s;
			n = normalize(n + towards * turn);
			u_dir = normalize(u_dir - n * dot(u_dir, n));
			v_dir = normalize(v_dir - n * dot(v_dir, n));
		}
	}
	vec3 found = VERTEX - VIEW * s;
	vec2 look = uv;
	bool side_face = on_side && s <= 0.0;
	if (side_face) {
		look += fold;
	}
#ifdef RELIEF_ATLAS
	look = relief_box_uv(look, box);
#endif
	vec4 nr = textureGrad(normal_map, look, dx, dy);
	vec3 bump = nr.xyz * 2.0 - 1.0;
	vec3 normal = normalize(u_dir * bump.x - v_dir * bump.y + n * max(bump.z, 0.05));
	ALBEDO = textureGrad(colour_map, look, dx, dy).rgb;
	vec4 hor_a;
	vec4 hor_b;
	relief_horizon(horizon_a, horizon_b, look, dx, dy, hor_a, hor_b);
	if (side_face) {
		normal = normalize(face_n * 1.3 + u_dir * bump.x - v_dir * bump.y);
		hor_a *= 0.4;
		hor_b *= 0.4;
		n = face_n;
	}
#ifdef RELIEF_EDGE
	// worn edges lean the normal towards the face around the corner
	normal = normalize(normal + corner_out * (0.8 * max(1.0 - to_corner / max(worn_m, 1e-4), 0.0)));
#endif
	NORMAL = normal;
	ROUGHNESS = nr.a;
	SPECULAR = 0.35;
	vec3 sun_view = normalize((VIEW_MATRIX * vec4(sun_dir, 0.0)).xyz);
	// beside a corner the joints are open on one side: more sky, and the sun comes in from there
	float open_side = 1.0 - smoothstep(0.0, depth_m * 1.5, to_corner);
	AO = mix(relief_sky(hor_a, hor_b), 1.0, 0.5 * open_side);
	own_sun = 1.0;
	vec3 sun_ts = relief_to_texture(sun_view, u_dir, v_dir, n);
	if (shadow_mode == 0) {
		relief_scale(hor_a, hor_b, 1.0 - open_side * step(0.0, dot(sun_view, corner_out)));
		own_sun = relief_sun(hor_a, hor_b, sun_ts, RELIEF_SOFT);
	} else if (shadow_mode < 3 && sun_ts.z > 0.02) {
		vec2 light_uv = vec2(dot(sun_view, gu), dot(sun_view, gv)) * depth_m / sun_ts.z;
		own_sun = relief_sun_march(height_map, uv, min(z, textureLod(height_map, uv, lod).r + 0.01), light_uv, box, lod, shadow_mode == 1 ? 8 : 128, 8.0);
	}
	if (bend_shadows) {
		// where the sunbeam that reaches this point crosses the mesh: the shadows of other things
		// follow the relief and the mesh does not shade its own hollows
		LIGHT_VERTEX = found + sun_view * ((under + 0.01) / max(dot(sun_view, mesh_n), 0.15));
	}
#if defined(RELIEF_EDGE) || defined(RELIEF_SHELL)
	ALPHA = IN_SHADOW_PASS ? 1.0 : cover;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.0;
#endif
	if (view_mode > 0) {
		ALBEDO = vec3(0.0);
		SPECULAR = 0.0;
		ROUGHNESS = 1.0;
		float shown_value = view_mode == 1 ? float(reads) / 64.0 : (view_mode == 2 ? s : fade);
		EMISSION = vec3(shown_value, 1.0, 0.0);
	}
}

void light() {
	float facing = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float shade = ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		shade = min(shade, own_sun);
	}
	if (view_mode == 0) {
		DIFFUSE_LIGHT += LIGHT_COLOR * (facing * shade / PI);
		vec3 half_dir = normalize(VIEW + LIGHT);
		float power = mix(90.0, 4.0, ROUGHNESS);
		SPECULAR_LIGHT += LIGHT_COLOR * (pow(clamp(dot(NORMAL, half_dir), 0.0, 1.0), power) * (1.0 - ROUGHNESS) * 0.25 * facing * shade / PI);
	}
}
