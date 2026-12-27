// PROTOTYPE - NOT FOR PRODUCTION
// The plain ground around the ring: 1 m grid, as Terrain3D near the camera. Inside the ring it
// steps down out of sight; the border vertices stay, and the ring ends exactly on them.
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "ground.gdshaderinc"
#include "ground_pixel.gdshaderinc"

uniform vec4 ring_box = vec4(0.0);    // min xz, max xz, whole metres; empty = no ring

void vertex() {
	vec2 xz = VERTEX.xz;
	float y = terrain_height(xz);
	float inside = min(min(xz.x - ring_box.x, xz.y - ring_box.y), min(ring_box.z - xz.x, ring_box.w - xz.y));
	if (inside > 0.5) {
		y -= 3.0;
	}
	if (inside > 1.5) {
		y = 0.0 / 0.0;
	}
	v_lift = 0.0;
	v_world = vec3(xz.x, y, xz.y);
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
		EMISSION = v_world.y < terrain_height(v_world.xz) - 0.3 ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 0.3);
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
