// Smoke and dust lit by every light from its true side, for SixWaySmoke
// (src/vfx/six_way_smoke.gd). Two stacks of 64 moments of a puff hold how much light crosses
// the smoke from the right, above, the front (sheet_a, with the opacity) and from the left,
// below, behind (sheet_b); light() weighs the six by the direction of each lamp. The same
// technique as the "six-way lighting" of Unity and Unreal.
// Cost per fragment: one depth read and two reads of a 3D texture, each blending two moments
// by itself (in flat sheets they would be four); one read only where the card is empty.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

// Light values, not colours: no source_color. Made by tools/vfx/make_six_way_smoke.py.
uniform sampler3D sheet_a : filter_linear_mipmap, repeat_disable;
uniform sampler3D sheet_b : filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 lit_color : source_color = vec3(0.79, 0.73, 0.67);
uniform vec3 cool_color : source_color = vec3(0.62, 0.66, 0.72);
uniform float density : hint_range(0.0, 1.0) = 0.66;
// Seconds a puff lives; must match the particle lifetime.
uniform float life_time = 7.0;
// First and last moment shown, 0 to 1: dust starts already open.
uniform vec2 moments = vec2(0.0, 1.0);
// Share of the life in which a puff appears, and the one from which it fades.
uniform vec2 fades = vec2(0.07, 0.4);
// Turns a puff makes about the eye while it lives.
uniform float roll = 0.12;

group_uniforms motion;
// Sideways speed per unit of wind strength (m/s).
uniform float wind_carry = 0.24;
// Width of the slow corkscrew of a column (m).
uniform float curl = 0.34;
// Metres over which a puff fades where it meets something solid.
uniform float soft_distance = 0.25;
// Metres from the camera under which a puff fades out; 0 never fades.
uniform float near_fade = 0.0;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.56, 0.56, 0.72);
uniform vec3 light_tint : source_color = vec3(1.1, 1.03, 0.92);
// Light let through that counts as full shade and as full light: close together they paint
// two flat tones, far apart a soft volume.
uniform vec2 tones = vec2(0.18, 0.7);
// Colour and strength of the light that comes through the smoke from behind.
uniform vec3 through_tint : source_color = vec3(1.0, 0.86, 0.68);
uniform float through : hint_range(0.0, 4.0) = 1.4;
// Glow of the hearth from below, on the puffs that have just left the flue.
uniform vec3 mouth_glow : source_color = vec3(0.5, 0.24, 0.1);
uniform float mouth_reach : hint_range(0.0, 1.0) = 0.2;
// Share of its own colour a puff keeps in the dark, so it still reads against the night sky.
uniform float night_lift : hint_range(0.0, 0.3) = 0.1;

varying flat float v_life;
varying flat float v_moment;
varying flat float v_fade;
// How the puff is turned on its card: rows of a rotation, half of the times mirrored.
varying flat vec4 v_turn;
varying vec2 v_at;
// Light let through from right, above, front and from left, below, behind.
varying vec3 v_plus;
varying vec3 v_minus;

// What reaches the eye from a light in direction `to_light` of the puff. The squares of the
// parts of a unit vector sum to one, so no direction is brighter by itself.
float let_through(vec3 to_light, vec3 plus, vec3 minus) {
	vec3 share = to_light * to_light;
	return dot(share, mix(minus, plus, step(0.0, to_light)));
}

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	float seed = fract(float(INSTANCE_ID) * 0.6180339);
	float age = v_life * life_time;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 centre = MODEL_MATRIX[3].xyz;
	vec3 downwind = vec3(wind_field.x, 0.0, wind_field.y);
	vec3 across = vec3(-wind_field.y, 0.0, wind_field.x);
	// The higher a puff is, the more the wind has had hold of it.
	float carried = wind_field.z * wind_carry * age * smoothstep(0.0, 3.5, age);
	carried *= 1.0 + 0.35 * wind_field.w;
	// A slow corkscrew shared by neighbouring puffs, so the column snakes instead of scattering.
	float snake = age * 1.5 - TIME * 0.9;
	centre += downwind * carried;
	centre += (across * sin(snake) + downwind * cos(snake * 0.7) * 0.5) * curl * v_life;
	mat4 facing = mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2], vec4(centre, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * facing;

	float side = fract(seed * 7.0) > 0.5 ? 1.0 : -1.0;
	float angle = 6.283 * (fract(seed * 3.7) + roll * v_life * side);
	v_turn = vec4(cos(angle) * side, sin(angle) * side, -sin(angle), cos(angle));
	vec2 card = UV * vec2(2.0, -2.0) + vec2(-1.0, 1.0);
	v_at = vec2(dot(v_turn.xy, card), dot(v_turn.zw, card)) * vec2(0.5, -0.5) + 0.5;
	// Slices are sampled at their middle.
	float slices = float(textureSize(sheet_a, 0).z);
	v_moment = (mix(moments.x, moments.y, v_life) * (slices - 1.0) + 0.5) / slices;
	v_fade = density * smoothstep(0.0, fades.x, v_life) * smoothstep(1.0, fades.y, v_life);
	v_fade *= near_fade > 0.0 ? smoothstep(near_fade, near_fade * 3.0, -(VIEW_MATRIX * vec4(centre, 1.0)).z) : 1.0;
}

void fragment() {
	vec3 spot = vec3(v_at, v_moment);
	vec4 plus = texture(sheet_a, spot);
	float alpha = plus.a * v_fade;
	if (alpha < 0.008) {
		discard;
	}
	v_plus = plus.rgb;
	v_minus = texture(sheet_b, spot).rgb;

	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	alpha *= clamp((VERTEX.z - behind.z / behind.w) / soft_distance, 0.0, 1.0);

	// Sky and ground, as two soft lamps above and below: `up` is the up of the world on the card.
	vec3 up = VIEW_MATRIX[1].xyz;
	up = vec3(dot(v_turn.xy, up.xy), dot(v_turn.zw, up.xy), up.z);
	float sky = let_through(up, v_plus, v_minus);
	float ground = let_through(-up, v_plus, v_minus);
	vec3 paint = mix(lit_color, cool_color, smoothstep(0.0, 0.55, v_life));
	ALBEDO = paint;
	ALPHA = alpha;
	ROUGHNESS = 1.0;
	// Ambient light has no direction of its own here, so the smoke shades it.
	AO = clamp(0.4 + 0.65 * sky + 0.1 * ground, 0.0, 1.0);
	float mouth = 1.0 - smoothstep(mouth_reach * 0.1, mouth_reach + 0.001, v_life);
	EMISSION = paint * night_lift * (0.5 + sky) + mouth_glow * mouth * ground * ground * 0.25;
}

void light() {
	vec3 to_light = vec3(dot(v_turn.xy, LIGHT.xy), dot(v_turn.zw, LIGHT.xy), LIGHT.z);
	float crossed = let_through(to_light, v_plus, v_minus);
	float t = smoothstep(tones.x, tones.y, crossed);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// Smoke throws light forward: seen against a lamp, its thin parts burn.
	float against = clamp(dot(-LIGHT, VIEW), 0.0, 1.0);
	against *= against;
	// Young puffs stand in a thick column that is in its own way.
	float open = 0.4 + 0.6 * smoothstep(0.0, 0.5, v_life);
	vec3 glow = through_tint * (through * open * against * against * v_minus.z * v_minus.z);
	DIFFUSE_LIGHT += LIGHT_COLOR * (mix(shadow_tint * 0.45, light_tint, t) + glow) * reach * (1.0 / PI);
}
