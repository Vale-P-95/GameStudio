// Daylight falling through a window: a volume of lit air from the pane to the floor, measured along
// the sight. One box for every window (InteriorRoom._add_shaft); replaces volumetric fog.
// CUSTOM0 = place in the beam (across, over, along) in metres, seed; CUSTOM1 = direction across, half
// width; CUSTOM2 = direction over, half height; CUSTOM3 = direction of the fall, length. UV = share of
// `over` and `along` in the way into the room.
shader_type spatial;
render_mode blend_add, depth_draw_never, depth_test_disabled, cull_front, unshaded, shadows_disabled, fog_disabled;

uniform vec3 tint : source_color = vec3(1.0, 0.93, 0.80);
uniform float intensity : hint_range(0.0, 1.0) = 0.08;
uniform sampler2D wear_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;

instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);

const int STEPS = 8;
const float SPREAD = 0.3; // how much wider the beam is at the floor

varying vec3 inside;
varying vec3 eye;
varying flat vec4 extent; // half width, half height, length, seed
varying flat vec2 inward;

void vertex() {
	vec3 from = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - VERTEX;
	inside = CUSTOM0.xyz;
	eye = inside + vec3(dot(from, CUSTOM1.xyz), dot(from, CUSTOM2.xyz), dot(from, CUSTOM3.xyz));
	extent = vec4(CUSTOM1.w, CUSTOM2.w, CUSTOM3.w, CUSTOM0.w);
	inward = UV;
}

void fragment() {
	vec3 way = inside - eye;
	float leave = length(way);
	way /= leave;
	vec3 half_box = vec3(extent.xy * (1.0 + SPREAD), extent.z * 0.5);
	vec3 slope = 1.0 / (way + vec3(lessThan(abs(way), vec3(1e-4))) * 1e-4);
	vec3 near_side = (-(eye - vec3(0.0, 0.0, half_box.z)) * slope) - abs(slope) * half_box;
	float enter = max(max(max(near_side.x, near_side.y), near_side.z), 0.0);
	// What stands in the beam cuts it where it is, not where the box ends.
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	leave = min(leave, length(behind.xyz / behind.w));
	float path = max(leave - enter, 0.0);
	float lit = 0.0;
	float offset = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	for (int i = 0; i < STEPS && path > 0.0; i++) {
		vec3 at = eye + way * (enter + path * (float(i) + offset) / float(STEPS));
		float along = at.z / extent.z;
		vec2 off = abs(at.xy) / (extent.xy * (1.0 + SPREAD * along));
		vec2 edge = smoothstep(vec2(1.0), vec2(0.35), off);
		// Born softly at the glass, lost before the floor.
		float born = smoothstep(0.0, 0.30, dot(at.yz, inward));
		float streaks = textureLod(wear_noise, vec2(at.x * 0.8 + extent.w, at.y * 0.8 + TIME * 0.006), 1.0).r;
		lit += edge.x * edge.y * born * (1.0 - along) * (0.4 + streaks * 1.1);
	}
	// With the camera in the beam the air must not veil the room.
	float close = smoothstep(0.2, 1.2, leave) * mix(0.3, 1.0, smoothstep(0.0, 1.0, enter));
	ALBEDO = tint * day_tint * intensity * lit * path / float(STEPS) * close;
}
