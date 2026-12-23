// Soft disappearance of scattered things. The engine hides a whole MultiMesh cell at once, so
// DrawDistance lets the cell live longer and every instance draws back into its foot on its own,
// over tens of metres of walk. `vanish` = (start, end) in metres from the camera; zero keeps the
// thing whole. In the vertex stage on purpose: a `discard` would run the whole surface again in
// the depth pass and in every shadow cascade, and a vanished instance would still fill pixels.
instance uniform vec2 vanish = vec2(0.0);

// Size of an instance, 1 = whole. `origin` is its foot in world space; `eye` the main camera,
// also in the shadow pass.
float far_shown(vec3 origin, vec3 eye) {
	if (vanish.y <= 0.0) {
		return 1.0;
	}
	return 1.0 - smoothstep(vanish.x, vanish.y, distance(origin, eye));
}
