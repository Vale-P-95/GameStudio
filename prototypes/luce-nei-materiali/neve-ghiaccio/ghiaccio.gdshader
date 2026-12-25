// PROTOTYPE - NOT FOR PRODUCTION
// Glacier ice lit from inside: the sun and the sky cross the ice for as many metres as the path
// field says, the veins stand at their own depth and take the light that reaches that depth.
// Nothing is emitted: with no sun and no sky the ice is black.
shader_type spatial;
render_mode cull_back, specular_schlick_ggx;

#include "res://comune/light_path.gdshaderinc"
#include "res://inside.gdshaderinc"
#include "res://floe_triplanar.gdshaderinc"

uniform sampler2D ice_albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D ice_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float metres = 3.0;
uniform vec3 mean = vec3(0.042, 0.22, 0.50);
uniform vec3 to_sun = vec3(0.0, 1.0, 0.0);
uniform vec3 sky_light = vec3(0.3);
// Reduced scattering of the bubbles (1/m): 0.2 is old blue ice, 3 is white bubbly ice.
uniform float bubbles = 0.15;
// The glacier of a storybook is smaller than a real one: its metre counts for this many.
uniform float metre_scale = 18.0;
// The old shader added a constant glow to the paint: this keeps the noon as bright as before,
// but as reflected light, so it goes out with the sun.
uniform float paint_gain = 1.18;
uniform vec3 snow_colour : source_color = vec3(0.86, 0.92, 0.98);
uniform float span = 1.6;
// Depth of the two sheets of veins (m).
uniform vec2 vein_depth = vec2(0.05, 0.30);
// Air between the shards of one piece that the path does not count (m).
uniform float clear_of_itself = 1.0;
uniform bool cheap = false;

varying vec3 at;
varying vec3 facing_out;
varying vec4 field;
varying flat vec3 endless;
varying flat vec3 fall;
varying flat vec3 white_ice;
varying vec3 sun_inside;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing_out = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	field = path_unpack(CUSTOM0, span);
	field.xyz = mat3(MODEL_MATRIX) * field.xyz;
	endless = ice_albedo_of(ICE_ABSORBS, bubbles);
	// The cracks are ice full of air: nearly white, still a little blue.
	white_ice = ice_albedo_of(ICE_ABSORBS, 3.0);
	fall = sqrt(3.0 * ICE_ABSORBS * (ICE_ABSORBS + bubbles)) * metre_scale;
}

// Light that reaches a point `under` metres below the surface, share of what falls outside.
vec3 light_at(float depth, float facing, float under) {
	// Lit from outside: the way down gets longer as the sun gets lower.
	vec3 front = exp(-fall * under / max(facing, 0.25)) * max(facing, 0.0);
	// Lit from behind: a point deeper in is nearer to the far side.
	vec3 back = slab_through(endless, fall, max(depth + facing * under, 0.0)) * max(-facing, 0.0);
	// A crack full of air throws light back: white from the lit side, darker against the sun.
	return front + back * 0.45;
}

void fragment() {
	vec3 normal = normalize(facing_out);
	vec3 share = pow(abs(normal), vec3(6.0));
	share /= share.x + share.y + share.z;
	vec3 p = -at / metres;
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	vec3 bump = three_bumps(ice_normal, p, dx, dy, share);
	vec3 bent = normalize(normal + bump * 1.4);
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);

	// The eye bends as it enters: the veins slide less than through air, as under real ice.
	vec3 eye = normalize(CAMERA_POSITION_WORLD - at);
	vec3 inward = refract(-eye, normalize(normal + bump * 0.35), 1.0 / 1.31);
	float steep = max(-dot(inward, normal), 0.45);
	vec3 near_at = -(at + inward * vein_depth.x / steep) / metres;
	vec3 deep_at = -(at + inward * vein_depth.y / steep) / (metres * 1.9) + 0.43;
	vec3 near_ice = three_ways(ice_albedo, near_at, dx, dy, share).rgb;
	vec3 deep_ice = three_ways(ice_albedo, deep_at, dx / 1.9, dy / 1.9, share).rgb;
	// The red of the picture tells the white cracks from the clear blue between them.
	float near_vein = smoothstep(0.08, 0.55, near_ice.r) * 0.55;
	float deep_vein = smoothstep(0.05, 0.50, deep_ice.r) * 0.70;

	// The clear ice between the veins: the colour painted on the model, as today.
	vec3 body = clamp(COLOR.rgb * paint_gain * mix(vec3(1.0), clamp(deep_ice / mean, vec3(0.3), vec3(2.2)), 0.4), vec3(0.02), vec3(0.95));
	ALBEDO = body;

	// Sun and sky each with its own way through the ice.
	float facing = dot(normal, to_sun);
	float to_sun_depth = path_depth(field, to_sun);
	// The sky comes from everywhere: the mean way out, a little shorter towards the top.
	float to_sky_depth = path_depth(field, vec3(0.0, 0.4, 0.0));
	if (cheap) {
		to_sun_depth = facing < 0.0 ? COLOR.a * span / max(-facing, 0.2) : 0.0;
		to_sky_depth = COLOR.a * span;
	}
	vec3 back_home_near = exp(-fall * vein_depth.x / steep);
	vec3 back_home_deep = exp(-fall * vein_depth.y / steep);

	float lean = dot(bent, to_sun);
	vec3 crossed = slab_through(endless, fall, to_sun_depth) * smoothstep(0.05, -0.35, facing);
	// A quarter of what reaches the far face is thrown back in by the skin (index 1.31).
	crossed *= (max(-lean, 0.0) * 0.9 + 0.1) * 0.75;
	vec3 sun = body * max(lean, 0.0) + crossed;
	vec3 clear = body * max(facing, 0.0); // a white crack is never darker than the clear ice
	sun = mix(sun, max(white_ice * light_at(to_sun_depth, facing, vein_depth.y) * back_home_deep, clear), deep_vein);
	sun = mix(sun, max(white_ice * light_at(to_sun_depth, facing, vein_depth.x) * back_home_near, clear), near_vein);

	float up = normal.y * 0.5 + 0.5;
	// Snow all around: what looks down still gets most of the sky back from the ground.
	float open_sky = 0.75 + 0.25 * up;
	vec3 sky_through = slab_through(endless, fall, to_sky_depth) * (1.0 - 0.5 * up);
	vec3 sky = body * open_sky + sky_through;
	sky = mix(sky, white_ice * (vec3(open_sky) + sky_through) * back_home_deep, deep_vein * 0.8);
	sky = mix(sky, white_ice * (vec3(open_sky) + sky_through) * back_home_near, near_vein * 0.8);
	// What the smooth skin mirrors of the sky, taken away from what goes in.
	float mirror = 0.02 + 0.98 * pow(1.0 - clamp(dot(bent, eye), 0.0, 1.0), 5.0);
	sky = mix(sky, vec3(1.0), mirror * 0.7);
	sun *= 1.0 - mirror;

	float snow = smoothstep(0.86, 0.97, normal.y + (dot(near_ice, vec3(0.33)) - 0.35) * 0.3) * 0.85;
	sun = mix(sun, snow_colour * max(lean, 0.0), snow);
	sky = mix(sky, snow_colour * up, snow);

	sun_inside = sun / body;
	IRRADIANCE = vec4(sky_light * sky / body, 1.0);
	// The shadow is asked where the ray leaves the ice: the piece does not shade itself, but a
	// cliff in front of the sun does.
	float behind = smoothstep(0.05, -0.1, facing);
	LIGHT_VERTEX = VERTEX + (VIEW_MATRIX * vec4(to_sun * (to_sun_depth + clear_of_itself) * behind, 0.0)).xyz;
	ROUGHNESS = mix(0.16, 0.8, snow);
	SPECULAR = 0.5;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * sun_inside * (1.0 / PI);
	} else {
		// A lamp close to the ice sinks in: energy-true wrap, the red stops first.
		vec3 round_it = wrapped_cosine(dot(NORMAL, LIGHT), endless * 0.6);
		DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * round_it * (1.0 / PI);
	}
	float facing = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	vec3 h = normalize(LIGHT + VIEW);
	float a = ROUGHNESS * ROUGHNESS;
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float d = nh * nh * (a * a - 1.0) + 1.0;
	float shine = a * a / (PI * d * d) * 0.25 / max(mix(facing, 1.0, a) , 0.1);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * facing * shine * 0.04;
}
