// Painted light shaft between the trunks (Cedar Deep concept: golden rays, rest in shade).
// An open cone drawn additively: bright in the middle of its silhouette, fading at the
// edges, the top and the bottom, and close to the camera. Replaces volumetric fog.
shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform vec3 shaft_color : source_color = vec3(0.91, 0.77, 0.41);
uniform float intensity : hint_range(0.0, 2.0) = 0.16;
uniform float edge_softness : hint_range(0.1, 8.0) = 3.5;
uniform float near_fade = 8.0;
uniform float flicker_speed = 0.15;
uniform sampler2D shaft_noise : filter_linear_mipmap, repeat_enable;

void fragment() {
	// Seen almost along its axis, as when looking toward the sun, no side of a cone faces the eye:
	// measured against the most it can face, its middle stays as bright as from the side.
	vec3 axis = normalize((VIEW_MATRIX * vec4(MODEL_MATRIX[1].xyz, 0.0)).xyz);
	float most = max(length(cross(axis, normalize(VIEW))), 0.12);
	float facing = min(abs(dot(normalize(NORMAL), normalize(VIEW))) / most, 1.0);
	float core = pow(facing, edge_softness);
	// UV.y runs from the top of the cone (0) to the ground (1). The top goes out slowly: against the
	// open sky a sharp end looks like a comet.
	float along = smoothstep(0.0, 0.6, UV.y) * smoothstep(1.0, 0.7, UV.y);
	vec2 seed = MODEL_MATRIX[3].xz * 0.021;
	float streaks = texture(shaft_noise, vec2(UV.x * 3.0 + seed.x, TIME * flicker_speed + seed.y)).r;
	float fade = smoothstep(near_fade, near_fade * 3.0, -VERTEX.z);
	ALBEDO = shaft_color * intensity * core * along * (0.6 + streaks * 0.6) * fade;
}
