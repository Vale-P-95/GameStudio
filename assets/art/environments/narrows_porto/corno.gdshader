shader_type spatial;
// Horn pane of a ship lantern: thin plates of horn, brighter where the flame stands behind them.
// UV: the pane, 0 to 1 across and from the bottom up.

uniform vec3 horn : source_color = vec3(0.62, 0.45, 0.24);
uniform vec3 glow : source_color = vec3(1.0, 0.56, 0.2);
// How much of the flame is on: set by FinishedCorner.
uniform float lit : hint_range(0.0, 1.5) = 0.0;
uniform float strength = 3.4;

void fragment() {
	vec2 from_flame = (vec2(UV.x, 1.0 - UV.y) - vec2(0.5, 0.36)) * vec2(1.5, 1.1);
	float near = exp(-dot(from_flame, from_flame) * 7.0);
	// Horn is not even: darker streaks along the plate.
	float grain = 0.88 + 0.12 * sin(UV.x * 37.0 + sin(UV.y * 9.0) * 1.7);
	ALBEDO = horn * grain;
	ROUGHNESS = 0.42;
	EMISSION = glow * grain * (0.12 + near) * lit * strength;
}
