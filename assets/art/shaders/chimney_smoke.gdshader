// Painted smoke billow for ChimneySmoke (src/vfx/chimney_smoke.gd). One camera-facing card per
// puff, shaped as a cluster of rounded lobes with their own normal, so sun, lamps and ambient
// light it like a volume. The lobes turn and drift apart with age while noise eats into the
// puff, and the whole column leans and curls with the shared wind.
// Cost per fragment: two noise reads, one depth read, four lobes.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled;

#include "res://assets/art/shaders/wind.gdshaderinc"

uniform sampler2D flow_noise : filter_linear, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 lit_color : source_color = vec3(0.79, 0.73, 0.67);
uniform vec3 cool_color : source_color = vec3(0.62, 0.66, 0.72);
uniform float density : hint_range(0.0, 1.0) = 0.75;
// Seconds a puff lives; must match the particle lifetime.
uniform float life_time = 7.0;
// Sideways speed per unit of wind strength (m/s).
uniform float wind_carry = 0.24;

group_uniforms ramp;
uniform vec3 shadow_tint : source_color = vec3(0.56, 0.56, 0.72);
uniform vec3 light_tint : source_color = vec3(1.1, 1.03, 0.92);
// Glow of the hearth on the puffs that have just left the flue.
uniform vec3 mouth_glow : source_color = vec3(0.5, 0.24, 0.1);
// Share of its own colour a puff keeps in the dark, so it still reads against the night sky.
uniform float night_lift : hint_range(0.0, 0.3) = 0.1;

varying flat float v_life;
varying flat float v_seed;

void vertex() {
	v_life = INSTANCE_CUSTOM.y;
	v_seed = fract(float(INSTANCE_ID) * 0.6180339);
	float age = v_life * life_time;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 centre = MODEL_MATRIX[3].xyz;
	vec3 downwind = vec3(wind_field.x, 0.0, wind_field.y);
	vec3 across = vec3(-wind_field.y, 0.0, wind_field.x);
	// The higher a puff is, the more the wind has had hold of it.
	float carried = wind_field.z * wind_carry * age * smoothstep(0.0, 3.5, age);
	carried *= 1.0 + 0.35 * wind_field.w;
	// A slow corkscrew shared by neighbouring puffs, so the column snakes instead of scattering.
	float curl = age * 1.5 - TIME * 0.9;
	centre += downwind * carried;
	centre += (across * sin(curl) + downwind * cos(curl * 0.7) * 0.5) * 0.34 * v_life;
	mat4 facing = mat4(INV_VIEW_MATRIX[0] * size, INV_VIEW_MATRIX[1] * size, INV_VIEW_MATRIX[2], vec4(centre, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * facing;
}

void fragment() {
	vec2 p = (UV - 0.5) * vec2(2.0, -2.0);
	float n = texture(flow_noise, UV * 0.42 + vec2(v_seed * 3.7, v_seed * 1.9 + TIME * 0.045)).r;
	// A second, finer read of the same noise frays the lobes into wisps.
	float fine = texture(flow_noise, UV * 1.35 + vec2(v_seed * 5.3 - TIME * 0.06, v_seed * 2.7 + TIME * 0.11)).r;
	float n_side = (n - 0.5) * 0.7 + (fine - 0.5) * 0.65;
	// Warping the card curls the rim of the lobes.
	vec2 q = p + vec2(n_side, -n_side) * (0.3 + 0.3 * v_life);
	float turn = v_seed * 6.283 + v_life * (v_seed > 0.5 ? 2.6 : -2.6);
	vec2 arm = vec2(cos(turn), sin(turn));
	float part = 0.26 + 0.2 * v_life;
	vec2 centres[4] = {
		arm * part, -arm * part * 0.95,
		vec2(-arm.y, arm.x) * part * 0.85, vec2(arm.y, -arm.x) * part * 0.7
	};
	float radii[4] = { 0.52 - 0.1 * v_life, 0.46 - 0.08 * v_life, 0.42 - 0.08 * v_life, 0.36 };
	float height = 0.0;
	float weight = 0.0;
	vec3 normal = vec3(0.0);
	float cover = -1.0;
	for (int i = 0; i < 4; i++) {
		vec2 d = (q - centres[i]) / radii[i];
		float inside = 1.0 - dot(d, d);
		cover = max(cover, inside);
		if (inside > 0.0) {
			float z = sqrt(inside);
			float h = z * radii[i];
			float w = h * h * h * h + 1e-5;
			normal += vec3(d, z + 0.12) * w;
			weight += w;
			height = max(height, h);
		}
	}
	// Old smoke tears: the noise eats holes from the thin parts first.
	float tear = smoothstep(0.25, 0.95, v_life);
	float shape = smoothstep(0.0, 0.55 + 0.3 * v_life, cover + n_side * (1.0 + 1.3 * tear) - tear * 0.3);
	float alpha = shape * density * smoothstep(0.0, 0.07, v_life) * smoothstep(1.0, 0.4, v_life);
	// Nothing may reach the edge of the card.
	alpha *= 1.0 - smoothstep(0.82, 1.0, max(abs(p.x), abs(p.y)));
	if (alpha < 0.008) {
		discard;
	}
	vec3 billow = weight > 0.0 ? normalize(normal / weight) : vec3(0.0, 0.0, 1.0);
	billow = normalize(billow + vec3(n_side, n_side, 0.0) * 0.55);
	// The card faces the camera, so its plane is the view plane.
	NORMAL = billow;

	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	alpha *= clamp((VERTEX.z - behind.z / behind.w) / 0.25, 0.0, 1.0);

	vec3 paint = mix(lit_color, cool_color, smoothstep(0.0, 0.55, v_life));
	// Painted form shading that holds even where only ambient light reaches.
	paint *= mix(0.62, 1.12, clamp(billow.y * 0.6 + 0.45 + height * 0.15, 0.0, 1.0));
	ALBEDO = paint;
	ALPHA = alpha;
	ROUGHNESS = 1.0;
	EMISSION = paint * night_lift + mouth_glow * (1.0 - smoothstep(0.02, 0.2, v_life)) * clamp(0.5 - billow.y, 0.0, 1.0) * 0.25;
}

void light() {
	float facing = dot(NORMAL, LIGHT) * 0.5 + 0.5;
	float t = smoothstep(0.42, 0.72, facing);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	// A light behind the smoke shines through its thin rim.
	float through = pow(clamp(dot(-LIGHT, VIEW), 0.0, 1.0), 4.0) * (1.0 - clamp(NORMAL.z, 0.0, 1.0));
	DIFFUSE_LIGHT += LIGHT_COLOR * (mix(shadow_tint * 0.45, light_tint, t) + light_tint * through) * reach * (1.0 / PI);
}
