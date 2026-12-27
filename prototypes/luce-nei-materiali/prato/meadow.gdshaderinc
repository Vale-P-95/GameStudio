// PROTOTYPE - NOT FOR PRODUCTION
// A meadow as matter that light crosses. Everything runs in the vertex stage: no textures.
//
// Over a point at height h of a meadow H metres high there are still
//   area(h) = 1.3 * leaf_area * exp(-3.35 h / H)
// square metres of blade per square metre of ground. A ray that climbs with sine `climb` crosses
//   depth = G(direction) * area / climb                                       (Monsi and Saeki 1953)
// where G is the share of blade that faces the ray. The numbers are fitted on rays through the real
// triangles of GrassMeshes (misure/).

// Blades are thin ribbons, turned every way around an axis: one of them shows (2/pi) * sin(angle to
// the axis). `spread` is how far the axes stray from `axis`, 1/3 = every way: G is then 0.52.
float meadow_facing(vec3 way, vec3 axis, float spread) {
	float along = dot(way, axis);
	return 0.6366 * sqrt(max(1.0 - spread - (1.0 - 3.0 * spread) * along * along, 0.0));
}

// Blade area over a point `h` metres up, per square metre of ground.
float meadow_above(float h, float top, float leaf_area) {
	return 1.3 * leaf_area * exp(-3.35 * h / top);
}

// How fast a ray gains height over a sloping ground, `grade` = rise of the ground along x and z.
// Close to the horizon a flat endless meadow would be black: rays that low find its edges.
float meadow_climb(vec3 way, vec2 grade) {
	return max(way.y - dot(grade, way.xz), 0.07);
}

// Chance that a point the eye SEES is in the sun. Eye and sun rays that run close together share
// their holes (Kuusk 1985): with the sun at our back we see no shadows, against it we see them all.
// `apart` = metres between the two rays where they leave the grass; `clump` = size of the holes.
float meadow_sunlit(float to_sun, float to_eye, float apart, float clump) {
	return exp(-max(to_sun - sqrt(to_sun * to_eye) * clump / (clump + apart), 0.0));
}

// One blade, both ways, from the colour of its paint (= a thick pile of blades), Kubelka-Munk.
void meadow_blade(vec3 paint, float thickness, out vec3 back, out vec3 through) {
	vec3 p = clamp(paint, vec3(0.01), vec3(0.95));
	vec3 e = exp((p - 1.0 / p) * 0.5 * thickness);
	vec3 p2 = p * p;
	vec3 share = 1.0 / (vec3(1.0) - p2 * e * e);
	through = (vec3(1.0) - p2) * e * share;
	back = p * (vec3(1.0) - e * e) * share;
}

// Sunlight that has already bounced, mean of the two sides of a blade (sun = 1 on a plane that
// faces it). The equation of light spreading through a layer, s'' = k^2 s - source * exp(-K area):
// the beam dies with K, what bounces with k = sqrt(1 - kept), kept = what a blade does not eat.
// Pale channels sink deeper than dark ones: this is where depth takes its colour. The three
// constants (0.35, 0.615, 0.67) are fitted: 0.01 off on average, and no more light than
// comes in up to 2 square metres of blade (1.05 times on an endless meadow at noon).
vec3 meadow_bounced(float area, float facing, float climb, vec3 kept) {
	float beam = facing / climb;
	vec3 k = 0.67 * sqrt(vec3(1.0) - kept);
	// Where the two run at the same pace the formula is 0 / 0.
	k = mix(k, vec3(beam - 0.004), lessThan(abs(k - vec3(beam)), vec3(0.004)));
	vec3 rise = (beam + 0.615) / (k + vec3(0.615)) * exp(-k * area) - vec3(exp(-beam * area));
	return 0.35 * facing * kept * rise / (beam * beam - k * k);
}

// Light of an even sky on a blade under `area` of others, 1 in the open.
vec3 meadow_sky(float area, vec3 kept) {
	return exp(-1.37 * area * sqrt(vec3(1.0) - kept));
}

// Forward lobe of thin matter, mean 1 over the sphere (Schlick's Henyey-Greenstein).
float meadow_lobe(float toward, float k) {
	float d = 1.0 - k * toward;
	return (1.0 - k * k) / (d * d);
}
