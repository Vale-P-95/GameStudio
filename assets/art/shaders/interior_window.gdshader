// Window panes of the interiors: the land outside, seen through old uneven glass.
// COLOR = (across, up, seed) written by the Blender kit. Where UV.x > 0 the mesh is a painted
// landscape on layered planes (an open terrace): COLOR is then the colour of the view itself.
shader_type spatial;
render_mode unshaded, shadows_disabled;

// One painting for every land, about 100 degrees wide (tools/art/interior_views.py).
uniform sampler2DArray views : source_color, filter_linear_mipmap, repeat_disable;
uniform int land : hint_range(0, 6) = 0;
// Height of the horizon in the painting of this land, from the top.
uniform float horizon : hint_range(0.0, 1.0) = 0.5;
uniform vec3 haze : source_color = vec3(1.0, 0.95, 0.84);
uniform float energy : hint_range(0.0, 6.0) = 1.35;
uniform sampler2D wear_noise : filter_linear_mipmap, repeat_enable;
uniform float view_energy : hint_range(0.0, 3.0) = 1.05;

instance uniform vec3 day_tint = vec3(0.80, 0.88, 1.0);

const float WIDTH = 1.75; // radians seen in the painting
const float HEIGHT = 1.05;

varying vec3 pane;
varying float painted;
varying vec3 world_pos;

void vertex() {
	pane = COLOR.rgb;
	painted = step(0.01, UV.x);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 sight = normalize(world_pos - CAMERA_POSITION_WORLD);
	vec3 outward = normalize(cross(dFdx(world_pos), dFdy(world_pos)));
	outward *= sign(dot(outward, sight) + 1e-5);
	// Skylights and hatches lean: they are looked through as if they stood upright.
	vec3 level = vec3(outward.x, 0.0, outward.z);
	level = dot(level, level) > 0.01 ? normalize(level) : vec3(0.0, 0.0, -1.0);
	vec3 aside = cross(level, vec3(0.0, 1.0, 0.0));
	float turn = atan(dot(sight, aside), max(dot(sight, level), 0.02));
	float lift = asin(clamp(sight.y, -1.0, 1.0));
	// The land is far, the glass is near: it slides behind the frame as one walks. Each window
	// looks a little elsewhere.
	float wall = floor(dot(world_pos, level) * 2.0 + 0.5);
	vec2 wobble = texture(wear_noise, pane.xy * 0.9 + wall * 0.17).rg - 0.5;
	float elsewhere = (fract(wall * 0.381) - 0.5) * 0.24;
	vec2 at = vec2(0.5 + turn / WIDTH + elsewhere, horizon - lift / HEIGHT);
	at += wobble * vec2(0.018, 0.024) + (pane.xy - 0.5) * vec2(0.05, -0.05);
	// Past the edge the painting folds back on itself.
	at.x = 1.0 - abs(1.0 - mod(at.x, 2.0));
	at.y = clamp(at.y, 0.01, 0.99);
	vec3 view = textureLod(views, vec3(at, float(land)), 0.8).rgb;
	float dusty = texture(wear_noise, pane.xy * 0.45 + 0.21).r;
	vec2 rim = smoothstep(vec2(0.0), vec2(0.10), pane.xy) * smoothstep(vec2(1.0), vec2(0.90), pane.xy);
	vec3 glass = mix(view, haze, 0.10 + 0.10 * dusty) * energy * mix(0.72, 1.0, rim.x * rim.y);
	ALBEDO = mix(glass, pane * view_energy, painted) * day_tint;
}
