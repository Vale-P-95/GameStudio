// PROTOTYPE - NOT FOR PRODUCTION
// Rain streaks around the camera. Every drop asks the weather map whether it rains where it
// is, so the edge of a shower can be walked into.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

#include "weather_common.gdshaderinc"

uniform vec4 rain_color : source_color = vec4(0.82, 0.87, 0.95, 0.42);

varying float shown;

void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	vec3 axis = normalize(MODEL_MATRIX[1].xyz);
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - origin);
	vec3 side = normalize(cross(axis, to_eye));
	float rain = weather_at(origin.xz).g;
	// Light rain shows fewer drops, not fainter ones.
	float pick = fract(float(INSTANCE_ID) * 0.6180339);
	shown = step(pick, smoothstep(0.03, 0.8, rain))
			* smoothstep(0.9, 2.6, distance(CAMERA_POSITION_WORLD, origin));
	vec3 world = origin + side * VERTEX.x + axis * VERTEX.y;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
}

void fragment() {
	if (shown <= 0.001) {
		discard;
	}
	ALBEDO = rain_color.rgb;
	ALPHA = rain_color.a * sin(UV.y * PI) * shown;
}
