// PROTOTYPE - NOT FOR PRODUCTION
// The ring: one fixed mesh of nested grids. A vertex is only an address: UV = cell of its grid,
// UV2 = (grid, 1 on the inner border). The place in the world is found here, so nothing moves on
// the processor and every vertex always falls on the same points of the world.
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "ground.gdshaderinc"
#include "ground_pixel.gdshaderinc"

uniform float finest = 0.015625;      // metres between vertices of grid 0
uniform float half_cells = 80.0;      // cells from the centre to the border of each grid
uniform float mip_bias = -0.35;

void vertex() {
	float grid = UV2.x;
	float s = finest * exp2(grid);
	// Each grid jumps by two of its cells. The inner border follows the grid inside it.
	float jump = UV2.y > 0.5 ? s : 2.0 * s;
	vec2 cell = floor(target / jump) * (jump / s) + UV;
	vec2 d = abs(cell * s - target) / s;
	float a = smoothstep(half_cells * 0.62, half_cells - 3.0, max(d.x, d.y));
	if (UV2.y > 0.5) {
		a = 0.0;
	}
	// Odd vertices slide onto the even ones: at the border the grid is the next one.
	vec2 odd = mod(cell, 2.0);
	vec2 xz = (cell - odd * a) * s;
	float foot = s * exp2(a + mip_bias);
	float strength = relief_strength(xz);
	v_lift = strength > 0.0 ? joined(two_levels(pick_ground(xz), xz, foot)) * strength : 0.0;
	v_world = vec3(xz.x, terrain_height(xz) + v_lift, xz.y);
	VERTEX = v_world;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	vec3 where;
	float reads;
	vec4 low;
	vec4 high;
	vec3 plain;
	paint(CAMERA_POSITION_WORLD, VIEW_MATRIX, ALBEDO, NORMAL, ROUGHNESS, AO, where, reads,
			low, high, plain);
	v_lo = low;
	v_hi = high;
	v_plain = plain;
	if (view_mode >= 4) {
		ALBEDO = vec3(0.0);
		AO = 0.0;
		EMISSION = view_mode == 6 ? vec3(reads / 20.0) : vec3(0.0, 0.0, 0.3);
	}
}

void light() {
	if (view_mode < 4) {
		float share = ATTENUATION;
		if (LIGHT_IS_DIRECTIONAL) {
			share = min(share, ground_sun(VIEW_MATRIX, LIGHT));
		}
		ground_light(NORMAL, LIGHT, VIEW, ROUGHNESS, share, LIGHT_COLOR, DIFFUSE_LIGHT,
				SPECULAR_LIGHT, SPECULAR_AMOUNT);
	}
}
