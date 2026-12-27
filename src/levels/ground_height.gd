## Height of a Terrain3D ground as it is drawn. `get_height` alone gives the vertex below and left
## of the place: on a slope everything set down with it would float or sink, by metres on a terrace.
extends RefCounted


static func at(terrain: Terrain3D, x: float, z: float) -> float:
	var data := terrain.data
	var step := terrain.vertex_spacing
	var x0 := floorf(x / step) * step
	var z0 := floorf(z / step) * step
	var tx := (x - x0) / step
	var tz := (z - z0) / step
	var near := lerpf(
		data.get_height(Vector3(x0, 0.0, z0)), data.get_height(Vector3(x0 + step, 0.0, z0)), tx
	)
	var far := lerpf(
		data.get_height(Vector3(x0, 0.0, z0 + step)),
		data.get_height(Vector3(x0 + step, 0.0, z0 + step)),
		tx
	)
	var height := lerpf(near, far, tz)
	# Past the last vertex, or beside a hole, there is nothing to blend with.
	return height if is_finite(height) else data.get_height(Vector3(x, 0.0, z))
