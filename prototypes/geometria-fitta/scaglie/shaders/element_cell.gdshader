shader_type spatial;
render_mode cull_disabled;
// One element with the outline of a painted cell. It wears the very paint of the host: flat, it cannot
// be told from the skin; as it grows, the painted relief becomes a real one.

const int CONTROLS = 16;
const float MOST_RADIUS = 2.0;

uniform sampler2D still : filter_nearest, repeat_disable;
uniform sampler2D outline : filter_nearest, repeat_disable;
uniform sampler2D host_colour : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D host_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D host_rough : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D patch_colour : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D patch_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform bool has_rough_map = false; // red: shade, green: roughness
uniform float base_roughness = 0.7;
// Sizes are fractions of the element: height of the edge at the root and at the tip, bulge.
uniform vec3 rise = vec3(0.03, 0.12, 0.05);
uniform float edge_from = 0.72; // share of the radius where the edge starts to fall
uniform vec4 rings = vec4(0.45, 0.78, 0.92, 1.0); // radii of the four rings of the mesh
uniform float sink = 0.03; // depth of the rim under the skin
uniform float flex = 1.0; // 1 = moulded on the skin, 0 = a stiff board
uniform float paint_relief_left = 0.45; // painted relief that stays at the rim when the real one is there
uniform float gap_shade = 0.25; // shade in the gap beside a raised edge
uniform vec4 level_tint = vec4(0.0);

varying flat vec4 uv_frame;
varying flat vec3 uv_root; // z: 2 = on the sheet of patches, less = tint of the host there
varying flat vec4 form; // height of growth and lift, half sizes over the mean size
varying vec3 place; // across, along (half sizes), share of the radius

vec2 lattice(int k) { // the k-th point around the border of the square, -4..4
	int side = k / 4;
	float s = float((k % 4) * 2 - 4);
	return side == 0 ? vec2(s, -4.0) : (side == 1 ? vec2(4.0, s) : (side == 2 ? vec2(-s, 4.0) : vec2(-4.0, -s)));
}

float top(float s, float along, float lift) {
	float body = 1.0 - smoothstep(edge_from, 1.0, s);
	return lift * (body * mix(rise.x, rise.y, along * 0.5 + 0.5) + rise.z * (1.0 - s * s));
}

// Place of a point of the lattice: across, along (half sizes), height (sizes), share of the radius.
vec4 spot(float radius[CONTROLS], float ground[CONTROLS], vec2 c, float grown, float lift, float raised) {
	int ring = int(max(abs(c.x), abs(c.y)) + 0.5);
	if (ring == 0) {
		return vec4(0.0, 0.0, raised + grown * top(0.0, 0.0, lift) - (1.0 - grown) * sink, 0.0);
	}
	vec2 b = c * 4.0 / float(ring);
	float around = b.y < -3.99 ? b.x + 4.0 : (b.x > 3.99 ? 12.0 + b.y : (b.y > 3.99 ? 20.0 - b.x : 28.0 - b.y));
	int k0 = int(floor(around * 0.5 + 1e-3)) % CONTROLS;
	int k1 = (k0 + 1) % CONTROLS;
	float part = fract(around * 0.5 + 1e-3);
	vec2 rim = mix(normalize(lattice(k0)) * radius[k0], normalize(lattice(k1)) * radius[k1], part);
	float skin = mix(ground[k0], ground[k1], part);
	float s = rings[ring - 1];
	vec2 at = rim * s;
	// A soft element is moulded on the skin (a bowl through its middle), a stiff one is a flat board.
	float under = raised + (skin - raised) * mix(s, s * s, flex);
	float high = under + grown * top(s, at.y, lift) - (1.0 - grown) * sink;
	return vec4(at, ring == 4 ? skin - sink : high, s);
}

void vertex() {
	float grown = COLOR.r;
	float morph = COLOR.g;
	float lift = COLOR.b;
	float radius[CONTROLS];
	float ground[CONTROLS];
	int id = int(COLOR.a + 0.5);
	ivec2 cell = ivec2(id % 256, id / 256);
	vec4 a = texelFetch(still, ivec2(cell.x * 2, cell.y), 0);
	vec4 b = texelFetch(still, ivec2(cell.x * 2 + 1, cell.y), 0);
	for (int i = 0; i < 4; i++) {
		vec4 r = texelFetch(outline, ivec2(cell.x * 8 + i, cell.y), 0) * MOST_RADIUS;
		vec4 h = (texelFetch(outline, ivec2(cell.x * 8 + 4 + i, cell.y), 0) * 255.0 - 127.5) / 127.5;
		for (int j = 0; j < 4; j++) {
			radius[i * 4 + j] = r[j];
			ground[i * 4 + j] = h[j];
		}
	}
	uv_root = vec3(a.xy, b.w);
	uv_frame = vec4(a.zw, b.xy);
	vec2 halves = INSTANCE_CUSTOM.xy; // half sizes over the mean size
	form = vec4(grown, lift, halves);
	vec4 p = spot(radius, ground, VERTEX.xz, grown, lift, b.z);
	if (morph > 0.0) {
		vec4 q = (spot(radius, ground, CUSTOM0.xy, grown, lift, b.z) + spot(radius, ground, CUSTOM0.zw, grown, lift, b.z)) * 0.5;
		p = mix(p, q, morph);
	}
	place = p.xyw;
	VERTEX = vec3(p.x * halves.x, p.z, p.y * halves.y);
	NORMAL = vec3(0.0, 1.0, 0.0);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 at = uv_root.xy + uv_frame.xy * place.x + uv_frame.zw * place.y;
	bool own = uv_root.z > 1.5;
	vec3 skin = own ? texture(patch_colour, at).rgb : texture(host_colour, at).rgb * uv_root.z;
	vec2 bump = own ? texture(patch_normal, at).rg : texture(host_normal, at).rg;
	bump = bump * 2.0 - 1.0;
	float up = sqrt(max(1.0 - dot(bump, bump), 0.05));
	// From the frame of the uv to the element: the map says how high the paint climbs along u and against v.
	vec2 u = uv_frame.xz / form.zw;
	vec2 v = uv_frame.yw / form.zw;
	vec2 painted = -(bump.x * normalize(u) - bump.y * normalize(v)) / up;

	float grown = form.x;
	float lift = form.y;
	float s = place.z;
	float r = max(length(place.xy) / max(s, 0.05), 0.05);
	vec2 out_ward = place.xy / max(length(place.xy), 1e-4);
	float t = clamp((s - edge_from) / (1.0 - edge_from), 0.0, 1.0);
	float fall = -6.0 * t * (1.0 - t) / (1.0 - edge_from) * mix(rise.x, rise.y, place.y * 0.5 + 0.5);
	vec2 slope = out_ward / r * (fall - 2.0 * rise.z * s);
	slope.y += (1.0 - t * t * (3.0 - 2.0 * t)) * (rise.y - rise.x) * 0.5;
	slope *= grown * lift / form.zw;
	float rim = smoothstep(edge_from - 0.1, edge_from + 0.1, s);
	slope += painted * mix(1.0, paint_relief_left, rim * grown);
	// normalize() here because the frame is stretched as the skin is.
	vec3 x = normalize(TANGENT);
	vec3 z = normalize(BINORMAL);
	NORMAL = normalize(normalize(FRONT_FACING ? NORMAL : -NORMAL) - x * slope.x - z * slope.y);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = mix(skin, level_tint.rgb, level_tint.a);
	AO = 1.0 - gap_shade * grown * smoothstep(0.85, 1.0, s);
	ROUGHNESS = base_roughness;
	if (has_rough_map && !own) {
		vec3 more = texture(host_rough, at).rgb;
		AO *= more.r;
		ROUGHNESS *= more.g;
	}
}
