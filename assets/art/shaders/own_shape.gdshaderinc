// A figure of its own for every tree that shares a model. Each one leans, stretches, widens and
// swells to its own side, by waves that start from the place of its foot: no mesh, no texture and no
// data per tree. Bark, leaves, shadow, levels of detail and far blocks move by the same rule, so a
// leaf stays on its twig and nothing jumps when the engine changes level.

// Lean, swell of the boughs and stretch, as shares, then the height of the model (m). A height of
// zero keeps the model as it was built; under zero only the crown moves, because the bole carries
// houses, stairs and bridges. `TreeLibrary.OWN_SHAPES` fills it.
instance uniform vec4 own_shape : instance_index(12) = vec4(0.0);

// Four numbers from 0 to 1 for a tree. Slow waves and no hash: the foot of a tree is the same to
// a tenth of a millimetre, not to the bit, in a cell and in a far block.
vec4 own_numbers(vec3 foot) {
	return 0.5 + 0.5 * sin(foot.x * vec4(1.73, 2.91, 0.83, 3.37) + foot.z * vec4(2.39, 1.31, 3.11, 0.57)
			+ vec4(0.0, 1.7, 3.1, 4.9));
}

// `at`: a vertex of the model, `model`: its MODEL_MATRIX.
// The matrix of a tree on a slope is sheared along the ground (`TreeLibrary.rooted`): the flare and
// the roots follow the land, and here all that stands over them comes back level.
vec3 own_figure(vec3 at, mat4 model) {
	if (own_shape.w == 0.0) {
		return at;
	}
	vec4 own = own_numbers(model[3].xyz);
	float tall = abs(own_shape.w);
	float up = at.y / tall;
	// The foot stays where the collider and the ground expect it.
	bool built = own_shape.w < 0.0;
	float loose = built ? smoothstep(0.42, 0.80, up) : smoothstep(0.06, 0.45, up);
	vec2 side = vec2(cos(own.x * 6.283 + own.w * 9.0), sin(own.x * 6.283 + own.w * 9.0));
	float along = dot(at.xz, side) / tall;
	float across = dot(at.xz, vec2(-side.y, side.x)) / tall;

	float swell = sin(along * 6.5 + up * 6.0 + own.y * 21.0) + 0.8 * sin(across * 7.5 - up * 9.0 + own.z * 27.0);
	float width = 1.0 + (own.z * 2.0 - 1.0) * own_shape.z + swell * 0.55 * own_shape.y;
	// Whole boughs held higher or lower than those of the next tree.
	float held = sin(along * 5.0 + across * 3.0 + own.w * 24.0) * own_shape.y * 0.5 * length(at.xz);

	vec3 figure = at;
	figure.xz *= mix(1.0, width, loose);
	figure.y = at.y * mix(1.0, 1.0 + (own.y * 2.0 - 1.0) * own_shape.z, loose) + held * loose;
	// A lean that grows with the height, and a bow to another side half way up.
	vec2 bow = side.yx * vec2(0.5, -0.5) * own.w * sin(up * 3.1) * loose;
	figure.xz += tall * own_shape.x * (side * up * abs(up) * (built ? loose : 1.0) + bow);
	// A tree set down with a tilt of its own keeps it: only an upright one is levelled.
	if (dot(model[1].xz, model[1].xz) < 0.0001 * model[1].y * model[1].y) {
		vec2 slope = vec2(model[0].y, model[2].y) / model[1].y;
		figure.y -= dot(figure.xz, slope) * smoothstep(0.015, 0.09, up);
	}
	return figure;
}

// Some trees greener, some tired: seen together they are never of one paint.
vec3 own_tint(vec3 foot) {
	vec4 own = own_numbers(foot.zyx);
	float share = step(0.001, abs(own_shape.w));
	return mix(vec3(1.0), mix(vec3(0.80, 0.93, 1.10), vec3(1.20, 1.06, 0.78), own.x) * mix(0.86, 1.12, own.y), share);
}
