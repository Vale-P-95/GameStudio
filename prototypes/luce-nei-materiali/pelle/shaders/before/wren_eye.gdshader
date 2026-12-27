// PROTOTYPE - NOT FOR PRODUCTION
// Eyes of Wren: the iris moves with the gaze under a wet shine, and the lid closes over the ball.
// Two eyes share the texture, side by side; the opening of each is the same shape mirrored.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/before/wren_surface.gdshaderinc"
#include "res://shaders/before/wren_light.gdshaderinc"

// Driven by WrenFace: offset of the iris in texture units, and 0 open to 1 closed.
uniform vec2 gaze = vec2(0.0);
uniform float blink : hint_range(0.0, 1.0) = 0.0;
uniform vec3 lid_colour : source_color = vec3(0.66, 0.47, 0.39);
uniform vec3 lash_colour : source_color = vec3(0.24, 0.14, 0.10);

const float TOP = 0.20;
const float BOTTOM = 0.74;

void fragment() {
	bool rim_spot = UV.y > 0.93;
	vec2 centre = vec2(UV.x < 0.5 ? 0.25 : 0.75, 0.52);
	// The iris and its painted catchlight slide; the white around them is smooth.
	float around = length((UV - centre) / vec2(0.15, 0.50));
	float follows = 1.0 - smoothstep(0.62, 1.0, around);
	vec3 colour = texture(base_tex, UV - gaze * follows).rgb * tint.rgb;
	float across = (UV.x - centre.x) / 0.14;
	float open_edge = TOP + 0.13 * across * across;
	float shut_edge = BOTTOM - 0.18 * across * across;
	float edge = mix(open_edge - 0.12, shut_edge, blink);
	float wet = 1.0;
	// The warm lower half of the iris turns red in the shadow of the coming lid: it darkens.
	colour *= mix(vec3(1.0), vec3(0.42, 0.5, 0.55), smoothstep(0.05, 0.5, blink) * step(colour.g * 1.5, colour.r));
	if (!rim_spot) {
		// The upper lid shades the top of the ball.
		colour *= mix(0.78, 1.0, smoothstep(0.0, 0.17, UV.y - max(edge, open_edge - 0.03)));
		float lid = 1.0 - smoothstep(-0.008, 0.008, UV.y - edge);
		// Shut, the lower lid meets the upper one: nothing of the ball is left below.
		float shut = smoothstep(0.75, 0.97, blink);
		lid = max(lid, shut);
		float lash = (1.0 - smoothstep(0.018, 0.036, abs(UV.y - edge))) * smoothstep(0.02, 0.2, blink);
		lash *= 1.0 - smoothstep(0.8, 1.05, abs(across));
		// The lid is round: lighter on the crown of the ball, darker in the fold and the corners.
		float down = clamp((UV.y - 0.2) / max(edge - 0.2, 0.05), 0.0, 1.0);
		float round_lid = 0.86 + 0.2 * sin(down * 2.6) - 0.12 * across * across;
		vec3 skin = natural_skin(lid_colour) * round_lid * vec3(0.93, 0.88, 0.85);
		// Below the lash line, once shut, the lower lid.
		skin *= mix(1.0, 0.94, smoothstep(0.0, 0.05, UV.y - edge));
		colour = mix(colour, skin, lid);
		colour = mix(colour, lash_colour, lash * 0.9);
		wet = 1.0 - max(lid, lash);
		// Second, small catchlight low on the other side: the eye reads as a wet ball.
		vec2 low = (UV - centre - gaze * 0.6 - vec2(0.030, 0.15)) / vec2(0.013, 0.045);
		colour += vec3(0.16, 0.10, 0.06) * (1.0 - smoothstep(0.5, 1.0, length(low))) * wet;
	}
	ALBEDO = colour;
	v_albedo = colour;
	ROUGHNESS = mix(0.62, 0.08, wet);
	SPECULAR = mix(0.3, 0.6, wet);
	v_occlusion = 1.0;
	v_hair = 0.0;
	v_strand_fade = 0.0;
}
