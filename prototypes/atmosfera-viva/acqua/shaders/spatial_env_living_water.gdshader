// PROTOTYPE - NOT FOR PRODUCTION
// Painted water driven by the LivingWater simulation: the storybook look of the game's water
// (depth colours, foam bands, screen space mirror, three slow waves) plus simulated ripples and
// wakes drawn as paint strokes, lace foam that thins as it fades, and caustics on the bed.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform sampler2D lw_surface : filter_linear, repeat_disable;
uniform sampler2D lw_detail : filter_linear, repeat_disable;
uniform sampler2D lw_bed : filter_linear, repeat_disable;
uniform vec4 lw_bed_rect = vec4(-16.0, -16.0, 32.0, 32.0);
// Window origin xz and side length in metres.
uniform vec3 lw_window = vec3(-16.0, -16.0, 32.0);

group_uniforms colours;
uniform vec3 deep_color : source_color = vec3(0.21, 0.36, 0.37);
uniform vec3 shallow_color : source_color = vec3(0.50, 0.66, 0.60);
uniform vec3 foam_color : source_color = vec3(0.90, 0.93, 0.87);
uniform vec3 sky_color : source_color = vec3(0.80, 0.85, 0.83);
uniform vec3 ink_color : source_color = vec3(0.09, 0.17, 0.20);
uniform vec3 caustic_color : source_color = vec3(1.0, 0.93, 0.70);
group_uniforms surface;
uniform float depth_fade = 1.4;
uniform float alpha_shallow : hint_range(0.0, 1.0) = 0.22;
uniform float alpha_deep : hint_range(0.0, 1.0) = 0.90;
// Visual exaggeration of the simulated height and slope.
uniform float height_scale = 1.2;
uniform float slope_scale = 2.2;
uniform float stroke_strength : hint_range(0.0, 1.0) = 0.85;
uniform float caustic_strength : hint_range(0.0, 2.0) = 0.75;
uniform float wave_height : hint_range(0.0, 1.0) = 0.25;
uniform float water_time = 0.0;
uniform vec2 sun_dir = vec2(-0.6, -0.8);
uniform float reflection_strength : hint_range(0.0, 1.0) = 0.9;

uniform sampler2D depth_texture : hint_depth_texture, filter_linear;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;

varying vec3 world_pos;

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0)), f.x), f.y);
}

// Distance to the border between two cells: the net of lace foam and of calm caustics.
float cells(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	float first = 8.0;
	float second = 8.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 g = vec2(float(x), float(y));
			vec2 o = vec2(hash(i + g), hash(i + g + 17.3));
			float d = length(g + o - f);
			if (d < first) {
				second = first;
				first = d;
			} else if (d < second) {
				second = d;
			}
		}
	}
	return second - first;
}

vec2 window_uv(vec2 xz) {
	return (xz - lw_window.xy) / lw_window.z;
}

// 1 inside the simulated window, fading to 0 at its border.
float window_fade(vec2 uv) {
	vec2 edge = min(uv, 1.0 - uv);
	return smoothstep(0.0, 0.07, min(edge.x, edge.y));
}

void add_wave(vec2 p, float turn, float len, float amp, inout float h, inout vec2 grad) {
	vec2 dir = vec2(cos(turn), sin(turn));
	float k = 6.2831853 / len;
	float phase = dot(p, dir) * k - water_time * sqrt(9.8 * k) * 0.6;
	h += sin(phase) * amp;
	grad += dir * cos(phase) * amp * k;
}

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = 0.0;
	vec2 grad = vec2(0.0);
	add_wave(world_pos.xz, 0.0, 9.0, 0.03, h, grad);
	add_wave(world_pos.xz, 0.9, 6.0, 0.02, h, grad);
	add_wave(world_pos.xz, -1.2, 3.5, 0.01, h, grad);
	vec2 uv = window_uv(world_pos.xz);
	float sim = textureLod(lw_surface, uv, 0.0).r * window_fade(uv);
	VERTEX.y += h * wave_height + sim * height_scale;
	world_pos.y += h * wave_height + sim * height_scale;
}

float scene_z(vec2 uv, mat4 inv_projection) {
	vec4 view = inv_projection * vec4(uv * 2.0 - 1.0, textureLod(depth_texture, uv, 0.0).r, 1.0);
	return view.z / view.w;
}

// Screen space mirror, as in the game's water shader.
vec4 mirror_march(vec3 origin, vec3 ray, mat4 projection, mat4 inv_projection) {
	vec3 p = origin;
	float stride = 0.4;
	for (int i = 0; i < 20; i++) {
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
			if (abs(scene_z(uv, inv_projection) - q.z) < 0.2 + stride * 0.15) {
				vec2 edge = smoothstep(vec2(0.0), vec2(0.08), uv)
						* smoothstep(vec2(0.0), vec2(0.08), 1.0 - uv);
				return vec4(textureLod(screen_texture, uv, 0.0).rgb, edge.x * edge.y);
			}
		}
		stride *= 1.23;
	}
	return vec4(0.0);
}

void fragment() {
	vec2 xz = world_pos.xz;
	vec2 uv = window_uv(xz);
	float inside = window_fade(uv);
	vec4 sim = texture(lw_surface, uv) * inside;
	vec4 more = texture(lw_detail, uv) * inside;
	vec2 slope = sim.gb * slope_scale;
	float curvature = more.r;
	float foam_density = sim.a;
	vec2 bed_uv = (xz - lw_bed_rect.xy) / lw_bed_rect.zw;
	float column = texture(lw_bed, bed_uv).r;

	vec4 view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	view.xyz /= view.w;
	vec3 behind_pos = (INV_VIEW_MATRIX * vec4(view.xyz, 1.0)).xyz;
	float along_view = max(VERTEX.z - view.z, 0.0);
	float below = max(world_pos.y - behind_pos.y, 0.0);
	float depth = max(min(along_view, below * 1.8), 0.0);
	float deep = smoothstep(0.0, 1.0, depth / depth_fade);
	// A soft, slow mottling: the wash of a watercolour, never one flat fill.
	float wash = noise(xz * 0.45 + water_time * 0.03) * 0.65 + noise(xz * 1.6 - water_time * 0.05) * 0.35;
	vec3 col = mix(shallow_color, deep_color, deep) * (0.9 + wash * 0.2);

	// Paint strokes: the side of a wave toward the light is paler, the far side darker, and
	// the crests and troughs get a thin pale line and a thin ink line.
	float steep = length(slope);
	float lit = dot(slope, normalize(sun_dir)) * 3.5 + more.a * 0.6;
	float brush = (noise(xz * vec2(7.0, 11.0)) - 0.5) * 0.35;
	col = mix(col, sky_color, smoothstep(0.09, 0.24, lit + brush * 0.3) * 0.6 * stroke_strength);
	col = mix(col, ink_color, smoothstep(0.09, 0.3, -lit + brush * 0.3) * 0.6 * stroke_strength);
	float crest = smoothstep(0.4, 0.8, -curvature + brush * 0.5) * smoothstep(0.015, 0.06, steep);
	float trough = smoothstep(0.5, 1.1, curvature + brush * 0.5);
	col = mix(col, foam_color, crest * 0.65 * stroke_strength);
	col = mix(col, ink_color, trough * 0.45 * stroke_strength);

	// Foam: dense foam is a solid daub, thinning foam opens into lace and then into flecks.
	// The pattern is pulled along by the drift in two alternating phases.
	float phase_a = fract(water_time * 0.5);
	float phase_b = fract(water_time * 0.5 + 0.5);
	vec2 warp = vec2(noise(xz * 2.3), noise(xz * 2.3 + 31.0)) * 0.5 - slope * 0.25;
	float net_a = cells((xz - more.gb * (phase_a - 0.5) * 1.2) * 4.2 + warp);
	float net_b = cells((xz - more.gb * (phase_b - 0.5) * 1.2) * 4.2 + warp + 7.0);
	float net = mix(net_a, net_b, abs(1.0 - 2.0 * phase_a));
	float patchy = noise(xz * 5.0) * 0.16;
	float lace = 1.0 - smoothstep(foam_density * 0.75 - 0.08, foam_density * 0.75 + 0.02, net + patchy);
	lace *= smoothstep(0.18, 0.5, foam_density);
	float foam = max(lace * 0.7, smoothstep(0.65, 0.95, foam_density - patchy));

	// Shore: a waterline that runs up and down with the simulated waves, and thin painted
	// bands further out, torn into patches.
	float torn = noise(xz * 3.1 + vec2(water_time * 0.08, 0.0));
	float reach = column + sim.r * 2.5 + (torn - 0.5) * 0.09;
	float shore = 1.0 - clamp(reach / 0.3, 0.0, 1.0);
	float line = smoothstep(0.78, 0.9, shore);
	float bands = smoothstep(0.55, 0.95, sin((shore * 1.7 + water_time * 0.16) * 6.2831853))
			* smoothstep(0.05, 0.4, shore) * smoothstep(0.42, 0.62, noise(xz * 1.7 - water_time * 0.04));
	foam = clamp(max(foam, max(line * 0.8, bands * 0.55)), 0.0, 1.0);
	col = mix(col, foam_color * (0.93 + 0.1 * noise(xz * 14.0)), foam);

	vec3 normal_world = normalize(vec3(-slope.x, 1.0, -slope.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(normal_world, 0.0)).xyz);

	vec2 ripple = vec2(noise(xz * 1.9 + water_time * 0.2), noise(xz * 1.9 - water_time * 0.17 + 9.0)) - 0.5;
	vec3 bent = normalize(vec3(-slope.x * 0.9 + ripple.x * 0.07, 1.0, -slope.y * 0.9 + ripple.y * 0.07));
	vec3 up = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	float facing = clamp(dot(up, VIEW), 0.0, 1.0);
	float grazing = pow(1.0 - facing, 3.0);
	col = mix(col, sky_color, grazing * 0.45 * (1.0 - foam));
	vec4 hit = vec4(0.0);
	if (reflection_strength > 0.0 && FRONT_FACING && foam < 0.95) {
		hit = mirror_march(VERTEX, reflect(-VIEW, up), PROJECTION_MATRIX, INV_PROJECTION_MATRIX);
	}
	float mirror = hit.a * reflection_strength * mix(0.75, 0.3, facing) * (1.0 - foam);

	float opacity = mix(alpha_shallow, alpha_deep, deep) * smoothstep(0.0, 0.06, depth + foam * 0.06);
	opacity = max(opacity, foam);

	// Caustics on whatever lies under the water: light gathers under the convex parts of the
	// surface. Read where the sun ray that lands there came through.
	vec3 caustic = vec3(0.0);
	if (below > 0.01) {
		vec2 entry = behind_pos.xz + sun_dir * below * 0.45;
		vec2 entry_uv = window_uv(entry);
		float focus = -texture(lw_detail, entry_uv).r * window_fade(entry_uv);
		float gathered = smoothstep(0.18, 1.4, focus);
		vec2 bend = texture(lw_surface, entry_uv).gb * window_fade(entry_uv);
		vec2 q = entry * 2.6 + bend * below * 9.0;
		q += vec2(noise(q * 0.7 + water_time * 0.25), noise(q * 0.7 - water_time * 0.2 + 5.0)) * 0.9;
		float calm = 1.0 - smoothstep(0.02, 0.16, cells(q + water_time * 0.12));
		float fade = smoothstep(0.02, 0.16, below) * (1.0 - smoothstep(0.5, 1.7, below));
		caustic = caustic_color * (gathered * 0.8 + calm * 0.2) * fade * caustic_strength;
	}
	vec3 behind = textureLod(screen_texture, SCREEN_UV, 0.0).rgb;
	// Water tints what it covers, then the caustics brighten it.
	behind *= mix(vec3(1.0), shallow_color * 1.7, smoothstep(0.0, 0.5, depth));
	behind += behind * caustic * 2.2 + caustic * 0.08;

	float cover = opacity * (1.0 - mirror);
	ALBEDO = col * cover;
	EMISSION = behind * (1.0 - opacity) + hit.rgb * mirror
			+ caustic * (opacity - foam) * 0.22 * step(0.0, opacity - foam);
	ROUGHNESS = mix(0.09, 1.0, foam);
	SPECULAR = 0.35 * (1.0 - foam);
	ALPHA = 1.0;
}
