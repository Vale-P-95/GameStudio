// The body of the painted water, shared by storybook_water.gdshader (WATER_MIRROR defined) and
// storybook_water_plain.gdshader. Reading the screen makes the engine copy the whole frame before
// it draws anything transparent, so water without a mirror must not even declare it.

#include "res://assets/art/shaders/wind.gdshaderinc"
// Seconds of the water clock, shared with WaterWaves on the CPU so boats ride these waves.
global uniform float water_time;
// Toward the sun (xyz) and how hard it shines (w), set by DayNightCycle.
global uniform vec4 sun_glint;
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
// Stars of sun on the waves, thickest toward the sun: 0 off.
uniform float glitter : hint_range(0.0, 1.0) = 0.0;
uniform vec3 glitter_color : source_color = vec3(1.0, 0.95, 0.8);
uniform float fresnel_power = 4.0;
uniform float fresnel_strength : hint_range(0.0, 1.0) = 0.12;
uniform vec3 fresnel_color : source_color = vec3(0.82, 0.86, 0.82);

uniform sampler2D depth_texture : hint_depth_texture, filter_linear;
#ifdef WATER_MIRROR
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
#endif
// How much of the banks, houses and trees shows in the water (screen space, 0 turns it off).
uniform float reflection_strength : hint_range(0.0, 1.0) = 1.0;
// How much the visible sides of the waves lean towards the eye on open water seen at a low angle.
uniform float swell_lean : hint_range(0.0, 0.5) = 0.0;
// How far the wind ripples bend the mirror: low keeps shapes readable.
uniform float reflection_ripple = 0.035;
#ifdef WATER_MIRROR
// How far the ripples bend what lies under the water. The copy of the screen is already there for
// the mirror, so the bed costs one more look at it.
uniform float refraction = 0.05;
#endif
// Rings from the steps of Wren and the creatures (WaterRippleField): x, z, age (s), strength.
uniform vec4 ripples[12];
uniform int ripple_count = 0;

// Rivers: the flow map baked in Blender (tools/blender/bake_flow_map.py). UV.x runs across,
// UV.y downstream in metres; rg = velocity across and downstream, b = foam. COLOR.r is how
// steep the water falls. flow_length 0 means still water.
uniform sampler2D flow_map : filter_linear, repeat_disable;
uniform float flow_length = 0.0;
uniform float flow_width = 4.0;
// Metres per second of the current where the map says 1.
uniform float flow_speed = 0.9;
// The net of light that the ripples throw on a shallow bed: 0 off.
uniform float caustics : hint_range(0.0, 1.0) = 0.0;
uniform vec3 caustic_color : source_color = vec3(1.0, 0.93, 0.66);

// Depth of the lake under every point (WaterMotion), as a share of BED_DEEP: the swell dies out over
// the shallows, or it would flood and dry whole metres of flat shore. bed_size 0 means no map.
uniform sampler2D bed_map : filter_linear, repeat_disable, hint_default_white;
uniform float bed_size = 0.0;

// Worked mud that nearly comes up between the rows of a flooded field: 0 is an even bed.
uniform float silt : hint_range(0.0, 1.0) = 0.0;

// Depth of water (m) over which the edge thins out to wet ground. A flooded field is a hand deep
// all over and wants much less, or it would be all edge.
uniform float wet_rim = 0.09;

// Sand and stones soaked with water give back this much of their dry colour.
const float SOAKED = 0.7;
// Metres of water where the bed map says 1: the same number as in WaterMotion.
const float BED_DEEP = 1.5;

varying vec2 world_xz;
// Height of the water at rest: the shore stays where the still water meets the land.
varying float rest_y;

// Two copies of the pattern carried half a cycle apart, each faded out before it stretches.
vec4 carried(sampler2D tex, vec2 at, vec2 velocity, vec2 tiling) {
	float a = fract(TIME * 0.5);
	float b = fract(TIME * 0.5 + 0.5);
	vec4 first = texture(tex, (at - velocity * a * 2.0) * tiling);
	vec4 second = texture(tex, (at - velocity * b * 2.0) * tiling + vec2(0.37, 0.61));
	return mix(first, second, abs(1.0 - 2.0 * a));
}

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

#ifdef WATER_MIRROR
// What the screen shows there, fading out towards its borders.
vec4 mirrored(vec2 uv) {
	vec2 edge = smoothstep(vec2(0.0), vec2(0.08), uv) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - uv);
	return vec4(textureLod(screen_texture, uv, 0.0).rgb, edge.x * edge.y);
}

// March the mirrored view ray over the screen. rgb = what it hits, a = how sure we are.
// Long strides to find the bank, then the last one is halved until the outline is sharp.
vec4 reflection(vec3 origin, vec3 ray, mat4 projection, mat4 inv_projection) {
	vec3 p = origin;
	float stride = 0.5;
	// Where the ray went out of sight behind something, until it comes out again.
	vec2 hidden = vec2(-1.0);
	// It went through something thinner than its stride.
	bool thin = false;
	for (int i = 0; i < 22; i++) {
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
			float half_step = stride * 0.5;
			vec3 q = p - ray * half_step;
			for (int j = 0; j < 4; j++) {
				vec4 c = projection * vec4(q, 1.0);
				uv = c.xy / c.w * 0.5 + 0.5;
				half_step *= 0.5;
				q += ray * (scene_z(uv, inv_projection) > q.z ? -half_step : half_step);
			}
			// Behind a thin post or blade the search ends in the sky past it: a white bar on the
			// water. Only a point that really lies on what is drawn there is mirrored.
			if (abs(scene_z(uv, inv_projection) - q.z) < 0.2 + stride * 0.15) {
				return mirrored(uv);
			}
			thin = true;
		}
		if (behind <= 0.0) {
			hidden = vec2(-1.0);
		} else if (hidden.x < 0.0) {
			hidden = uv;
		}
		stride *= 1.23;
	}
	// It ended behind a house or a cliff: that is what the water shows, not the sky. Without this
	// the water between the posts of a pier was sprinkled with white dots.
	if (hidden.x >= 0.0) {
		return mirrored(hidden);
	}
	// It slipped through a net or between reeds. The threads around it are in the mirror, so a clear
	// gap one point wide is a white dot that flickers: half of the sky is taken off it. Black says
	// that nothing is drawn there in its place: a borrowed colour outlined every edge of the ice.
	return thin ? vec4(0.0, 0.0, 0.0, 0.6) : vec4(0.0);
}
#endif

// Height slope (xz) of the step rings here, and in z how much of a crest there is.
vec3 step_rings(vec2 at) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < ripple_count; i++) {
		vec4 r = ripples[i];
		vec2 away = at - r.xy;
		float dist = length(away);
		// The front widens at walking pace; two crests follow it.
		float band = dist - (0.2 + r.z * 0.85);
		if (abs(band) > 0.45 || dist < 0.001) {
			continue;
		}
		float left = 1.0 - clamp(r.z / 2.0, 0.0, 1.0);
		float power = r.w * left * left * (1.0 - smoothstep(0.2, 0.45, abs(band)));
		sum.xy += away / dist * sin(band * 20.0) * power;
		sum.z += max(cos(band * 20.0), 0.0) * power;
	}
	return sum;
}

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_xz = world.xz;
	float h = 0.0;
	vec2 grad = vec2(0.0);
	add_wave(world.xz, 0.0, 22.0, 0.05, h, grad);
	add_wave(world.xz, 0.9, 14.0, 0.035, h, grad);
	add_wave(world.xz, -1.2, 8.0, 0.015, h, grad);
	float swell = wave_height;
	if (bed_size > 0.0) {
		swell *= smoothstep(0.04, 0.6, textureLod(bed_map, world.xz / bed_size + 0.5, 0.0).r);
	}
	rest_y = world.y;
	VERTEX.y += h * swell;
	NORMAL = normalize(vec3(-grad.x * swell, 1.0, -grad.y * swell));
}

// Sun on the small facets of the waves: a facet shines when it lies halfway between the eye and
// the sun, so the light gathers into a broken path by itself. Far off, where the facets are
// smaller than a pixel, the bound widens and dims instead of flickering.
float sun_facets(vec2 tilt, vec3 to_eye, float away) {
	vec3 facet = normalize(vec3(tilt.x, 1.0, tilt.y));
	float close = dot(facet, normalize(normalize(to_eye) + sun_glint.xyz));
	float wide = mix(0.0003, 0.003, clamp(away / 90.0, 0.0, 1.0));
	return smoothstep(1.0 - wide * 2.5, 1.0 - wide * 0.4, close)
			* mix(1.0, 0.3, clamp(away / 90.0, 0.0, 1.0));
}

// Smooth value noise, for the broken road of the moon.
float moon_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(
			dot(i, vec2(127.1, 311.7)), dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7)),
			dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7)), dot(i + vec2(1.0), vec2(127.1, 311.7)))) * 43758.5453);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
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
	float along_ray = max(VERTEX.z - view.z, 0.0);
	// Metres of water standing over the bed. The view ray alone made a hand of water look bottomless
	// from afar, with a hard edge; light bends down as it enters, so its path never gets much
	// longer than this.
	float column = rest_y - (INV_VIEW_MATRIX * vec4(view.xyz, 1.0)).y;
	float depth = min(along_ray, max(column, 0.0) * 2.2);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 far_view = view;
#else
	vec4 far_view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, past, 1.0);
	far_view.xyz /= far_view.w;
#endif
	float far_column = max(rest_y - (INV_VIEW_MATRIX * vec4(far_view.xyz, 1.0)).y, 0.0);
	float foam_depth = min(max(VERTEX.z - far_view.z, 0.0), far_column * 2.2);

	if (silt > 0.0) {
		float mud = moon_noise(world_xz * 0.55) * 0.7 + moon_noise(world_xz * 1.7 + 9.0) * 0.3;
		depth *= mix(1.0, smoothstep(0.34, 0.62, mud), silt);
	}
	float deep = clamp(depth / depth_fade, 0.0, 1.0);
	// The pale colour of the shallows comes from the bed. A swimmer or a hull far above the bed keeps
	// the dark water of the place, or it glows like a cut-out.
	float stands = 0.0;
	if (bed_size > 0.0) {
		float bed = textureLod(bed_map, world_xz / bed_size + 0.5, 0.0).r * BED_DEEP;
		stands = smoothstep(0.25, 0.8, bed - max(column, 0.0));
		// Where the map is full the bed lies deeper still: all that is above it stands in the water.
		stands = max(stands, step(BED_DEEP * 0.996, bed) * smoothstep(BED_DEEP, BED_DEEP - 0.2, column));
	}
	vec3 col = mix(shallow_color, deep_color, max(deep, stands));

	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), fresnel_power);
	col = mix(col, fresnel_color, rim * fresnel_strength);

	float shore = 1.0 - clamp(foam_depth / foam_distance, 0.0, 1.0);
	// Soft edges on the rim and on the bands: hard cuts drew white tiles along the shore.
	float wave = sin((shore * foam_bands + TIME * foam_speed) * 6.2831853);
	float bands = smoothstep(0.1, 0.9, wave);
	float foam = clamp(smoothstep(0.75, 0.95, shore) + bands * smoothstep(0.0, 0.35, shore) * 0.6, 0.0, 1.0);
	// The red channel of the normal map swings around 0.5: use it to tear the foam apart.
	// A coarse tear for the patches and a fine one for their lace.
	float tear = texture(normal_a, world_xz * 0.11 + wind_field.xy * TIME * 0.01).r * 0.55
			+ texture(normal_b, world_xz * 0.73 - wind_field.xy * TIME * 0.02).g * 0.45;
	foam *= smoothstep(0.47, 0.56, tear) * foam_strength;
	bool river = flow_length > 0.0;
	// How far a stretch of river is, for the eye: 0 near, 1 across the plain.
	float distant = 0.0;
	vec2 along = vec2((UV.x - 0.5) * flow_width, UV.y);
	vec2 velocity = vec2(0.0);
	if (river) {
		vec4 flow = texture(flow_map, vec2(UV.x, UV.y / flow_length));
		float fall = COLOR.r;
		velocity = (flow.rg * 2.0 - 1.0) * 2.0 * flow_speed * (1.0 + 2.0 * fall);
		// Threads of foam drawn out along the current, thick behind stones and on the falls.
		float lace = carried(normal_a, along, velocity, vec2(0.55, 0.16)).r * 0.6
				+ carried(normal_b, along, velocity, vec2(1.3, 0.45)).g * 0.4;
		// The channels of a normal map stay close to 0.5: spread them before the cut.
		lace = (lace - 0.5) * 3.0 + 0.5;
		// Far away the threads are thinner than a pixel and break into dashes: their mean.
		float far = clamp(fwidth(UV.y) * 1.6 - 0.15, 0.0, 1.0);
		lace = mix(lace, 0.5, far);
		float wanted = clamp(flow.b + smoothstep(0.25, 0.9, fall), 0.0, 1.0);
		float threads = smoothstep(0.66 - wanted * 0.3, 0.74 - wanted * 0.24, lace);
		foam = max(foam, threads * mix(0.4, 0.95, wanted));
		// A fall stays one white sheet from any distance.
		// Never a flat white stripe: the sheet thins and thickens as it slides.
		float slide = carried(normal_a, along, velocity, vec2(0.2, 0.07)).g;
		foam = max(foam, smoothstep(0.3, 0.9, fall) * far * clamp(0.4 + (slide - 0.5) * 3.0, 0.1, 0.65));
		// From across the plain the whole course would be one white scratch: only short falls
		// stay white, with water between them.
		float away = smoothstep(15.0, 55.0, -VERTEX.z);
		float steps = smoothstep(0.1, 0.8, sin(UV.y * 0.8 + sin(UV.y * 0.23) * 2.0));
		foam *= mix(1.0, 0.12 + 0.6 * steps * smoothstep(0.2, 0.6, fall), away);
		col = mix(col, shallow_color * 0.8, away * 0.6);
		distant = away;
		// Darker and paler bands slide with the water, so the current reads even where it is calm.
		col = mix(col, shallow_color * 1.5, smoothstep(0.5, 0.75, lace) * 0.3);
	}
	col = mix(col, foam_color, foam);

	vec3 rings = step_rings(world_xz);
	col = mix(col, foam_color, clamp(rings.z * 0.16, 0.0, 0.26));
	vec3 ring_tilt = (VIEW_MATRIX * vec4(-rings.x * 0.12, 0.0, -rings.y * 0.12, 0.0)).xyz;
	NORMAL = normalize(NORMAL + ring_tilt);

	vec2 uv = world_xz * wave_scale;
	vec3 na;
	vec3 nb;
	if (river) {
		na = carried(normal_a, along, velocity, vec2(0.3, 0.14)).rgb;
		nb = carried(normal_b, along, velocity, vec2(0.7, 0.4)).rgb;
		// Where the two patterns cross the light gathers: thin bright threads, only in the sun.
		float net = 1.0 - clamp(abs(na.x + nb.y - 1.0) * 13.0, 0.0, 1.0);
		col += caustic_color * net * net * caustics * (1.0 - foam) * (1.0 - distant) * (1.0 - 0.6 * deep);
	} else {
		na = texture(normal_a, uv + wind_field.xy * length(wave_dir_a) * TIME).rgb;
		nb = texture(normal_b, uv * 1.7 + vec2(-wind_field.y, wind_field.x) * length(wave_dir_b) * TIME).rgb;
	}
	NORMAL_MAP = normalize(mix(na, nb, 0.5));
	NORMAL_MAP_DEPTH = wave_strength * clamp(wind_field.z, 0.5, 1.8);

#ifdef WATER_MIRROR
	// Ripples from the two normal maps break the mirror into painted strokes.
	vec2 ripple = (na.xy + nb.xy - 1.0) * reflection_ripple * clamp(wind_field.z, 0.5, 1.8);
	vec3 up = normalize(NORMAL + TANGENT * ripple.x + BINORMAL * ripple.y);
	vec3 ray = reflect(-VIEW, up);
#endif
	if (swell_lean > 0.0) {
		// At a low angle the backs of the waves are hidden and the eye meets only the sides that
		// lean towards it: they give back the sky higher up, not the pale haze of the horizon.
		vec3 sky_up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
		float high = clamp(dot(VIEW, sky_up), 0.0, 1.0);
		NORMAL = normalize(NORMAL + (VIEW - sky_up * high) * swell_lean * (1.0 - high));
	}
	float mirror = 0.0;
	// Where a bank or a house stands in the mirror there is no sky to give back.
	float banks = 0.0;
	vec3 seen = vec3(0.0);
#ifdef WATER_MIRROR
	// Foam hides the mirror: do not pay for the march under it.
	if (reflection_strength > 0.0 && FRONT_FACING && foam < 0.95) {
		vec4 hit = reflection(VERTEX, ray, PROJECTION_MATRIX, INV_PROJECTION_MATRIX);
		// Water gives back little when one looks down into it and nearly all of it at a low angle.
		float grazing = pow(1.0 - clamp(dot(up, VIEW), 0.0, 1.0), 1.6);
		mirror = hit.a * reflection_strength * mix(0.16, 1.0, grazing) * (1.0 - foam);
		banks = hit.a * reflection_strength;
		seen = hit.rgb;
		// Crowns that fade are drawn after the copy of the screen was taken: it is black where they
		// stand. There the water keeps its own dark colour, which is what shows under a tree.
		mirror *= smoothstep(0.0, 0.012, max(seen.r, max(seen.g, seen.b)));
	}
#endif

	// From far off the sky and the sun on the thin course drew it as one white scratch.
	// The ground is a grid of one metre: on a steep bank its triangles cut the water in straight
	// lines. The water line wanders over the first centimetres and leaves wet ground behind it.
	float line = 1.0;
	if (!river) {
		// Long slow bays: the fine tear of the foam would leave spots on flat mud.
		float bay = moon_noise(world_xz * 1.3) * 0.7 + moon_noise(world_xz * 3.7 + 5.0) * 0.3;
		line = smoothstep(0.0, wet_rim, column - wet_rim * 0.78 * smoothstep(0.25, 0.75, bay));
	}
	mirror *= (1.0 - distant) * mix(0.35, 1.0, line);
	ALBEDO = col * (1.0 - mirror);
	EMISSION = seen * mirror;
	ROUGHNESS = mix(roughness, 1.0, max(foam, distant));
	SPECULAR = sky_shine * (1.0 - distant) * (1.0 - banks) * mix(0.35, 1.0, line);
	if (glitter > 0.0 && sun_glint.w > 0.0) {
		vec3 to_eye = CAMERA_POSITION_WORLD - (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float toward = dot(normalize(-to_eye.xz), normalize(sun_glint.xz + vec2(1e-4)));
		// Over 1 the light is a land's own moon: it also lays a broken silver road on the sea.
		float moon = step(1.0, sun_glint.w);
		float shine = sun_glint.w - moon;
		// The swell of the two maps and one finer ripple, enough to break the path into sparks.
		vec2 fine = texture(normal_b, uv * 17.0 - wind_field.xy * TIME * 0.05).xy - 0.5;
		vec2 tilt = ((na.xy + nb.xy - 1.0) * 0.4 + fine * 0.6) * clamp(wind_field.z, 0.5, 1.8);
		EMISSION += glitter_color * glitter * shine * 5.0 * (1.0 - foam) * (1.0 - banks)
				* sun_facets(tilt, to_eye, length(to_eye));
		if (moon > 0.0) {
			// Short strokes of light across the road, irregular like brush marks.
			vec2 at = vec2(world_xz.x * 0.45, world_xz.y * 1.5 + sin(world_xz.x * 0.23) * 2.0);
			float strokes = moon_noise(at + vec2(TIME * 0.35, TIME * 0.6))
					* moon_noise(at * 0.47 - vec2(TIME * 0.2, TIME * 0.31) + 17.0);
			float road = pow(max(toward, 0.0), 120.0) * smoothstep(12.0, 45.0, length(to_eye));
			EMISSION += vec3(0.5, 0.64, 0.86) * shine * road * smoothstep(0.22, 0.52, strokes) * 0.9;
		}
	}
	float body = mix(alpha_shallow, alpha_deep, deep);
	body *= mix(edge_alpha, 1.0, smoothstep(0.0, shore_fade, foam_depth));
	// The ribbon of a river thins out at its own edges.
	float rim_fade = 1.0;
	if (river) {
		// The course swells and pinches as it runs, or it reads as a pipe of one width.
		float bank = 0.74 + 0.18 * sin(UV.y * 1.7) * sin(UV.y * 0.53 + 2.0)
				+ 0.08 * sin(UV.y * 4.3 + UV.x * 2.0);
		rim_fade = smoothstep(bank, bank - 0.2, abs(UV.x - 0.5) * 2.0);
	}
	float cover = clamp(body + foam, 0.0, 1.0) * line;
	// The last centimetres are a film that wets the bed and thins out to nothing; it breathes by a
	// few millimetres, so the edge creeps on flat mud instead of jumping.
	float creep = 0.006 * sin(TIME * 0.7 + tear * 7.0);
	float film = 1.0;
	if (!river) {
		film = max(smoothstep(0.0, 0.03, column + creep), foam * smoothstep(0.0, 0.01, column + creep));
	}
#ifdef WATER_MIRROR
	// The bed itself, bent by the ripples: never something that stands in front of the water.
	vec2 bend = (na.xy + nb.xy - 1.0) * refraction * clamp(depth, 0.0, 1.0) / max(-VERTEX.z * 0.35, 1.0);
	vec2 under = SCREEN_UV + bend;
	if (scene_z(under, INV_PROJECTION_MATRIX) > VERTEX.z) {
		under = SCREEN_UV;
	}
	float seen_through = (1.0 - cover) * (1.0 - mirror);
	EMISSION += textureLod(screen_texture, under, 0.0).rgb * SOAKED * seen_through;
	ALBEDO *= cover;
	ALPHA = film * rim_fade;
#else
	float veil = 1.0 - (1.0 - cover) * SOAKED;
	ALBEDO *= cover / veil;
	ALPHA = veil * film * rim_fade;
#endif
}
