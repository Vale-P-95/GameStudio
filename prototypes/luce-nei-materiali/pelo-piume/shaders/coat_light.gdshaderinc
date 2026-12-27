// PROTOTYPE - NOT FOR PRODUCTION
// Light inside a coat. The mesh is the skin of a cloud of hairs, not a wall: what matters is how
// many hairs the light meets, and what each of them takes from every colour.
//
// The law of the coat (checked against photons traced through real cylinders, strumenti/).
//   R    paint: what an endless coat gives back, so it is the colour already in the texture
//   k    what ONE hair takes from the light that travels on:  k = 0.1 (1 - R^2) / sqrt(R)
//   e    light left after n hairs:                            e = exp(-k n)
//   T    light out of the far side of a lock:                 T = (1 - R^2) e / (1 - R^2 e^2)
// It is Kubelka-Munk with the scattering of a hair, S = 0.2 sqrt(R). All the light that bounces
// back and forth between hairs is in there. A dark hair takes much more blue than red, so depth
// turns a brown coat warm and full, where a grey occlusion would only dirty it.

const float COAT_PI = 3.14159265359;

vec3 coat_paint(vec3 colour) {
	return clamp(colour, vec3(0.006), vec3(0.9));
}

// Per hair, per channel.
vec3 coat_loss(vec3 paint) {
	return 0.1 * (vec3(1.0) - paint * paint) * inversesqrt(paint);
}

// Out of the far side of `hairs` hairs. Never above 1; 1 with no hairs, 0 with many.
vec3 coat_through(vec3 paint, vec3 loss, float hairs) {
	vec3 square = paint * paint;
	vec3 left = exp(-loss * hairs);
	return (vec3(1.0) - square) * left / (vec3(1.0) - square * left * left);
}

// A cloud does not answer light like a wall (Lambert): the tips catch a grazing light from the
// side, hair by hair. Lommel-Seeliger for the light scattered once, Lambert for the rest; dark
// hairs scatter once and stop. 1.22 gives back the same light as Lambert on a round body.
vec3 coat_facing(vec3 paint, float to_light, float to_eye) {
	float single = 1.22 * to_light / (to_light + to_eye + 0.1);
	return mix(vec3(single), vec3(to_light), paint);
}

// Tips lit from behind. A hair sends most of what it lets through straight on (TT), so a coat that
// the sun grazes burns where the eye looks towards the sun along the surface: the same single
// scattering as above, with the forward lobe of a hair (4 pi of it, over 4, is 2; 1.8 below
// leaves room for the light that went deeper).
vec3 coat_tips(vec3 paint, vec3 loss, float to_light, float to_eye, float with_sun) {
	float share = to_light / (to_light + to_eye + 0.1);
	// Only the share scattered once keeps its aim: (1 - paint), as in coat_facing.
	return (vec3(1.0) - paint) * coat_through(paint, loss, 2.0) * (1.8 * share * exp(4.0 * (with_sun - 1.0)));
}

// Light that comes out of a lock keeps going the way of the sun, more loosely after every hair.
// 1 when it no longer remembers where it came from.
float coat_onward(float with_sun, float hairs) {
	float sharp = 1.0 / (0.45 + 0.07 * hairs);
	return 2.0 * sharp / (1.0 - exp(-2.0 * sharp)) * exp(sharp * (with_sun - 1.0)) * 0.72;
}

// Width of the shine along a hair (Marschner's longitudinal lobe), as a share that sums to one.
float coat_lobe(float sines, float width) {
	float x = sines / width;
	return exp(-0.5 * x * x) / (width * 2.5066);
}

// The two lights a hair sends back: off the scales (the colour of the sun, towards the root) and
// after a trip inside (its own colour, towards the tip, twice as wide).
vec3 coat_shine(vec3 paint, vec3 hair, vec3 to_light, vec3 to_eye, float shift, float width) {
	float sines = dot(hair, to_light) + dot(hair, to_eye);
	float turn = sqrt(max(0.5 + 0.5 * dot(to_light, to_eye), 0.0));
	float mirror = 0.047 + 0.953 * pow(1.0 - turn, 5.0);
	vec3 off_scales = vec3(coat_lobe(sines + shift, width) * mirror * 0.25 * turn);
	vec3 from_inside = coat_lobe(sines - 1.5 * shift, width * 2.0) * 0.045 * sqrt(paint) * paint * 2.0;
	return off_scales + from_inside;
}
