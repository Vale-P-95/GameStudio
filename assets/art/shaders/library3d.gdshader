// Material of the 3D library (assets/art/environments/library3d/): world (or object) triplanar
// with parallax occlusion, the storybook three-tone light, broad colour variation that keeps a
// wall from reading as one flat tone from far away, and an optional cover (moss, snow, sand,
// leaves) that settles in the crevices and on what faces up.
shader_type spatial;
render_mode cull_back;


// The three tones of the storybook light (storybook_ramp.gdshaderinc), plus a smooth share of the
// angle of the light: a pure ramp gives every lit face one tone and wipes the relief out.
uniform vec3 shadow_tint : source_color = vec3(0.60, 0.56, 0.74);
uniform vec3 mid_tint : source_color = vec3(0.98, 0.95, 0.90);
uniform vec3 light_tint = vec3(1.26, 1.19, 1.05);
uniform float relief_light : hint_range(0.0, 1.0) = 0.65;

uniform sampler2D albedo_height : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_rough : filter_linear_mipmap_anisotropic, repeat_enable;
// horizon maps: the relief throws its own shadow (0 = off, no texture needed)
uniform sampler2D shade_low : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform sampler2D shade_high : filter_linear_mipmap, repeat_enable, hint_default_black;
uniform float shade_strength : hint_range(0.0, 1.0) = 0.0;
uniform float tile_m = 2.0;
uniform float depth_m : hint_range(0.0, 0.5) = 0.05;
uniform bool object_space = false;
// also multiplied by the vertex colour (white when the mesh has none): one tone per stone or board
uniform vec3 tint : source_color = vec3(1.0);
uniform float normal_strength : hint_range(0.0, 3.0) = 1.0;
// relief gets stronger with distance, to make up for the detail the mipmaps average away
uniform float far_boost : hint_range(0.0, 2.0) = 0.7;
uniform float macro_amount : hint_range(0.0, 1.0) = 0.35;
uniform float macro_m = 7.0;
// from afar, patches of the surface read another part of the tile, so the repetition breaks
uniform float far_break : hint_range(0.0, 1.0) = 1.0;
uniform float wet : hint_range(0.0, 1.0) = 0.0;
// march steps per tile of sideways slide
uniform float march_density = 90.0;
uniform float parallax_from = 14.0;
uniform float parallax_to = 24.0;

group_uniforms cover;
uniform float cover_amount : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D cover_albedo_height : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cover_normal_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float cover_tile_m = 2.0;
// 1: only on faces that look up; 0: everywhere, crevices first
uniform float cover_upward : hint_range(0.0, 1.0) = 0.8;
group_uniforms;

varying vec3 at;
varying vec3 face;
// written by fragment() for light(): the horizons here and the axes of the texture, in view space
varying vec4 rise_low;
varying vec4 rise_high;
varying vec3 sun_u;
varying vec3 sun_v;
varying vec3 sun_up;

// Which part of the relief the sun reaches: horizon maps, tangents towards k * 45 degrees in uv.
float reached(vec3 to_light) {
	vec3 l = vec3(dot(to_light, sun_u), dot(to_light, sun_v), dot(to_light, sun_up));
	float flat_len = max(length(l.xy), 1e-4);
	float a = fract(atan(l.y, l.x + 1e-5) / TAU + 1.0) * 8.0;
	int k = int(a) & 7;
	int n = (k + 1) & 7;
	float t = mix(k < 4 ? rise_low[k] : rise_high[k - 4], n < 4 ? rise_low[n] : rise_high[n - 4], fract(a));
	return smoothstep(-0.10, 0.10, (l.z - t * flat_len) * inversesqrt(1.0 + t * t));
}

void light() {
	float facing = dot(NORMAL, LIGHT);
	float own = shade_strength > 0.0 ? mix(1.0, reached(LIGHT), shade_strength) : 1.0;
	// The shadow of the sun fades between two finished tones: through the bands its soft edge would
	// come out as two hard steps, with the grain of the shadow map on them.
	float seen = LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION;
	float lit = clamp(facing * 0.72 + 0.28, 0.0, 1.0) * seen * own;
	vec3 tone = mix(shadow_tint, mid_tint, smoothstep(0.10, 0.32, lit));
	tone = mix(tone, light_tint, smoothstep(0.48, 0.78, lit));
	if (LIGHT_IS_DIRECTIONAL) {
		tone = mix(shadow_tint, tone, ATTENUATION);
	}
	tone *= mix(1.0, 0.36 + 0.62 * clamp(facing, 0.0, 1.0) * own, relief_light);
	float reach = LIGHT_IS_DIRECTIONAL ? 1.0 : clamp(ATTENUATION * 4.0, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * tone * reach * (1.0 / PI);
}

void vertex() {
	if (object_space) {
		// metres along the object's own axes, whatever its scale
		vec3 scale = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
		at = VERTEX * scale;
		face = NORMAL / scale;
	} else {
		at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		face = MODEL_NORMAL_MATRIX * NORMAL;
	}
}

float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.1, 0.17, 0.13));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = smoothstep(vec3(0.0), vec3(1.0), fract(x));
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Parallax occlusion: the texture coordinate where the view ray meets the relief. The number of
// steps follows how far the ray slides sideways inside the relief, not the angle, so a shallow
// surface seen from above costs two or three reads. One mip for the whole march.
vec2 march(vec2 uv, vec3 view_ts, float lod, float strength) {
	vec2 slide = -view_ts.xy / max(view_ts.z, 0.25) * (depth_m / tile_m) * strength;
	int steps = clamp(int(ceil(length(slide) * march_density)), 2, 24);
	float ds = 1.0 / float(steps);
	float sa = 0.0;
	float ga = 1.0 - textureLod(albedo_height, uv, lod).a;  // gap between the ray and the relief
	if (ga <= 0.004) {
		return uv;
	}
	float sb = 0.0;
	float gb = ga;
	for (int i = 1; i <= steps; i++) {
		sb = ds * float(i);
		gb = 1.0 - sb - textureLod(albedo_height, uv + slide * sb, lod).a;
		if (gb <= 0.0) {
			break;
		}
		sa = sb;
		ga = gb;
	}
	// one more read where the straight line between the two sides would meet, then the line again
	float s = mix(sa, sb, clamp(ga / max(ga - gb, 1e-4), 0.0, 1.0));
	float g = 1.0 - s - textureLod(albedo_height, uv + slide * s, lod).a;
	if (g > 0.0) {
		s = mix(s, sb, clamp(g / max(g - gb, 1e-4), 0.0, 1.0));
	} else {
		s = mix(sa, s, clamp(ga / max(ga - g, 1e-4), 0.0, 1.0));
	}
	return uv + slide * s;
}

void fragment() {
	vec3 n = normalize(face);
	vec3 w = pow(abs(n), vec3(6.0));
	w /= w.x + w.y + w.z;
	mat3 to_world = object_space ? mat3(normalize(MODEL_MATRIX[0].xyz), normalize(MODEL_MATRIX[1].xyz), normalize(MODEL_MATRIX[2].xyz)) : mat3(1.0);
	vec3 camera = object_space
			? transpose(to_world) * (INV_VIEW_MATRIX[3].xyz - MODEL_MATRIX[3].xyz)
			: INV_VIEW_MATRIX[3].xyz;
	vec3 view = normalize(camera - at);
	float dist = length(VERTEX);
	// no marching at a grazing angle to the mesh itself, where it only smears
	float pom = (1.0 - smoothstep(parallax_from, parallax_to, dist)) * smoothstep(0.08, 0.45, dot(view, n));
	float strength = normal_strength * (1.0 + far_boost * smoothstep(6.0, 30.0, dist));
	vec3 dpx = dFdx(at);
	vec3 dpy = dFdy(at);

	float swap = far_break * smoothstep(7.0, 16.0, dist) * smoothstep(0.44, 0.56, noise(at / (tile_m * 1.7) + 11.0));

	vec3 colour = vec3(0.0);
	float height = 0.0;
	float rough = 0.0;
	vec3 bent = vec3(0.0);
	float most = 0.0;
	rise_low = vec4(0.0);
	rise_high = vec4(0.0);
	sun_u = vec3(1.0, 0.0, 0.0);
	sun_v = vec3(0.0, 1.0, 0.0);
	sun_up = vec3(0.0, 0.0, 1.0);
	for (int axis = 0; axis < 3; axis++) {
		float weight = w[axis];
		if (weight < 0.01) {
			continue;
		}
		float side = n[axis] < 0.0 ? -1.0 : 1.0;
		vec3 t = axis == 0 ? vec3(0.0, 0.0, -side) : (axis == 1 ? vec3(1.0, 0.0, 0.0) : vec3(side, 0.0, 0.0));
		vec3 v = axis == 1 ? vec3(0.0, 0.0, side) : vec3(0.0, -1.0, 0.0);
		vec3 up = vec3(0.0);
		up[axis] = side;
		vec2 uv = vec2(dot(at, t), dot(at, v)) / tile_m;
		vec2 dx = vec2(dot(dpx, t), dot(dpx, v)) / tile_m;
		vec2 dy = vec2(dot(dpy, t), dot(dpy, v)) / tile_m;
		if (pom > 0.0 && depth_m > 0.0) {
			vec2 size = vec2(textureSize(albedo_height, 0));
			float lod = max(0.5 * log2(max(abs(dx.x * dy.y - dx.y * dy.x) * size.x * size.y, 1e-9)), 0.0);
			uv = march(uv, vec3(dot(view, t), dot(view, v), dot(view, up)), lod, pom);
		}
		if (shade_strength > 0.0 && weight > most) {
			most = weight;
			rise_low = textureGrad(shade_low, uv, dx, dy);
			rise_high = textureGrad(shade_high, uv, dx, dy);
			rise_low *= rise_low * 2.0;
			rise_high *= rise_high * 2.0;
			mat3 to_view = mat3(VIEW_MATRIX) * to_world;
			sun_u = to_view * t;
			sun_v = to_view * v;
			sun_up = to_view * up;
		}
		vec4 ah = textureGrad(albedo_height, uv, dx, dy);
		vec4 nr = textureGrad(normal_rough, uv, dx, dy);
		if (swap > 0.0) {
			// along the courses only on walls, so the rows of bricks and boards stay level
			vec2 other = uv + (axis == 1 ? vec2(0.37, 0.61) : vec2(0.43, 0.0));
			ah = mix(ah, textureGrad(albedo_height, other, dx, dy), swap);
			nr = mix(nr, textureGrad(normal_rough, other, dx, dy), swap);
		}
		vec3 m = nr.xyz * 2.0 - 1.0;
		m.xy *= strength;
		m = normalize(m);
		colour += ah.rgb * weight;
		height += ah.a * weight;
		rough += nr.a * weight;
		bent += (t * m.x - v * m.y + up * m.z) * weight;
	}
	bent = normalize(bent);

	// broad, slow changes of tone and warmth: what the eye still reads from across the square
	float broad = noise(at / macro_m) * 0.65 + noise(at / (macro_m * 0.31) + 7.0) * 0.35;
	vec3 warmth = mix(vec3(0.84, 0.86, 0.95), vec3(1.13, 1.07, 0.93), smoothstep(0.3, 0.7, broad));
	colour *= tint * COLOR.rgb * mix(vec3(1.0), warmth, macro_amount);

	if (cover_amount > 0.0) {
		// planar from above on flat faces, along the wall on the upright ones
		vec2 uv = abs(n.y) > 0.6 ? at.xz : vec2(at.x + at.z, -at.y);
		uv /= cover_tile_m;
		vec4 ah = texture(cover_albedo_height, uv);
		vec4 nr = texture(cover_normal_rough, uv);
		float up_here = (object_space ? (to_world * bent) : bent).y;
		float lie = mix(1.0, smoothstep(0.15, 0.85, up_here), cover_upward);
		float patch_noise = noise(at * 0.9 + 31.0) * 0.6 + noise(at * 4.0) * 0.4;
		float level = cover_amount * lie * 1.9 - (height - ah.a * 0.5) - patch_noise * 0.7;
		float covered = smoothstep(-0.05, 0.12, level) * step(0.001, lie);
		colour = mix(colour, ah.rgb, covered);
		rough = mix(rough, nr.a, covered);
		vec3 soft = nr.xyz * 2.0 - 1.0;
		bent = normalize(mix(bent, normalize(n + vec3(soft.x, 0.0, -soft.y) * 0.6), covered * 0.75));
	}

	ALBEDO = colour * mix(1.0, 0.6, wet);
	ROUGHNESS = mix(rough, 0.12 + rough * 0.25, wet);
	SPECULAR = mix(0.3, 0.6, wet);
	// the joints stay dim under the sky too
	AO = mix(0.45, 1.0, smoothstep(0.05, 0.65, height));
	AO_LIGHT_AFFECT = 0.35;
	NORMAL = normalize((VIEW_MATRIX * vec4(to_world * bent, 0.0)).xyz);
}
