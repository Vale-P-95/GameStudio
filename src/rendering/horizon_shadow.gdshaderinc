// Reads the horizon shadow map (see HorizonShadows): 1 = sunlit, 0 = shadow. The values are global,
// so that every material of a land reads the same map without being registered one by one;
// HorizonShadowMap.declare() must run before any shader that includes this file.
global uniform sampler2D hs_field : filter_linear, repeat_disable;
// Three maps, one per layer: height under which the sun is hidden, height over which all of it is
// seen, top and base of the shadow of the crowns. All relative to the ground of the cell.
global uniform sampler2DArray hs_maps : filter_nearest, repeat_disable;
// Distance of the crown that throws the shadow.
global uniform sampler2DArray hs_crown_far : filter_nearest, repeat_disable;
// xy toward the sun, z = tangent of its elevation, w = layer of its map.
global uniform vec4 hs_sun_new;
global uniform vec4 hs_sun_old;
// x = 1 in use, y = metres on the side of the field, z = fade from the old map to the new one.
global uniform vec4 hs_state;
// xy = metres from the eye over which the map takes over from Godot's shadow, z = how dark a crown
// is, w = half the penumbra of a crown per metre.
global uniform vec4 hs_look;

float hs_cell(ivec3 at, float over) {
	vec4 cell = texelFetch(hs_maps, at, 0);
	float lit = smoothstep(cell.r, max(cell.g, cell.r + 0.3), over);
	if (cell.b > cell.a) {
		float soft = clamp(texelFetch(hs_crown_far, at, 0).r * hs_look.w, 0.5, 8.0);
		float crown = smoothstep(-soft, soft, over - cell.a);
		crown *= 1.0 - smoothstep(-soft, soft, over - cell.b);
		lit *= 1.0 - crown * hs_look.z;
	}
	return lit;
}

// Light at `over` metres over the ground at `xz`. The cells are compared each by itself and
// blended after: heights blended before would draw a ring of false shadow around every crown.
// Nine cells with the weights of a quadratic spline: with four the edges show their steps.
float hs_one(vec4 sun, vec2 xz, float over) {
	int side = textureSize(hs_maps, 0).x;
	vec2 at = (xz / hs_state.y + 0.5) * float(side);
	ivec2 middle = clamp(ivec2(floor(at)), ivec2(1), ivec2(side - 2));
	vec2 off = clamp(at - vec2(middle) - 0.5, -0.5, 0.5);
	vec2 weight[3] = {0.5 * (0.5 - off) * (0.5 - off), 0.75 - off * off, 0.5 * (0.5 + off) * (0.5 + off)};
	int layer = int(sun.w + 0.5);
	float lit = 0.0;
	for (int y = 0; y < 3; y++) {
		for (int x = 0; x < 3; x++) {
			lit += weight[x].x * weight[y].y * hs_cell(ivec3(middle + ivec2(x, y) - 1, layer), over);
		}
	}
	// The spline blurs as wide as two cells: this gives the edge back, so that the shadows of two
	// trees side by side stay two.
	return smoothstep(0.18, 0.82, lit);
}

float hs_along(vec4 sun, vec3 pos, float skip, float bias) {
	// Leaving out the first metres = reading the same ray a little further toward the sun.
	vec2 xz = pos.xz + sun.xy * skip;
	if (any(greaterThan(abs(xz), vec2(hs_state.y * 0.5)))) {
		return 1.0;
	}
	float ground = textureLod(hs_field, xz / hs_state.y + 0.5, 0.0).r;
	return hs_one(sun, xz, pos.y + skip * sun.z - ground + bias);
}

// A point of a thing that stands on the ground. skip = metres of ray left out, or a crown would
// shade itself; bias = metres it is lifted, because a cell keeps the highest point of a roof.
float hs_lit(vec3 pos, float skip, float bias, float from_eye) {
	if (hs_state.x < 0.5 || from_eye <= hs_look.x) {
		return 1.0;
	}
	float lit = hs_along(hs_sun_new, pos, skip, bias);
	if (hs_state.z < 1.0) {
		lit = mix(hs_along(hs_sun_old, pos, skip, bias), lit, hs_state.z);
	}
	return mix(1.0, lit, smoothstep(hs_look.x, hs_look.y, from_eye));
}

// The ground itself and what grows on it. Its height is not asked: far away the terrain is drawn
// with fewer points and would sink under its own shadow.
float hs_lit_ground(vec2 xz, float from_eye) {
	if (hs_state.x < 0.5 || from_eye <= hs_look.x
			|| any(greaterThan(abs(xz), vec2(hs_state.y * 0.5)))) {
		return 1.0;
	}
	float lit = hs_one(hs_sun_new, xz, 0.1);
	if (hs_state.z < 1.0) {
		lit = mix(hs_one(hs_sun_old, xz, 0.1), lit, hs_state.z);
	}
	return mix(1.0, lit, smoothstep(hs_look.x, hs_look.y, from_eye));
}
