// The sea of the new harbour of The Narrows, as close as it gets to true water: it takes colour from
// the metres of water the light goes through, shows the bed bent by the ripples, gives back the sky
// by the angle one looks at it from, and its swell turns to the beach, rises, breaks and leaves foam
// that wears out. The swell comes from a map (harbour_waves.gdshaderinc), the rest is worked out here.
shader_type spatial;
render_mode cull_disabled, depth_draw_always;

#include "res://assets/art/shaders/wind.gdshaderinc"
#include "res://assets/art/shaders/harbour_waves.gdshaderinc"
// Toward the sun (xyz) and how hard it shines (w), set by DayNightCycle.
global uniform vec4 sun_glint;

uniform sampler2D depth_texture : hint_depth_texture, filter_linear;
uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D ripples_a : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D ripples_b : hint_normal, filter_linear_mipmap, repeat_enable;
// Cells with bright walls: the lace of the foam and the net of light on the bed.
uniform sampler2D lace : filter_linear_mipmap, repeat_enable;

// Share of each colour lost in a metre of water: red goes first.
uniform vec3 absorption = vec3(0.42, 0.075, 0.055);
// What the water itself sends back when it is deep.
uniform vec3 body_color : source_color = vec3(0.075, 0.17, 0.165);
// How quickly that covers the bed (share for each metre).
uniform float murk = 0.75;
uniform vec3 foam_color : source_color = vec3(0.93, 0.96, 0.95);
uniform float ripple_strength : hint_range(0.0, 1.0) = 0.8;
uniform float refraction = 0.05;
uniform float caustics : hint_range(0.0, 3.0) = 1.1;
uniform float reflections : hint_range(0.0, 1.0) = 1.0;
// How far every point is from the nearest wall, rock or post that stands in the water (m), with the
// first corner (x, z) and the side (m) of that map. Without a map nothing stands in the way.
uniform sampler2D edge_map : filter_linear, repeat_disable, hint_default_white;
uniform vec2 edge_corner = vec2(0.0);
uniform float edge_side = 0.0;
// How much the water moves against what stands in it.
uniform float lapping : hint_range(0.0, 2.0) = 1.0;

// Where feet and other things broke the surface (WaterRippleField): x, z, age (s), strength.
uniform vec4 ripples[12];
uniform int ripple_count = 0;
// Things afloat that rock and push the water away: x, z, radius (m), how hard they push.
uniform vec4 floats[4];
uniform int float_count = 0;
// Waves made by what moves in the water near who plays (StirredWater): slope, height, foam, with the
// first corner (x, z) and the side (m) of that square; side 0: there are none.
uniform sampler2D stirred : filter_linear, repeat_disable, hint_default_black;
uniform vec2 stirred_corner = vec2(0.0);
uniform float stirred_side = 0.0;
// How hard it rains on the water.
uniform float rain : hint_range(0.0, 1.0) = 0.0;

varying vec2 at_rest;
varying float lifted;
// For the lights: the surface with its finest ripples, how rough it is below that, and the foam.
varying vec3 glint_normal;
varying float glint_width;
varying float foamy;

// Four short waves on the back of the swell: heading from the wind (rad), length and height (m).
const vec3 CHOP[4] = vec3[](
	vec3(0.25, 7.3, 0.022), vec3(-0.6, 4.7, 0.014), vec3(0.95, 3.1, 0.009), vec3(-1.3, 2.1, 0.006)
);

float chop(vec2 at, float share, out vec2 slope) {
	vec2 wind = normalize(wind_field.xy + vec2(0.0001));
	float height = 0.0;
	slope = vec2(0.0);
	for (int i = 0; i < 4; i++) {
		vec2 way = mat2(vec2(cos(CHOP[i].x), sin(CHOP[i].x)), vec2(-sin(CHOP[i].x), cos(CHOP[i].x))) * wind;
		float k = WAVE_TAU / CHOP[i].y;
		float angle = k * dot(way, at) - sqrt(9.81 * k) * water_time + float(i) * 1.7;
		float high = CHOP[i].z * share * wind_field.z;
		height += high * sin(angle);
		slope += way * (high * k * cos(angle));
	}
	return height;
}

// How much of the short waves is left: they need water under them, and rocks keep the wind off.
float chop_share(vec4 here) {
	return smoothstep(0.02, 0.9, sea_level - here.a) * mix(0.35, 1.0, clamp(here.g, 0.0, 1.0));
}

// Rings of water at a point: slope (xy) and the foam that the blow leaves in the middle (z). A ring
// is a few crests that widen at half a metre a second, longer and lower as they go.
vec3 rings_at(vec2 at) {
	vec3 sum = vec3(0.0);
	for (int i = 0; i < ripple_count; i++) {
		vec4 ring = ripples[i];
		vec2 away = at - ring.xy;
		float far = length(away);
		float reach = 0.06 + 0.62 * pow(ring.z, 0.85);
		float width = 0.09 + 0.11 * ring.z;
		float band = (far - reach) / width;
		if (far < 0.001 || band > 2.6 || far > 2.0) {
			continue;
		}
		float left = 1.0 - clamp(ring.z / 2.0, 0.0, 1.0);
		// The crests stand in a packet: sharp in front, a longer tail behind.
		float packet = exp(-band * band * (band > 0.0 ? 1.6 : 0.42));
		float lower = ring.w * left * left / (1.0 + far * 2.2);
		sum.xy += away / far * cos(band * 3.6) * packet * lower;
		sum.z += ring.w * smoothstep(0.2 + ring.z * 0.16, 0.02, far) * exp(-ring.z * 2.4);
	}
	return sum;
}

vec4 stirred_at(vec2 at) {
	vec2 inside = (at - stirred_corner) / max(stirred_side, 0.001);
	if (stirred_side <= 0.0 || any(lessThan(inside, vec2(0.0))) || any(greaterThan(inside, vec2(1.0)))) {
		return vec4(0.0);
	}
	return textureLod(stirred, inside, 0.0);
}

vec2 floats_at(vec2 at) {
	vec2 slope = vec2(0.0);
	for (int i = 0; i < float_count; i++) {
		vec2 away = at - floats[i].xy;
		float far = max(length(away) - floats[i].z, 0.0);
		if (far < 4.0) {
			slope += normalize(away + 0.0001) * cos(8.0 * far - 8.86 * water_time) * exp(-far * 0.9) * floats[i].w;
		}
	}
	return slope;
}

vec3 dice(vec3 of) {
	vec3 p = fract(of * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

// Slope of the rings of the drops: three or four thin crests each, gone in less than a second. One
// drop at a time falls in each square, and its rings end before the sides of it.
vec2 drops_at(vec2 at) {
	const float SQUARE = 0.7;
	vec2 slope = vec2(0.0);
	for (int i = 0; i < 3; i++) {
		vec2 spot = at / SQUARE + vec2(0.37, 0.71) * float(i);
		vec2 square = floor(spot);
		float beat = water_time * 1.25 + dice(vec3(square, float(i))).x * 7.0;
		vec3 drop = dice(vec3(square + float(i) * 17.0, floor(beat)));
		if (drop.z > rain) {
			continue;
		}
		float age = fract(beat);
		vec2 away = (spot - square - 0.36 - drop.xy * 0.28) * SQUARE;
		float far = length(away);
		float band = (far - 0.02 - 0.2 * age) / 0.022;
		slope += away / max(far, 0.001) * cos(band * 1.9) * exp(-band * band * (band > 0.0 ? 0.5 : 0.09))
				* (1.0 - age) * (1.0 - age);
	}
	return slope;
}

float edge_at(vec2 at) {
	return textureLod(edge_map, (at - edge_corner) / edge_side, 0.0).r;
}

// What the water does against a wall, a rock or a post: every crest that hits it throws back a packet
// of short waves, and bursts into a little foam. Slope (xy) and foam (z).
vec3 lapping_at(vec2 at, vec4 here, float turns) {
	vec2 inside = (at - edge_corner) / max(edge_side, 0.001);
	if (edge_side <= 0.0 || any(lessThan(inside, vec2(0.0))) || any(greaterThan(inside, vec2(1.0)))) {
		return vec3(0.0);
	}
	float far = edge_at(at);
	if (far > 4.5) {
		return vec3(0.0);
	}
	const float NEAR = 0.2;
	vec2 out_way = vec2(edge_at(at + vec2(NEAR, 0.0)) - edge_at(at - vec2(NEAR, 0.0)),
			edge_at(at + vec2(0.0, NEAR)) - edge_at(at - vec2(0.0, NEAR)));
	out_way /= max(length(out_way), 0.02);
	// Not every stretch of wall answers alike, nor every wave.
	float uneven = 0.35 + 1.3 * textureLod(ripples_b, at * 0.09 + floor(turns) * 0.19, 1.0).g;
	float power = lapping * smoothstep(0.03, 0.5, sea_level - here.a) * clamp(here.g, 0.12, 1.0) * uneven;
	// The packet leaves the wall when the crest gets there and goes off at half the speed of its waves.
	float since_short = fract(turns - far / (0.62 * period));
	float since_long = fract(turns - far / (0.95 * period));
	float short_wave = cos(7.0 * far - 8.29 * water_time) * exp(-far * 1.1) * (0.25 + exp(-since_short * 3.5));
	float long_wave = cos(3.0 * far - 5.42 * water_time) * exp(-far * 0.5) * (0.2 + exp(-since_long * 3.0));
	vec2 slope = out_way * (short_wave * 0.34 + long_wave * 0.19) * power;
	// The crest piles up against what stops it, and the trough sucks the water back down along it.
	slope -= out_way * exp(-far * 3.2) * cos(turns * WAVE_TAU) * 0.4 * power;
	float burst = exp(-fract(turns) * 2.6) * smoothstep(0.0, 0.03, fract(turns));
	return vec3(slope, exp(-far * 4.5) * burst * power);
}

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	at_rest = world.xz;
	vec4 here = sea_at(at_rest);
	float turns;
	vec2 slope;
	lifted = swell_height(at_rest, here, turns) + chop(at_rest, chop_share(here), slope);
	lifted += stirred_at(at_rest).z;
	VERTEX.y += lifted;
}

float scene_z(vec2 uv, mat4 inv_projection) {
	vec4 view = inv_projection * vec4(uv * 2.0 - 1.0, textureLod(depth_texture, uv, 0.0).r, 1.0);
	return view.z / view.w;
}

// What stands in the mirror: rgb, and in a how sure we are. The first step is a different share of a
// stride in every pixel, so that long strides leave a fine grain and not stairs.
vec4 mirrored(vec3 from, vec3 ray, float grain, mat4 projection, mat4 inv_projection, float height_px) {
	float stride = 0.15;
	vec3 p = from + ray * stride * grain;
	vec2 hidden = vec2(-1.0);
	float gone = 0.0;
	float outside = 0.0;
	for (int i = 0; i < 24; i++) {
		p += ray * stride;
		vec4 clip = projection * vec4(p, 1.0);
		if (clip.w <= 0.0) {
			break;
		}
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		// What stands past the sides is guessed from the last column of the picture: a wall goes on.
		vec2 past = max(abs(uv - 0.5) - 0.5, 0.0) / vec2(0.35, 0.3);
		if (uv.y < 0.0 || max(past.x, past.y) >= 1.0) {
			break;
		}
		uv = clamp(uv, vec2(0.002), vec2(0.998));
		float seen_z = scene_z(uv, inv_projection);
		// What is nearer than the water itself stands between it and the eye: a tree on the cliff is not
		// in the mirror.
		if (seen_z > from.z + 0.5) {
			stride *= 1.28;
			continue;
		}
		float behind = seen_z - p.z;
		if (behind > 0.0 && behind < stride * 2.0 + 0.4) {
			vec3 q = p;
			float half_step = stride * 0.5;
			q -= ray * half_step;
			for (int j = 0; j < 5; j++) {
				vec4 c = projection * vec4(q, 1.0);
				uv = clamp(c.xy / c.w * 0.5 + 0.5, vec2(0.002), vec2(0.998));
				half_step *= 0.5;
				q += ray * (scene_z(uv, inv_projection) > q.z ? -half_step : half_step);
			}
			if (abs(scene_z(uv, inv_projection) - q.z) < 0.25 + stride * 0.2) {
				hidden = uv;
				outside = max(past.x, past.y);
				gone = distance(from, q);
				break;
			}
		}
		if (behind <= 0.0) {
			hidden = vec2(-1.0);
		} else if (hidden.x < 0.0) {
			hidden = uv;
			outside = max(past.x, past.y);
			gone = distance(from, p);
		}
		stride *= 1.28;
	}
	if (hidden.x < 0.0) {
		return vec4(0.0);
	}
	float sure = smoothstep(0.0, 0.07, hidden.y) * (1.0 - smoothstep(0.0, 1.0, outside));
	// The ripples too small to draw smear the picture, the more the farther its thing stands off.
	float smear = gone / max(gone - from.z, 0.1) * height_px * 0.012;
	return vec4(textureLod(screen_texture, hidden, clamp(log2(max(smear, 1.0)), 0.0, 4.0)).rgb, sure);
}

// The net of light that the ripples gather on the bed, seen where the sun reaches it. Every ripple is
// a lens: close under it the net is fine and sharp, deeper down wide and soft.
float light_net(vec2 bed, float depth) {
	vec2 slide = wind_field.xy * water_time * 0.035;
	float soft = clamp(depth * 0.9, 0.0, 3.5);
	float fine = min(texture(lace, bed * 0.31 + slide, soft).r, texture(lace, bed * 0.41 - slide * 0.8 + 0.37, soft).r);
	float wide = min(texture(lace, bed * 0.13 + slide * 0.5, soft).r,
			texture(lace, bed * 0.17 - slide * 0.4 + 0.61, soft).r);
	float net = pow(mix(fine, wide, smoothstep(0.4, 2.2, depth)), 2.2) * 3.2;
	return net * smoothstep(0.03, 0.4, depth) * exp(-depth * 0.4);
}

// Threads of foam (0-1): the lines where a fine noise turns over, bent by a broad one and drawn out
// along `flow` by the water that runs back. The noise starts again at every wave: `px` and `py`, how
// far apart two pixels are, keep that seam from showing as a line.
float threads_at(vec2 at, vec2 flow, float drawn, vec2 px, vec2 py) {
	vec2 bent = at + (textureGrad(ripples_a, at * 0.12, px * 0.12, py * 0.12).xy - 0.5) * 1.3
			+ (textureGrad(ripples_b, at * 0.43, px * 0.43, py * 0.43).xy - 0.5) * 0.4;
	float sum = 0.0;
	for (int i = 0; i < 4; i++) {
		vec2 spot = bent + flow * (float(i) - 1.5) * (0.03 + 0.17 * drawn);
		float broad = abs(textureGrad(ripples_b, spot * 0.37, px * 0.37, py * 0.37).x - 0.5);
		float thin = abs(textureGrad(ripples_a, spot * 1.31, px * 1.31, py * 1.31).y - 0.5);
		sum += (1.0 - smoothstep(0.0, 0.07, broad)) * 0.6 + (1.0 - smoothstep(0.0, 0.07, thin)) * 0.4;
	}
	return sum * 0.25;
}

void fragment() {
	vec3 world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float away = -VERTEX.z;
	vec4 here = sea_at(at_rest);

	// Slope of the swell from two points beside this one, of the short waves from their own sum.
	float turns;
	float unused;
	float step_m = 0.35 + away * 0.012;
	float high = swell_height(at_rest, here, turns);
	vec2 beside = vec2(step_m, 0.0);
	vec2 slope = vec2(
		swell_height(at_rest + beside.xy, sea_at(at_rest + beside.xy), unused) - high,
		swell_height(at_rest + beside.yx, sea_at(at_rest + beside.yx), unused) - high) / step_m;
	vec2 chop_slope;
	float open = chop_share(here);
	chop(at_rest, open, chop_slope);
	slope += chop_slope * smoothstep(160.0, 30.0, away);

	// Ripples of three sizes, carried by the wind. Far off they are finer than a pixel: what they
	// did to the picture goes into the roughness, or the sea would sparkle like sand.
	vec2 wind = wind_field.xy;
	vec2 across = vec2(-wind.y, wind.x);
	vec2 fine = texture(ripples_a, at_rest * 0.11 + wind * water_time * 0.045).xy
			+ texture(ripples_b, at_rest * 0.29 - (wind * 0.8 + across * 0.5) * water_time * 0.06).xy
			+ texture(ripples_a, at_rest.yx * 0.71 + (across - wind * 0.6) * water_time * 0.11).xy - 1.5;
	float breeze = clamp(wind_field.z, 0.4, 1.8) * mix(0.35, 1.0, open);
	vec3 lap = lapping_at(at_rest, here, turns);
	slope += lap.xy;
	float ripple = ripple_strength * breeze * (1.0 - 0.72 * smoothstep(12.0, 140.0, away));
	// What stands on the shore is mirrored by the broad waves: every small one would tear it to bits.
	vec2 broad = slope + fine * ripple * 0.4;
	slope += fine * ripple;
	vec3 rings = ripple_count > 0 && away < 45.0 ? rings_at(at_rest) : vec3(0.0);
	vec4 moved = stirred_at(at_rest);
	rings.xy = rings.xy * 0.55 + moved.xy;
	slope += rings.xy;
	broad += rings.xy;
	if (float_count > 0) {
		vec2 pushed = floats_at(at_rest);
		slope += pushed;
		broad += pushed;
	}
	float drops_seen = 0.0;
	if (rain > 0.0) {
		// Past some metres a ring is less than a pixel: there the rain only dulls the mirror.
		drops_seen = 1.0 - smoothstep(7.0, 16.0, away);
		vec2 drops = drops_seen > 0.0 ? drops_at(at_rest) * 0.55 * drops_seen : vec2(0.0);
		slope += drops;
		broad += drops * 0.6;
	}
	vec3 up = normalize(vec3(-slope.x, 1.0, -slope.y));
	vec3 normal = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	// Far waves show only the sides that lean to the eye.
	float facing = dot(normal, VIEW);
	normal = normalize(normal + VIEW * max(0.04 - facing, 0.0));
	NORMAL = normal;
	// Lights are so small that each crest shows its own: they see two finer ripples more. Far off those
	// are lost in a pixel, and widen the light instead.
	float close = 1.0 - smoothstep(6.0, 45.0, away);
	vec2 crisp = texture(ripples_b, at_rest * 1.9 + across * water_time * 0.16).xy
			+ texture(ripples_a, at_rest.yx * 3.7 - wind * water_time * 0.21).xy - 1.0;
	vec2 sharp = slope + crisp * ripple * 2.2 * close;
	glint_normal = normalize((VIEW_MATRIX * vec4(normalize(vec3(-sharp.x, 1.0, -sharp.y)), 0.0)).xyz);
	glint_width = mix(0.13, 0.022, close) * mix(0.6, 1.0, open);
	vec3 calm = normalize((VIEW_MATRIX * vec4(normalize(vec3(-broad.x, 1.0, -broad.y)), 0.0)).xyz);
	calm = normalize(calm + VIEW * max(0.04 - dot(calm, VIEW), 0.0));

	// The bed: how much water stands over it, and how much the light went through.
	float raw = textureLod(depth_texture, SCREEN_UV, 0.0).r;
	vec4 bed_view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw, 1.0);
	bed_view.xyz /= bed_view.w;
	vec3 bed = (INV_VIEW_MATRIX * vec4(bed_view.xyz, 1.0)).xyz;
	float column = max(world.y - bed.y, 0.0);
	vec2 bend = (VIEW_MATRIX * vec4(-broad.x, 0.0, -broad.y, 0.0)).xy * refraction
			* min(column, 1.5) * 6.0 / max(away, 2.0);
	vec2 under = SCREEN_UV + bend;
	float under_z = scene_z(under, INV_PROJECTION_MATRIX);
	if (under_z < VERTEX.z) {
		vec4 bent = INV_PROJECTION_MATRIX * vec4(under * 2.0 - 1.0, textureLod(depth_texture, under, 0.0).r, 1.0);
		bed_view.xyz = bent.xyz / bent.w;
		bed = (INV_VIEW_MATRIX * vec4(bed_view.xyz, 1.0)).xyz;
	} else {
		under = SCREEN_UV;
	}
	float depth = max(world.y - bed.y, 0.0);
	// Light bends down as it enters: its way is never much longer than the water is deep.
	float path = min(max(VERTEX.z - bed_view.z, 0.0), depth * 1.5);
	vec3 passed = exp(-absorption * (path + depth));
	float veil = exp(-murk * path);
	// A sun flat on the sea is thrown back by its surface: hardly any of it gets in.
	float gets_in = mix(0.12, 1.0, smoothstep(0.02, 0.5, sun_glint.y));
	vec3 seen = textureLod(screen_texture, under, 0.0).rgb;
	float sunny = clamp(sun_glint.w, 0.0, 1.0) * smoothstep(0.02, 0.5, sun_glint.y);
	vec2 lit_by = bed.xz + sun_glint.xz / max(sun_glint.y, 0.2) * depth;
	seen *= 1.0 + light_net(lit_by, depth) * caustics * sunny - 0.12 * caustics * sunny;

	// Foam: born along the front that breaks, it stays behind the crest, opens into lace and goes.
	// It does not break the same all along: thick here, a few threads there.
	vec2 px = dFdx(at_rest);
	vec2 py = dFdy(at_rest);
	// The front goes in lobes, and is already of the wave to come: if its foam changed where the crest
	// passes, that would show as a straight line along the beach.
	float lobes = textureGrad(ripples_b, at_rest * 0.17, px * 0.17, py * 0.17).g * 0.65
			+ textureGrad(ripples_a, at_rest * 0.55, px * 0.55, py * 0.55).r * 0.35 - 0.5;
	float phase = turns + lobes * 0.09;
	float wave = floor(phase + 0.1);
	float since = phase - wave;
	float age = max(since, 0.0);
	float front = smoothstep(-0.1, -0.01, since);
	float uneven = textureGrad(ripples_b, at_rest * 0.021 + wave * 0.37, px * 0.021, py * 0.021).r * 0.6
			+ textureGrad(ripples_a, at_rest * 0.075 + wave * 0.61, px * 0.075, py * 0.075).g * 0.4;
	float born = here.b * (since < 0.0 ? front : exp(-age * 2.6)) * smoothstep(0.38, 0.6, uneven);
	// The water that brought it up the beach runs back and draws it out toward the sea.
	vec2 shoreward = vec2(sea_at(at_rest + vec2(1.5, 0.0)).r - sea_at(at_rest - vec2(1.5, 0.0)).r,
			sea_at(at_rest + vec2(0.0, 1.5)).r - sea_at(at_rest - vec2(0.0, 1.5)).r);
	shoreward /= max(length(shoreward), 0.001);
	float bubbles = texture(ripples_b, at_rest * 1.7).r;
	float foam = 0.0;
	float thick = 1.0;
	if (born > 0.01) {
		// It starts slowly: pulled all at once, the threads would crowd into the grain of a plank.
		vec2 carried = at_rest - shoreward * (0.9 * sin(age * 3.6) - 0.9 * age) * smoothstep(0.0, 0.45, age);
		float threads = threads_at(carried, shoreward, age, px * 1.5, py * 1.5);
		// Fresh it is a lumpy roll, with hardly a hole; then only the threads are left, ever thinner.
		float lumps = 0.5 + (textureGrad(ripples_a, carried * 0.45, px * 0.45, py * 0.45).r - 0.5) * 1.6 + (bubbles - 0.5) * 1.2;
		float body = mix(threads, max(lumps, threads), exp(-age * 24.0));
		thick = clamp(0.42 + lumps * 0.42, 0.0, 1.0);
		foam = smoothstep(0.84 - born * 0.6, 1.34 - born * 0.56, body) * smoothstep(0.03, 0.25, born);
	}
	// A thin white hem where the sheet of water ends on the sand.
	float hem = (1.0 - smoothstep(0.004, 0.016, column)) * smoothstep(0.42, 0.62, bubbles * 0.6 + texture(ripples_a, at_rest * 0.31).g * 0.4);
	// Only on a beach: against a wall or a post it would be a chalk line that never moves.
	hem *= 1.0 - smoothstep(0.15, 0.4, sea_level - here.a);
	// White water where a foot went in: bubbles that part and are gone in a second.
	float churned = clamp(rings.z, 0.0, 1.0);
	float fizz = texture(lace, at_rest * 1.6 + fine * 0.08).r * 0.6 + bubbles * 0.5;
	foam = max(foam, smoothstep(1.0 - churned, 1.35 - churned * 0.6, fizz) * 0.85);
	// Where something goes through the water, finer: bubbles, and threads between them as they part.
	float churn = clamp(moved.w, 0.0, 1.0);
	if (churn > 0.02) {
		float fine_lace = texture(lace, at_rest * 4.3 + fine * 0.12).r * 0.45 + texture(lace, at_rest.yx * 1.9 - fine * 0.1).r * 0.25
				+ bubbles * 0.4;
		foam = max(foam, smoothstep(0.95 - churn * 0.65, 1.3 - churn * 0.55, fine_lace) * 0.65);
	}
	// Against a wall: froth that comes with the crest and is gone before the next.
	float froth = texture(lace, at_rest * 1.9 + fine * 0.1).r * 0.5 + bubbles * 0.5;
	foam = max(foam, smoothstep(0.92 - lap.z * 0.55, 1.12 - lap.z * 0.4, froth) * 0.7);
	foam = clamp(max(foam, hem * 0.5), 0.0, 1.0);
	foamy = foam;

	// The mirror, by the angle: two hundredths looking straight down, nearly all at a low angle.
	float looks = clamp(dot(normal, VIEW), 0.0, 1.0);
	float fresnel = 0.02 + 0.98 * pow(1.0 - looks, 5.0);
	fresnel *= 1.0 - 0.45 * smoothstep(20.0, 250.0, away);
	vec4 mirror = vec4(0.0);
	if (reflections > 0.0 && fresnel > 0.035 && foam < 0.9) {
		float grain = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		mirror = mirrored(VERTEX, reflect(-VIEW, calm), grain, PROJECTION_MATRIX, INV_PROJECTION_MATRIX,
				VIEWPORT_SIZE.y);
		mirror.a *= reflections;
	}
	float clear = 1.0 - foam;
	// Lit by the sun and the sky: the body of the water and the foam. Sent as it is: bed and mirror.
	// Under fresh foam the water is full of air, and milky.
	float milk = born * 0.22 * (1.0 - foam);
	ALBEDO = mix(body_color * (1.0 - veil), foam_color * thick, max(foam, milk));
	EMISSION = (seen * mix(0.35, 1.0, gets_in) * passed * veil * (1.0 - fresnel) + mirror.rgb * mirror.a * fresnel) * clear;
	ROUGHNESS = mix(mix(0.045, 0.2, smoothstep(8.0, 220.0, away)) + rain * 0.16 * (1.0 - drops_seen), 0.9, foam);
	METALLIC = 0.0;
	// 0.25 is the mirror of water (0.02). Where something stands in the mirror there is no sky.
	SPECULAR = 0.25 * (1.0 - mirror.a) * clear;
	// The last millimetres are a film that ends without a line.
	ALPHA = smoothstep(0.0, 0.018, column);
}

// Sun, moon and lanterns. The mirror of a light is not a disc: it is the sum of all the small slopes
// that turn it to the eye, so it stretches toward who looks and breaks into sparks.
void light() {
	float down = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	float high = (INV_VIEW_MATRIX * vec4(LIGHT, 0.0)).y;
	// A light flat on the sea hardly gets in: most is thrown back.
	float gets_in = mix(mix(0.12, 1.0, smoothstep(0.02, 0.5, high)), 1.0, foamy);
	DIFFUSE_LIGHT += down * gets_in * ATTENUATION * LIGHT_COLOR / PI;
	vec3 half_way = normalize(LIGHT + VIEW);
	float up = clamp(dot(glint_normal, half_way), 0.001, 1.0);
	float tilt = (1.0 - up * up) / (up * up);
	float width = glint_width * glint_width;
	float turned = exp(-tilt / width) / (PI * width * up * up * up * up);
	float grazing = max(clamp(dot(glint_normal, LIGHT), 0.0, 1.0), clamp(dot(glint_normal, VIEW), 0.0, 1.0));
	float bounce = 0.02 + 0.98 * pow(1.0 - clamp(dot(LIGHT, half_way), 0.0, 1.0), 5.0);
	float spark = turned * bounce * 0.25 / max(grazing, 0.12) * smoothstep(-0.02, 0.08, high);
	// Far away the sparks run together into a band: together they are as bright as one, not as all.
	float most = mix(4.0, 1.3, smoothstep(0.03, 0.1, glint_width));
	SPECULAR_LIGHT += min(spark, most) * (1.0 - foamy) * ATTENUATION * LIGHT_COLOR / PI;
}
