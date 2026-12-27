// PROTOTYPE - NOT FOR PRODUCTION
shader_type spatial;
render_mode cull_disabled;
// One element with the outline of a painted cell. It wears the very paint of the host: flat, it cannot
// be told from the skin; as it grows, the painted relief becomes a real one. The pictures of its own keep
// the lines the painter drew apart from the paint, so they fade while the real borders rise.

const int CONTROLS = 16;
const float MOST_RADIUS = 2.0;
const float GRAIN_LINES = 7.0; // fine ridges in a radian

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
uniform vec4 cover = vec4(1.0, 1.0, 1.0, 0.0); // size over the cell: root, tip, sides; width lost at the tip
uniform vec2 keel = vec2(0.0, 0.22); // height and half width of the ridge along the middle
uniform float grain = 0.0; // height of the fine ridges that fan out to the tip
uniform float tone = 0.0; // most difference of lightness between two elements
uniform vec4 level_tint = vec4(0.0);

varying flat vec4 uv_frame;
varying flat vec3 uv_root; // z: 2 = on the sheet of patches, less = tint of the host there
varying flat vec4 form; // height of growth and lift, half sizes over the mean size
varying vec3 place; // across, along (half sizes), share of the radius
varying vec2 on_skin; // the same place once the element covers its neighbours
varying vec2 lean; // slope of the skin under it, against the plane of the element
varying flat float own_tone;

vec2 lattice(int k) { // the k-th point around the border of the square, -4..4
	int side = k / 4;
	float s = float((k % 4) * 2 - 4);
	return side == 0 ? vec2(s, -4.0) : (side == 1 ? vec2(4.0, s) : (side == 2 ? vec2(-s, 4.0) : vec2(-4.0, -s)));
}

float top(float s, float along, float lift) {
	float body = 1.0 - smoothstep(edge_from, 1.0, s);
	return lift * (body * mix(rise.x, rise.y, along * 0.5 + 0.5) + rise.z * (1.0 - s * s));
}

float ridge(vec2 at, float s) {
	float a = at.x / keel.y;
	return keel.x * exp(-a * a) * (1.0 - s * s) * smoothstep(-1.0, 0.2, at.y);
}

// How much wider and longer the element is than its cell, at this point of it.
vec2 covering(vec2 at, float grown) {
	float wide = cover.z * (1.0 - cover.w * smoothstep(0.2, 1.0, at.y));
	return mix(vec2(1.0), vec2(wide, mix(cover.x, cover.y, smoothstep(-0.15, 0.15, at.y))), grown);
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
	// Where it reaches past its cell the bowl goes on.
	float reach = s * length(at * covering(at, grown)) / max(length(at), 1e-5);
	float bowl = reach < 1.0 ? reach * reach : reach;
	float under = raised + (skin - raised) * mix(reach, bowl, flex);
	float high = under + grown * (top(s, at.y, lift) + lift * ridge(at, s)) - (1.0 - grown) * sink;
	return vec4(at, ring == 4 ? under - sink : high, s);
}

void vertex() {
	float grown = COLOR.r;
	float morph = COLOR.g;
	float lift = COLOR.b;
	float radius[CONTROLS];
	float ground[CONTROLS];
	int id = int(COLOR.a + 0.5);
	ivec2 cell = ivec2(id % 256, id / 256);
	vec4 a = texelFetch(still, ivec2(cell.x * 4, cell.y), 0);
	vec4 b = texelFetch(still, ivec2(cell.x * 4 + 1, cell.y), 0);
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
	place = p.xyw;
	on_skin = p.xy * covering(p.xy, grown);
	if (morph > 0.0) {
		vec4 qa = spot(radius, ground, CUSTOM0.xy, grown, lift, b.z);
		vec4 qb = spot(radius, ground, CUSTOM0.zw, grown, lift, b.z);
		place = mix(place, (qa.xyw + qb.xyw) * 0.5, morph);
		on_skin = mix(on_skin, (qa.xy * covering(qa.xy, grown) + qb.xy * covering(qb.xy, grown)) * 0.5, morph);
		p.z = mix(p.z, (qa.z + qb.z) * 0.5, morph);
	}
	vec4 bend = texelFetch(still, ivec2(cell.x * 4 + 2, cell.y), 0);
	float along = texelFetch(still, ivec2(cell.x * 4 + 3, cell.y), 0).x;
	vec2 at = on_skin * halves;
	lean = vec2(2.0 * bend.x * at.x + bend.y * at.y + bend.w, 2.0 * bend.z * at.y + bend.y * at.x + along);
	own_tone = fract(sin(float(id) * 12.9898) * 43758.5453) * 2.0 - 1.0;
	VERTEX = vec3(on_skin.x * halves.x, p.z, on_skin.y * halves.y);
	NORMAL = vec3(0.0, 1.0, 0.0);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float grown = form.x;
	float lift = form.y;
	float s = place.z;
	vec2 at = uv_root.xy + uv_frame.xy * on_skin.x + uv_frame.zw * on_skin.y;
	bool own = uv_root.z > 1.5;
	float rim = smoothstep(edge_from - 0.1, edge_from + 0.1, s);
	vec3 skin;
	vec2 bump;
	if (own) {
		// Alpha: what the painter multiplied the colour by (half = 1), and where he raised a border.
		vec4 colour = texture(patch_colour, at);
		vec4 relief = texture(patch_normal, at);
		skin = colour.rgb * mix(pow(colour.a * 2.0, 2.2), 1.0 + tone * own_tone, grown);
		bump = (relief.rg * 2.0 - 1.0) * (1.0 - relief.a * grown);
	} else {
		skin = texture(host_colour, at).rgb * uv_root.z;
		bump = (texture(host_normal, at).rg * 2.0 - 1.0) * mix(1.0, paint_relief_left, rim * grown);
	}
	float up = sqrt(max(1.0 - dot(bump, bump), 0.05));
	// From the frame of the uv to the element: the map says how high the paint climbs along u and against v.
	vec2 u = uv_frame.xz / form.zw;
	vec2 v = uv_frame.yw / form.zw;
	vec2 painted = -(bump.x * normalize(u) - bump.y * normalize(v)) / up;

	float r = max(length(place.xy) / max(s, 0.05), 0.05);
	vec2 out_ward = place.xy / max(length(place.xy), 1e-4);
	float t = clamp((s - edge_from) / (1.0 - edge_from), 0.0, 1.0);
	float fall = -6.0 * t * (1.0 - t) / (1.0 - edge_from) * mix(rise.x, rise.y, place.y * 0.5 + 0.5);
	vec2 slope = out_ward / r * (fall - 2.0 * rise.z * s);
	slope.y += (1.0 - t * t * (3.0 - 2.0 * t)) * (rise.y - rise.x) * 0.5;
	slope.x -= 2.0 * place.x / (keel.y * keel.y) * ridge(place.xy, s);
	// Fine ridges that fan out from the root, as horn grows.
	float fan = atan(place.x, place.y + 1.9);
	float seen = 1.0 - smoothstep(0.15, 0.5, fwidth(fan) * GRAIN_LINES * 2.3);
	float turns = fan * GRAIN_LINES * TAU + own_tone * 9.0;
	float ridges = cos(turns + 1.7 * sin(place.y * 5.0 + own_tone * 20.0)) + 0.6 * cos(turns * 2.3 + 1.1 * sin(place.y * 9.0));
	slope.x += grain * GRAIN_LINES * TAU * ridges * seen * smoothstep(-0.4, 0.6, place.y) * (1.0 - t);
	slope *= grown * lift / (form.zw * covering(place.xy, grown));
	// The skin under it bends away from the plane of the element.
	slope += lean + painted;
	// normalize() here because the frame is stretched as the skin is.
	vec3 x = normalize(TANGENT);
	vec3 z = normalize(BINORMAL);
	NORMAL = normalize(normalize(FRONT_FACING ? NORMAL : -NORMAL) - x * slope.x - z * slope.y);
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ALBEDO = mix(skin, level_tint.rgb, level_tint.a);
	float shade = smoothstep(0.85, 1.0, s);
	if (cover.y > 1.0) {
		// The tip lies free on the next row; the root and the flanks are in the shade of the row above.
		shade = max(shade * (1.0 - smoothstep(-0.1, 0.5, place.y)), 1.0 - smoothstep(-0.75, -0.1, place.y));
	}
	AO = 1.0 - gap_shade * grown * shade;
	AO_LIGHT_AFFECT = cover.y > 1.0 ? 0.6 : 0.0;
	ROUGHNESS = base_roughness;
	if (has_rough_map && !own) {
		vec3 more = texture(host_rough, at).rgb;
		AO *= more.r;
		ROUGHNESS *= more.g;
	}
}
