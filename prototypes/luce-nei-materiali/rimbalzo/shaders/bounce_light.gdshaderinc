// PROTOTYPE - NOT FOR PRODUCTION
// Light sent back by what stands near: reads the field kept by BounceField.
//
// The field holds E(n) = c0 + c.n, the light that arrives on a surface that looks toward n,
// against a sun of strength 1, in eight numbers and two reads. c0 and c.y have their colour; what
// leans sideways has its strength, and the hue of the light that does not come from the ground.
//
// It is meant for light(), added to DIFFUSE_LIGHT with LIGHT_COLOR: so it has the colour and the
// strength of the sun of that hour, it is nothing at night, and neither a reflection probe nor
// SkyShade (which take the place of the ambient light) can throw it away.
global uniform sampler3D bounce_around : filter_linear, repeat_enable;
global uniform sampler3D bounce_below : filter_linear, repeat_enable;
// R = height of the bare ground.
global uniform sampler2D bounce_ground : filter_linear, repeat_enable;
// Middle x and z, half width (m), 1 / width. All zero: no field.
global uniform vec4 bounce_window;
// To the sun, strength.
global uniform vec4 bounce_sun;
// What the land beyond the field sends back.
global uniform vec4 bounce_far : source_color;

const float BOUNCE_SLICES = 8.0;
// Metres between the surface and the point that is read: past the thickness of its own wall.
const float BOUNCE_OFF_WALL = 0.45;

// Height of the bare ground under a point. Cheap enough for each vertex.
float bounce_ground_at(vec3 world) {
	return textureLod(bounce_ground, world.xz * bounce_window.w, 0.0).r;
}

// Light received by a surface at `world` that looks toward `normal` (both of the world).
vec3 bounce_light(vec3 world, vec3 normal, float ground) {
	if (bounce_window.w == 0.0) {
		return vec3(0.0);
	}
	vec3 at = world + normal * BOUNCE_OFF_WALL * vec3(1.0, 0.0, 1.0);
	float slice = clamp(log2(max(at.y - ground, 0.0) * 4.0 + 1.0), 0.0, BOUNCE_SLICES - 1.0);
	vec3 uvw = vec3(at.xz * bounce_window.w, (slice + 0.5) / BOUNCE_SLICES);
	vec4 around = textureLod(bounce_around, uvw, 0.0);
	vec4 below = textureLod(bounce_below, uvw, 0.0);
	vec3 side = max(around.rgb + below.rgb, vec3(0.0)) + 0.02 * around.rgb + 1e-5;
	side *= dot(vec2(around.w, below.w), normal.xz) / dot(side, vec3(0.25, 0.5, 0.25));
	vec3 near = max(around.rgb + below.rgb * normal.y + side, vec3(0.0));
	// Past the map the land is taken as even: no edge to be seen when walking.
	vec2 off = abs(world.xz - bounce_window.xy) / bounce_window.z;
	float gone = smoothstep(0.68, 0.9, max(off.x, off.y));
	return mix(near, bounce_far.rgb * (0.5 - 0.5 * normal.y), gone) * bounce_sun.w;
}

// Share of what surrounds a surface that is ground and not sky: there the flat shade of the
// storybook, which stands for the light of the sky, gives way to the light of the field.
float bounce_share(vec3 normal) {
	return bounce_window.w == 0.0 ? 0.0 : (0.5 - 0.5 * normal.y) * min(bounce_sun.w, 1.0);
}

// The same for the flat ambient light, for IRRADIANCE: from below comes only what a middling
// ground (a fifth) sends back. No read of the field.
vec4 bounce_ambient(float share) {
	return vec4(0.0, 0.0, 0.0, share * 0.8);
}
