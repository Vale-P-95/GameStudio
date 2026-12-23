// The long broken reflection of a street lamp on wet cobbles. Each instance is a strip on the
// ground that turns towards the camera and lies around the point where a mirror would show the lamp.
// INSTANCE_CUSTOM: height of the lamp (m), strength, lowest and highest world Z where the ground is flat.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, world_vertex_coords;

uniform sampler2D ripples : filter_linear_mipmap, repeat_enable;
uniform vec3 lamp_colour : source_color = vec3(1.0, 0.62, 0.24);
uniform float strength = 1.0;
/// Depth of a row of cobbles (m) and height of the strip above the ground.
uniform float cobble_row = 0.2857;
uniform float lift = 0.085;
uniform vec2 fade_out = vec2(55.0, 85.0);

varying vec3 spot;
varying flat vec4 lamp;
varying float shown;

void vertex() {
	lamp = INSTANCE_CUSTOM;
	vec3 foot = MODEL_MATRIX[3].xyz;
	vec2 away = CAMERA_POSITION_WORLD.xz - foot.xz;
	float reach = max(length(away), 0.01);
	vec2 towards = away / reach;
	float eye = CAMERA_POSITION_WORLD.y - foot.y;
	float mirror = reach * lamp.x / (lamp.x + max(eye, 0.05));
	float along = mix(mirror * 0.35, mix(mirror, reach, 0.62), UV.y);
	float across = (UV.x - 0.5) * (0.55 + 0.045 * reach);
	vec2 at = foot.xz + towards * along + vec2(-towards.y, towards.x) * across;
	VERTEX = vec3(at.x, foot.y + lift, at.y);
	spot = VERTEX;
	shown = step(0.15, eye) * (1.0 - smoothstep(fade_out.x, fade_out.y, reach));
}

void fragment() {
	if (spot.z < lamp.z || spot.z > lamp.w) {
		discard;
	}
	float across = (UV.x - 0.5) * 2.0;
	float body = exp(-across * across * 5.0) + 0.6 * exp(-across * across * 40.0);
	float ends = smoothstep(0.0, 0.35, UV.y) * smoothstep(1.0, 0.55, UV.y);
	// The water breaks the light in short horizontal dashes, and the joints between the rows are dark.
	float dash = texture(ripples, vec2(spot.x * 0.55, spot.z * 2.3)).r;
	dash = smoothstep(0.42, 0.66, dash + 0.22 * exp(-across * across * 14.0));
	float row = abs(fract(spot.z / cobble_row) - 0.5) * 2.0;
	float stone = 1.0 - 0.75 * smoothstep(0.72, 0.98, row);
	ALBEDO = lamp_colour * lamp.y * strength;
	ALPHA = clamp(body * ends * dash * stone * shown, 0.0, 1.0);
}
