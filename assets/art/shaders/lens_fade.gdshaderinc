// What the lens is about to pass through dissolves first: a rack, a lamp or a bed post right before
// it would fill the view and hide Wren. Only for what the camera is not kept out of (furniture and
// hung things, not walls), and only in the rooms: a `discard` runs in the depth pass too.
// Nothing left nearer than the first distance, whole from the second (m).
const vec2 LENS_FADE_REACH = vec2(0.22, 0.6);

// `gap` = metres from the lens. An even grain, different on every pixel and still in time.
bool lens_dissolves(float gap, vec2 pixel) {
	float grain = fract(52.9829189 * fract(dot(floor(pixel), vec2(0.06711056, 0.00583715))));
	return smoothstep(LENS_FADE_REACH.x, LENS_FADE_REACH.y, gap) <= grain;
}
