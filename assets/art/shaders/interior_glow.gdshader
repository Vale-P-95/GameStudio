// What glows by itself in the interiors: coals, candle flames, lantern glass.
// UV2.x says which: 1 = coal, 2 = candle flame (UV2.y = height along the flame), anything else = glass.
shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 crust_color : source_color = vec3(0.13, 0.07, 0.06);
uniform vec3 heart_color : source_color = vec3(1.0, 0.33, 0.05);
uniform float coal_energy : hint_range(0.0, 8.0) = 1.9;
uniform float flame_energy : hint_range(0.0, 8.0) = 1.9;
uniform float glass_energy : hint_range(0.0, 8.0) = 1.25;
instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);
instance uniform float fire_level = 1.0;

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (abs(UV2.x - 2.0) < 0.25) {
		// Every wick has its own draught: slow lean plus a quick shiver, stronger at the tip.
		float own = dot(floor(place.xz * 9.0), vec2(3.7, 7.9));
		float lean = sin(TIME * 1.7 + own) * 0.5 + sin(TIME * 4.3 + own * 1.7) * 0.3 + sin(TIME * 11.0 + own * 2.3) * 0.12;
		float tip = UV2.y * UV2.y;
		VERTEX.x += lean * 0.010 * tip;
		VERTEX.z += cos(TIME * 2.3 + own * 1.3) * 0.006 * tip;
		VERTEX.y += (sin(TIME * 5.1 + own) * 0.5 + sin(TIME * 13.0 + own * 0.7) * 0.25) * 0.007 * tip;
	}
}

void fragment() {
	vec3 col = COLOR.rgb * glass_energy;
	if (abs(UV2.x - 1.0) < 0.25) {
		// Coals breathe: heat runs through the cracks and the crust greys where it has cooled.
		vec2 p = place.xz * 2.6 + place.y * 1.3;
		float slow = texture(flow_noise, p * 0.35 + vec2(TIME * 0.017, -TIME * 0.011)).r;
		float crack = texture(flow_noise, p * 1.7 + 0.31).g;
		float breath = smoothstep(0.30, 0.72, slow + (fire_level - 1.0) * 0.5);
		float heat = clamp(breath * (0.45 + 0.9 * crack), 0.0, 1.0);
		vec3 hot = mix(COLOR.rgb * vec3(0.9, 0.35, 0.22), heart_color, heat);
		col = mix(crust_color * 0.6, hot * coal_energy, smoothstep(0.18, 0.70, heat)) + COLOR.rgb * 0.10;
	} else if (abs(UV2.x - 2.0) < 0.25) {
		col = COLOR.rgb * flame_energy;
	}
	ALBEDO = col;
}
