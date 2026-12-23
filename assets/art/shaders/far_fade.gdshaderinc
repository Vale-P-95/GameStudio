// Soft disappearance of scattered things. The engine hides a whole MultiMesh cell at once, so
// DrawDistance lets the cell live longer and every instance dissolves on its own: a fine dither
// (opaque, no sorting, shadows follow) instead of a jump. `vanish` = (start, end) in metres from
// the camera; zero keeps the thing whole.
instance uniform vec2 vanish = vec2(0.0);

varying flat float v_shown;

// Share of an instance that is drawn. `origin` is its foot in world space; `eye` the main
// camera, also in the shadow pass.
float far_shown(vec3 origin, vec3 eye) {
	if (vanish.y <= 0.0) {
		return 1.0;
	}
	return 1.0 - smoothstep(vanish.x, vanish.y, distance(origin, eye));
}

// Interleaved gradient noise (Jimenez 2014): true when this pixel is one of the hidden ones.
bool far_cut(vec2 pixel) {
	return v_shown < 1.0 && v_shown <= fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}
