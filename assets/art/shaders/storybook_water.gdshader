// Painted still water (design/art/stillmere-bibbia-visiva.md section 7).
// Depth fade from shallow to deep colour, slow waves from two scrolling normal maps, thin
// painted foam bands on the shore. No refraction and no screen-space reflection: the
// reflection is the sky radiance plus any ReflectionProbe the level places (village).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://assets/art/shaders/wind.gdshaderinc"
// Seconds of the water clock, shared with WaterWaves on the CPU so boats ride these waves.
global uniform float water_time;
// 0 keeps the surface flat (rivers), 1 is the lake swell.
uniform float wave_height = 0.0;

uniform vec3 deep_color : source_color = vec3(0.31, 0.42, 0.4);
uniform vec3 shallow_color : source_color = vec3(0.56, 0.68, 0.64);
uniform vec3 foam_color : source_color = vec3(0.87, 0.91, 0.89);
// Metres of water over which the colour goes from shallow to deep.
uniform float depth_fade = 1.5;
uniform float alpha_shallow : hint_range(0.0, 1.0) = 0.9;
uniform float alpha_deep : hint_range(0.0, 1.0) = 0.94;
// Width of the foam strip on the shore (m) and how many painted bands it has.
uniform float foam_distance = 0.25;
uniform float foam_bands = 2.0;
uniform float foam_speed = 0.12;
// How white the foam gets; broken into patches so it never draws a solid outline.
uniform float foam_strength : hint_range(0.0, 1.0) = 0.55;
// Metres of depth over which the water thins out towards the shore and shows the bed.
uniform float shore_fade = 0.6;
// Opacity right at the water's edge, as a share of the opacity of open water.
uniform float edge_alpha : hint_range(0.0, 1.0) = 0.35;

uniform sampler2D normal_a : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_b : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float wave_scale = 0.045;
uniform vec2 wave_dir_a = vec2(0.012, 0.006);
uniform vec2 wave_dir_b = vec2(-0.007, 0.01);
uniform float wave_strength : hint_range(0.0, 1.0) = 0.4;
uniform float roughness : hint_range(0.0, 1.0) = 0.05;
// Brighter, sky-coloured edge where the water is seen at a grazing angle.
// Share of the open sky the surface gives back: low for a shaded pool that shows its bed.
uniform float sky_shine : hint_range(0.0, 1.0) = 0.5;
uniform float fresnel_power = 4.0;
uniform float fresnel_strength : hint_range(0.0, 1.0) = 0.12;
uniform vec3 fresnel_color : source_color = vec3(0.82, 0.86, 0.82);

uniform sampler2D depth_texture : hint_depth_texture, filter_linear;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
// How much of the banks, houses and trees shows in the water (screen space, 0 turns it off).
uniform float reflection_strength : hint_range(0.0, 1.0) = 1.0;

varying vec2 world_xz;

// The same three waves as WaterWaves (src/levels/atmosphere/water_waves.gd).
void add_wave(vec2 p, float angle, float length_m, float amp, inout float h, inout vec2 grad) {
	vec2 base = normalize(wind_field.xy + vec2(0.0001));
	vec2 d = vec2(base.x * cos(angle) - base.y * sin(angle), base.x * sin(angle) + base.y * cos(angle));
	float k = 6.2831853 / length_m;
	float phase = k * dot(d, p) - sqrt(9.81 * k) * water_time;
	float a = amp * wind_field.z;
	h += a * sin(phase);
	grad += d * (a * k * cos(phase));
}

// View-space depth of what is drawn at a screen position.
float scene_z(vec2 uv, mat4 inv_projection) {
	float raw = textureLod(depth_texture, uv, 0.0).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 ndc = vec4(vec3(uv, raw) * 2.0 - 1.0, 1.0);
#else
	vec4 ndc = vec4(uv * 2.0 - 1.0, raw, 1.0);
#endif
	vec4 view = inv_projection * ndc;
	return view.z / view.w;
}

// March the mirrored view ray over the screen. rgb = what it hits, a = how sure we are.
vec4 reflection(vec3 origin, vec3 ray, mat4 projection, mat4 inv_projection) {
	vec3 p = origin;
	float stride = 0.5;
	for (int i = 0; i < 28; i++) {
		p += ray * stride;
		vec4 clip = projection * vec4(p, 1.0);
		if (clip.w <= 0.0) {
			break;
		}
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			break;
		}
		float behind = scene_z(uv, inv_projection) - p.z;
		if (behind > 0.0 && behind < stride * 2.0 + 0.5) {
			vec2 edge = smoothstep(vec2(0.0), vec2(0.08), uv) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - uv);
			return vec4(textureLod(screen_texture, uv, 0.5).rgb, edge.x * edge.y);
		}
		stride *= 1.17;
	}
	return vec4(0.0);
}

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_xz = world.xz;
	float h = 0.0;
	vec2 grad = vec2(0.0);
	add_wave(world.xz, 0.0, 22.0, 0.05, h, grad);
	add_wave(world.xz, 0.9, 14.0, 0.035, h, grad);
	add_wave(world.xz, -1.2, 8.0, 0.015, h, grad);
	VERTEX.y += h * wave_height;
	NORMAL = normalize(vec3(-grad.x * wave_height, 1.0, -grad.y * wave_height));
}

void fragment() {
	// Water depth along the view ray: scene depth behind the surface minus the surface depth.
	float raw = texture(depth_texture, SCREEN_UV).r;
	// Reeds and stakes are thinner than this cross: the foam looks past them, or every blade
	// would wear a white ring. The depth is reversed, so the smallest is the farthest.
	float past = raw;
	vec2 cross_step = vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0) * 0.009;
	past = min(past, texture(depth_texture, SCREEN_UV + vec2(cross_step.x, 0.0)).r);
	past = min(past, texture(depth_texture, SCREEN_UV - vec2(cross_step.x, 0.0)).r);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 ndc = vec4(vec3(SCREEN_UV, raw) * 2.0 - 1.0, 1.0);
#else
	vec4 ndc = vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
#endif
	vec4 view = INV_PROJECTION_MATRIX * ndc;
	view.xyz /= view.w;
	float depth = max(VERTEX.z - view.z, 0.0);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 far_view = view;
#else
	vec4 far_view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, past, 1.0);
	far_view.xyz /= far_view.w;
#endif
	float foam_depth = max(VERTEX.z - far_view.z, 0.0);

	float deep = clamp(depth / depth_fade, 0.0, 1.0);
	vec3 col = mix(shallow_color, deep_color, deep);

	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), fresnel_power);
	col = mix(col, fresnel_color, rim * fresnel_strength);

	float shore = 1.0 - clamp(foam_depth / foam_distance, 0.0, 1.0);
	float bands = step(0.55, fract(shore * foam_bands + TIME * foam_speed));
	float foam = clamp(step(0.85, shore) + bands * smoothstep(0.0, 0.25, shore), 0.0, 1.0);
	// The red channel of the normal map swings around 0.5: use it to tear the foam apart.
	float tear = texture(normal_a, world_xz * 0.11 + wind_field.xy * TIME * 0.01).r;
	foam *= smoothstep(0.46, 0.56, tear) * foam_strength;
	col = mix(col, foam_color, foam);

	vec2 uv = world_xz * wave_scale;
	vec3 na = texture(normal_a, uv + wind_field.xy * length(wave_dir_a) * TIME).rgb;
	vec3 nb = texture(normal_b, uv * 1.7 + vec2(-wind_field.y, wind_field.x) * length(wave_dir_b) * TIME).rgb;
	NORMAL_MAP = normalize(mix(na, nb, 0.5));
	NORMAL_MAP_DEPTH = wave_strength * clamp(wind_field.z, 0.5, 1.8);

	// Ripples from the two normal maps break the mirror into painted strokes.
	vec2 ripple = (na.xy + nb.xy - 1.0) * 0.06 * clamp(wind_field.z, 0.5, 1.8);
	vec3 up = normalize(NORMAL + TANGENT * ripple.x + BINORMAL * ripple.y);
	vec3 ray = reflect(-VIEW, up);
	float mirror = 0.0;
	vec3 seen = vec3(0.0);
	if (reflection_strength > 0.0 && FRONT_FACING) {
		vec4 hit = reflection(VERTEX, ray, PROJECTION_MATRIX, INV_PROJECTION_MATRIX);
		float facing = clamp(dot(up, VIEW), 0.0, 1.0);
		mirror = hit.a * reflection_strength * mix(1.0, 0.7, facing) * (1.0 - foam);
		seen = hit.rgb;
	}

	ALBEDO = col * (1.0 - mirror);
	EMISSION = seen * mirror;
	ROUGHNESS = mix(roughness, 1.0, foam);
	SPECULAR = sky_shine;
	float body = mix(alpha_shallow, alpha_deep, deep);
	body *= mix(edge_alpha, 1.0, smoothstep(0.0, shore_fade, foam_depth));
	ALPHA = clamp(body + foam, 0.0, 1.0);
}
