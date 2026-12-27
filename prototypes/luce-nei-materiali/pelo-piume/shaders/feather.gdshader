// PROTOTYPE - NOT FOR PRODUCTION
// Feathers: thin sheets of barbs that lie on each other. The light that comes through a wing is what
// is left after the vanes it met, so single edges glow, overlaps are deep and the shaft is dark.
// Stacked sheets of one paint obey one formula (Kubelka-Munk): two vanes are a sheet twice as thick,
// T(2) = T^2 / (1 - R^2), all the bounces between them included (checked in strumenti/verifica.py).
// CUSTOM0: vanes met towards a direction (strumenti/bake_coat.py ... sheets).
shader_type spatial;
render_mode cull_disabled;

#include "res://comune/light_path.gdshaderinc"

uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 shade_tint : source_color = vec3(0.66, 0.60, 0.68);
uniform float shade_turn : hint_range(0.0, 1.0) = 0.55;
uniform float roughness = 0.8;
// Scattering of one vane times its thickness.
uniform float vane = 0.55;
// Half width of the shaft at the root, as a share of the feather. 0 for models without a map.
uniform float shaft = 0.05;
// Barbs from root to tip.
uniform float barbs = 70.0;

global uniform vec4 sun_glint;

varying vec4 v_path;
varying vec3 v_paint;
varying vec3 v_colour;
varying float v_solid;
varying float v_thick;

void vertex() {
	vec3 slope = CUSTOM0.xyz * 2.0 - 1.0;
	v_path = vec4(
		MODELVIEW_NORMAL_MATRIX * (TANGENT * slope.x + normalize(BINORMAL) * slope.y + NORMAL * slope.z),
		CUSTOM0.w
	) * 24.0;
	v_colour = COLOR.rgb;
}

void fragment() {
	ALBEDO = v_colour * tint.rgb;
	ROUGHNESS = roughness;
	SPECULAR = 0.3;
	v_paint = ALBEDO;
	// The shaft is horn: it narrows to the tip and lets nothing through.
	float off = abs(UV.x - 0.5) * 2.0;
	float edge = max(fwidth(UV.x) * 2.0, 1e-4);
	float half_shaft = shaft * (1.0 - 0.75 * UV.y);
	v_solid = shaft > 0.0 ? 1.0 - smoothstep(half_shaft - edge, half_shaft + edge, off) : 0.0;
	// Barbs run out and towards the tip; from afar they melt into their mean.
	float run = (UV.y - off * 0.10) * barbs;
	float near = 1.0 - smoothstep(0.25, 0.7, fwidth(run));
	v_thick = 1.0 + (shaft > 0.0 ? 0.30 * near * sin(run * 6.2832) : 0.0);
	vec3 to_sun = normalize((VIEW_MATRIX * vec4(sun_glint.xyz, 0.0)).xyz);
	LIGHT_VERTEX = VERTEX + to_sun * 0.09 * smoothstep(0.0, -0.12, dot(NORMAL, to_sun));
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float sun = max(facing, 0.0) * ATTENUATION;
	vec3 tone = vec3(sun);
	if (LIGHT_IS_DIRECTIONAL) {
		vec3 floor_tone = shade_tint * mix(shade_turn, 1.0, facing * 0.5 + 0.5);
		tone = sqrt(tone * tone + floor_tone * floor_tone * (1.0 - sun * sun));
	}
	float met = max(path_depth(v_path, LIGHT), 1.0);
	vec3 through = sheet_transmittance(v_paint, vane * v_thick * met + 6.0 * v_solid);
	float behind = max(-facing, 0.0) * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR * (tone + per_albedo(through, v_paint) * behind) * (1.0 / PI);
	vec3 middle = normalize(LIGHT + VIEW);
	float shine = pow(max(dot(NORMAL, middle), 0.0), 24.0) * sun * (0.03 + 0.05 * v_solid);
	SPECULAR_LIGHT += LIGHT_COLOR * shine;
}
