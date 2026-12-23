// The sea of clouds under the Eight Vales (src/levels/dressing/cloud_sea.gd): a wide swelling
// sheet with painted billows, lit from the sun side and soft where it meets the mountains.
shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled, unshaded, shadows_disabled, fog_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
uniform vec3 light_color : source_color = vec3(1.0, 0.985, 0.96);
uniform vec3 shade_color : source_color = vec3(0.62, 0.74, 0.90);
uniform vec3 far_color : source_color = vec3(0.80, 0.88, 0.96);
uniform vec2 sun_way = vec2(0.6, 0.6);
uniform float swell = 20.0;
uniform float drift = 0.9;
uniform float soft_distance = 26.0;
uniform float reach = 2400.0;

varying vec3 v_world;

float billow(vec2 p) {
	vec2 at = p + vec2(TIME * drift, TIME * drift * 0.4);
	float big = textureLod(flow_noise, at * 0.00055, 0.0).r;
	float mid = textureLod(flow_noise, at * 0.0019 + big * 0.12, 0.0).r;
	float low = textureLod(flow_noise, at * 0.0061 - mid * 0.08, 0.0).r;
	return big * 0.52 + mid * 0.32 + low * 0.16;
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float lift = billow(v_world.xz) - 0.5;
	VERTEX.y += lift * swell * 2.0;
	v_world.y += lift * swell * 2.0;
}

void fragment() {
	float here = billow(v_world.xz);
	vec2 way = normalize(sun_way);
	float toward = billow(v_world.xz + way * 34.0);
	float wide = billow(v_world.xz + way * 120.0);
	float small = texture(flow_noise, v_world.xz * 0.019 + here * 0.5 + TIME * 0.0016).r;
	float lit = clamp(0.62 + (here - toward) * 4.2 + (here - wide) * 1.7 + (small - 0.5) * 0.30, 0.0, 1.0);
	// Three painted tones with soft edges.
	lit = mix(lit, smoothstep(0.25, 0.40, lit) * 0.45 + smoothstep(0.58, 0.72, lit) * 0.55, 0.45);
	float away = length(v_world.xz - (INV_VIEW_MATRIX[3]).xz);
	vec3 col = mix(shade_color, light_color, lit);
	col = mix(col, far_color, smoothstep(500.0, reach, away) * 0.65);
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float soft = clamp((VERTEX.z - behind.z / behind.w) / soft_distance + (small - 0.5) * 0.35, 0.0, 1.0);
	float edge = smoothstep(reach, reach * 0.86, length(v_world.xz));
	ALBEDO = col;
	ALPHA = soft * soft * (3.0 - 2.0 * soft) * edge;
}
