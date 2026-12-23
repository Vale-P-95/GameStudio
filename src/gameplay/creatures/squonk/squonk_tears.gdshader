// Tears on the cheeks: a clear film with a bright rim, and beads that gather and run down.
// UV.y goes from 1 at the lid to 0.2 at the jaw, UV.x across the stream.
shader_type spatial;
render_mode blend_mix, depth_draw_never, specular_schlick_ggx, shadows_disabled;

#include "squonk_melt.gdshaderinc"

// 0 dry cheeks, 1 a flood.
uniform float flow : hint_range(0.0, 1.0) = 0.6;
uniform float speed = 0.33;

float bead(vec2 at, float seed, float pace) {
	float along = at.y * 3.1 + TIME * pace + seed;
	float cell = floor(along);
	float pick = fract(sin(cell * 91.7 + seed * 13.1) * 4375.5);
	// Head of the drop low in the cell, a tail that thins behind it.
	float y = fract(along);
	float head = smoothstep(0.06, 0.2, y) * (1.0 - smoothstep(0.22, 0.85, y));
	float width = mix(0.16, 0.34, pick) * (0.45 + 0.55 * (1.0 - y));
	float across = 1.0 - smoothstep(width * 0.55, width, abs(at.x - mix(0.32, 0.68, pick)));
	return head * across * step(pick, flow * 1.15);
}

void vertex() {
	VERTEX = melt_vertex(VERTEX, NORMAL, melt_run(VERTEX), TIME);
}

void fragment() {
	float drops = max(bead(UV, 0.0, speed), bead(UV, 5.3, speed * 1.45));
	float sides = 1.0 - pow(abs(UV.x * 2.0 - 1.0), 3.0);
	float ends = smoothstep(0.2, 0.3, UV.y);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float film = (0.1 + 0.16 * flow) * sides;
	NORMAL = normalize(NORMAL + vec3(dFdx(drops), dFdy(drops), 0.0) * 1.4);
	ALBEDO = mix(vec3(0.62, 0.74, 0.8), vec3(0.93, 0.97, 1.0), drops);
	ALPHA = clamp(film + drops * 0.5 + rim * 0.35 * sides, 0.0, 0.85) * ends * (1.0 - smoothstep(0.3, 0.6, melt));
	ROUGHNESS = 0.03;
	SPECULAR = 0.8;
}
