// What glows by itself in the interiors: coals, candle flames, lantern glass.
// UV2.x says which: 1 = coal, 2 = candle flame (UV2.y = height along the flame), 3 = lantern glass
// (UV2.y = height, shaded per pixel so distant simplified models keep the gradient), 4 = cap of a glowing mushroom, anything else = COLOR.
shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;

#include "res://assets/art/shaders/lens_fade.gdshaderinc"

uniform sampler2D flow_noise : filter_linear_mipmap, repeat_enable;
uniform vec3 crust_color : source_color = vec3(0.13, 0.07, 0.06);
uniform vec3 heart_color : source_color = vec3(1.0, 0.33, 0.05);
uniform float coal_energy : hint_range(0.0, 8.0) = 1.9;
uniform float flame_energy : hint_range(0.0, 8.0) = 1.9;
uniform vec3 glass_edge : source_color = vec3(0.62, 0.24, 0.05);
uniform vec3 glass_body : source_color = vec3(0.96, 0.58, 0.17);
uniform vec3 glass_heart : source_color = vec3(1.0, 0.93, 0.68);
uniform vec3 cap_deep : source_color = vec3(0.10, 0.42, 0.45);
uniform vec3 cap_edge : source_color = vec3(0.50, 0.92, 0.86);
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
	if (lens_dissolves(length(VERTEX), FRAGCOORD.xy)) {
		discard;
	}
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
	} else if (abs(UV2.x - 3.0) < 0.25) {
		// Bright heart where the wick burns, amber body, burnt orange against the iron.
		float h = UV2.y;
		vec3 body = mix(glass_edge, glass_body, smoothstep(0.0, 0.30, h) * (1.0 - smoothstep(0.62, 1.0, h)));
		float facing = clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0);
		float heart = exp(-pow((h - 0.42) / 0.20, 2.0)) * smoothstep(0.35, 0.95, facing);
		float tremble = 0.94 + 0.06 * sin(TIME * 6.3 + dot(floor(place.xz * 3.0), vec2(2.9, 5.3)));
		col = mix(body, glass_heart, heart) * glass_energy * tremble;
	} else if (abs(UV2.x - 4.0) < 0.25) {
		// Living light: the flesh is deep teal, the thin rim lets the glow through, the pulse is slow.
		vec3 n = normalize(NORMAL);
		float rim = pow(1.0 - clamp(abs(dot(n, VIEW)), 0.0, 1.0), 1.6);
		float up = (INV_VIEW_MATRIX * vec4(n, 0.0)).y;
		float mottle = texture(flow_noise, place.xz * 3.1 + place.y * 2.0).r;
		float pulse = 0.88 + 0.12 * sin(TIME * 0.9 + dot(floor(place.xz * 5.0), vec2(1.7, 3.1)));
		vec3 flesh = mix(cap_edge, cap_deep, smoothstep(-0.2, 0.9, up)) * (0.75 + 0.5 * mottle);
		col = mix(flesh, cap_edge * 1.25, rim) * pulse;
	}
	ALBEDO = col;
}
