// PROTOTYPE - NOT FOR PRODUCTION
// Height of the lake at a place, for what floats on it: the same three waves as WaterWaves
// (src/levels/atmosphere/water_waves.gd) and storybook_water.gdshader. Needs wind.gdshaderinc.
global uniform float water_time;

float lake_wave(vec2 p, float angle, float length_m, float amp) {
	vec2 base = normalize(wind_field.xy + vec2(0.0001));
	vec2 d = vec2(base.x * cos(angle) - base.y * sin(angle), base.x * sin(angle) + base.y * cos(angle));
	float k = 6.2831853 / length_m;
	return amp * wind_field.z * sin(k * dot(d, p) - sqrt(9.81 * k) * water_time);
}

float lake_height(vec2 p) {
	return lake_wave(p, 0.0, 22.0, 0.05) + lake_wave(p, 0.9, 14.0, 0.035) + lake_wave(p, -1.2, 8.0, 0.015);
}
