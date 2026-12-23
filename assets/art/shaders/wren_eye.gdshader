// Eyes of Wren: the iris moves with the gaze under a wet shine, and the lid closes over the ball.
// Two eyes share the texture, side by side; the opening of each is the same shape mirrored.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/art/shaders/wren_surface.gdshaderinc"
#include "res://assets/art/shaders/wren_light.gdshaderinc"

// Driven by WrenFace: offset of the iris in texture units, and 0 open to 1 closed.
uniform vec2 gaze = vec2(0.0);
uniform float blink : hint_range(0.0, 1.0) = 0.0;
uniform vec3 lid_colour : source_color = vec3(0.62, 0.42, 0.33);
uniform vec3 lash_colour : source_color = vec3(0.14, 0.085, 0.065);

const float TOP = 0.20;
const float BOTTOM = 0.80;

void fragment() {
	bool rim_spot = UV.y > 0.93;
	vec2 centre = vec2(UV.x < 0.5 ? 0.25 : 0.75, 0.52);
	// The iris and its painted catchlight slide; the white around them is smooth.
	float around = length((UV - centre) / vec2(0.15, 0.50));
	float follows = 1.0 - smoothstep(0.62, 1.0, around);
	vec3 colour = texture(base_tex, UV - gaze * follows).rgb * tint.rgb;
	float across = (UV.x - centre.x) / 0.14;
	float open_edge = TOP + 0.13 * across * across;
	float shut_edge = BOTTOM - 0.20 * across * across;
	float edge = mix(open_edge - 0.12, shut_edge, blink);
	float wet = 1.0;
	if (!rim_spot) {
		// The upper lid shades the top of the ball.
		colour *= mix(0.62, 1.0, smoothstep(0.0, 0.17, UV.y - max(edge, open_edge - 0.03)));
		float lid = 1.0 - smoothstep(-0.008, 0.008, UV.y - edge);
		// Shut, the lower lid meets the upper one: nothing of the ball is left below.
		lid = max(lid, smoothstep(0.8, 1.0, blink) * step(edge, UV.y));
		float lash = (1.0 - smoothstep(0.022, 0.040, abs(UV.y - edge + 0.030 * blink))) * smoothstep(0.02, 0.2, blink);
		vec3 skin = lid_colour * mix(1.06, 0.88, smoothstep(0.0, 0.25, UV.y - edge + 0.2));
		colour = mix(colour, skin, lid);
		colour = mix(colour, lash_colour, lash);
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
}
