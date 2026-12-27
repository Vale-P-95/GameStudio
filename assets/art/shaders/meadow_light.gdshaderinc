// Light inside a meadow (LightInMatter): the grass as matter that the sun crosses, shared by the
// blades (meadow_grass) and by the ground under them (TerrainQuality). Everything here is meant
// for the vertex stage.
//
// Over a point `h` metres up in a meadow `top` metres high there are still
//     area(h) = 1.3 * leaf_area * exp(-3.35 h / top)
// square metres of blade per square metre of ground, and a ray that climbs with sine `climb`
// crosses the depth G * area / climb (Monsi and Saeki 1953), G = share of blade that faces it.
// The constants are fitted on rays through the real triangles of GrassMeshes.

// Direction to the sun or the moon, set by DayNightCycle: LIGHT does not exist in vertex().
global uniform vec4 sun_glint;

// How fast the blades thin out from the root to the top of the grass.
const float MEADOW_FALL = 3.35;
// How far the blades stray from their common axis: 0 all along it, 1/3 every way.
const float MEADOW_STRAY = 0.23;
// Slowest climb of a ray. Lower than this it finds the edges of the meadow, not more grass.
const float MEADOW_LOWEST = 0.07;
// Metres: the holes between tufts, which rays that run close together share.
const float MEADOW_HOLE = 0.075;
// Square metres of blade at a full pixel of the map of the meadow (MeadowMap.MOST_AREA).
const float MEADOW_MOST_AREA = 2.5;

// Share of blade that faces a ray: thin ribbons turned every way around `axis`.
float meadow_facing(vec3 way, vec3 axis) {
	float along = dot(way, axis);
	float wide = 1.0 - MEADOW_STRAY - (1.0 - 3.0 * MEADOW_STRAY) * along * along;
	return 0.6366 * sqrt(max(wide, 0.0));
}

// Blade area over a point `h` metres up, per square metre of ground.
float meadow_above(float h, float top, float leaf_area) {
	return 1.3 * leaf_area * exp(-MEADOW_FALL * max(h, 0.0) / top);
}

// Height a ray gains over a sloping ground per metre run; `grade` = rise of the ground along x, z.
float meadow_climb(vec3 way, vec2 grade) {
	return max(way.y - dot(grade, way.xz), MEADOW_LOWEST);
}

// Where the grass that shades a point stands, from its foot (m along x, z). The blades thin out
// upwards at an even pace, so the mean place of what a ray crosses is one step of that pace along
// it: one look there tells a road on the side of the sun from one on the other side.
vec2 meadow_toward(vec3 way, float climb, float top) {
	return way.xz * (top / (MEADOW_FALL * climb));
}

// Place of a point of the land (m) in the map of the meadow, `size` metres wide.
vec2 meadow_uv(vec2 at, float size) {
	return (at + 0.5) / size + 0.5;
}

// Chance that a point the eye SEES is in the sun. Eye and sun rays that run close together share
// their holes (Kuusk 1985): with the sun at our back we see no shadows, against it we see them
// all. `apart` = metres between the two rays where they leave the grass.
float meadow_sunlit(float to_sun, float to_eye, float apart) {
	float shared_way = sqrt(to_sun * to_eye) * MEADOW_HOLE / (MEADOW_HOLE + apart);
	return exp(-max(to_sun - shared_way, 0.0));
}

// One blade, both ways, from the colour of its paint (= a thick pile of blades), Kubelka-Munk.
void meadow_blade(vec3 paint, float thickness, out vec3 back, out vec3 through) {
	vec3 p = clamp(paint, vec3(0.02), vec3(0.95));
	vec3 e = exp((p - 1.0 / p) * 0.5 * thickness);
	vec3 p2 = p * p;
	vec3 share = 1.0 / (vec3(1.0) - p2 * e * e);
	through = (vec3(1.0) - p2) * e * share;
	back = p * (vec3(1.0) - e * e) * share;
}

// Sunlight that has already bounced, mean of the two sides of a blade (sun = 1 on a plane that
// faces it): light spreading through a layer, s'' = k^2 s - source * exp(-beam * area). The beam
// dies with `beam`, what bounces with k = sqrt(1 - kept), kept = what a blade does not eat. Pale
// channels sink deeper than dark ones: this is where depth takes its colour.
vec3 meadow_bounced(float area, float facing, float climb, vec3 kept) {
	float beam = facing / climb;
	vec3 k = 0.67 * sqrt(vec3(1.0) - kept);
	// Where the two run at the same pace the formula is 0 / 0.
	k = mix(k, vec3(beam - 0.004), lessThan(abs(k - vec3(beam)), vec3(0.004)));
	vec3 rise = (beam + 0.615) / (k + vec3(0.615)) * exp(-k * area) - vec3(exp(-beam * area));
	return 0.35 * facing * kept * rise / (beam * beam - k * k);
}

// Light of an even sky on a blade under `area` of others, 1 in the open.
float meadow_sky(float area, float kept) {
	return exp(-1.37 * area * sqrt(1.0 - kept));
}

// What depth takes from the low blades it must give to the high ones. The colours and the ramp of
// a land are made for flat ground; a meadow of the same colour under the same light hands back as
// much as that ground, less what its blades eat. Light that dies `loss` per square metre of blade,
// seen by an eye that loses `sight`, comes to sight / (sight + loss) on average (Seeliger): the
// share `kept` of the rest goes back to the blades it does reach. Never more than came in, since
// kept <= 1. `most` bounds it where the eye looks straight down and sees mostly the soil.
vec3 meadow_return(float loss, float sight, vec3 kept, float most) {
	return min(vec3(1.0) + kept * loss / sight, vec3(most));
}

// Forward lobe of thin matter, mean 1 over the sphere (Schlick's Henyey-Greenstein).
float meadow_lobe(float toward, float k) {
	float d = 1.0 - k * toward;
	return (1.0 - k * k) / (d * d);
}
