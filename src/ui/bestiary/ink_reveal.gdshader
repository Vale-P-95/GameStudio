// Reveals a drawing as it would be made: the pen travels from the head of the
// page downwards in uneven strokes; the wash instead blooms in soft patches.
shader_type canvas_item;

uniform sampler2D grain : repeat_enable, filter_linear;
uniform float progress : hint_range(0.0, 1.0) = 1.0;
uniform bool bloom = false;

void fragment() {
	float n = texture(grain, UV * 1.7).r;
	float order = bloom ? n : clamp(UV.x * 0.55 + UV.y * 0.45 + (n - 0.5) * 0.5, 0.0, 1.0);
	float soft = bloom ? 0.25 : 0.03;
	float shown = smoothstep(order - soft, order + soft, progress * (1.0 + 2.0 * soft) - soft);
	// The wet tip of the stroke is darker than the dry line behind it.
	float wet = bloom ? 0.0 : (1.0 - smoothstep(0.0, 0.08, progress - order)) * step(progress, 0.999);
	COLOR = texture(TEXTURE, UV);
	COLOR.rgb *= 1.0 - 0.45 * wet;
	COLOR.a *= shown;
}
