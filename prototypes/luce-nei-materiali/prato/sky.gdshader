// PROTOTYPE - NOT FOR PRODUCTION
// Plain gradient of the land's sky, brighter around the sun.
shader_type sky;
uniform vec3 top : source_color;
uniform vec3 horizon : source_color;
uniform float curve = 0.5;
void sky() {
	float up = pow(clamp(EYEDIR.y, 0.0, 1.0), curve);
	COLOR = mix(horizon, top, up);
	float near = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	COLOR += LIGHT0_COLOR * LIGHT0_ENERGY * (0.25 * pow(near, 12.0) + 0.5 * pow(near, 220.0) + 3.0 * smoothstep(0.9995, 0.9998, near));
}
