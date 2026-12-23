// The snowy mountains around the Eight Vales, painted from above
// (design/levels/eight-vales/gen_mountains.py). Far air is laid by the shader itself: the
// ranges go pale and blue one behind the other, whatever the fog of the land is.
shader_type spatial;
render_mode diffuse_burley, specular_disabled, shadows_disabled;

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform float span = 5200.0;
uniform vec3 air_color : source_color = vec3(0.50, 0.72, 0.96);
// Follows the clock of the land: 1 by day, near 0 at night.
uniform float air_light = 1.0;
uniform float air_from = 120.0;
uniform float air_to = 3600.0;
uniform float air_most : hint_range(0.0, 1.0) = 0.70;

varying vec3 v_world;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = v_world.xz / span + 0.5;
	vec3 bump = texture(bumps, uv).xyz * 2.0 - 1.0;
	vec3 normal = normalize(vec3(bump.x, bump.z, bump.y));
	// The table is seen from above: on the walls a second drawing runs along the height.
	float side = v_world.x * 0.7 + v_world.z * 0.7;
	float streak = texture(grain, vec2(side * 0.010, v_world.y * 0.0045)).r;
	float detail = texture(grain, vec2(side * 0.043, v_world.y * 0.021)).r;
	float wall = smoothstep(0.80, 0.45, normal.y);
	vec3 col = texture(paint, uv).rgb;
	col *= 1.0 + wall * ((streak - 0.5) * 0.7 + (detail - 0.5) * 0.5);
	float air = smoothstep(air_from, air_to, length(VERTEX)) * air_most;
	// The mist of the valleys climbs the feet of the mountains.
	air = max(air, smoothstep(130.0, 20.0, v_world.y + (streak - 0.5) * 60.0) * 0.55 * smoothstep(300.0, 700.0, length(VERTEX)));
	ALBEDO = col * (1.0 - air);
	EMISSION = air_color * air * air_light;
	NORMAL = normalize((VIEW_MATRIX * vec4(normal, 0.0)).xyz);
	ROUGHNESS = 1.0;
}
