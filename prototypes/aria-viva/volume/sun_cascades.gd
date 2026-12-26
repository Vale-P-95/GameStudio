## PROTOTYPE - NOT FOR PRODUCTION
## The four sun shadow cascades, rebuilt as renderer_scene_cull.cpp does (Godot 4.7.2, one sun,
## 4 splits, perspective camera). Measured against the engine: largest difference 3e-7.
extends RefCounted


## `lens` = (tan of half horizontal fov, tan of half vertical fov, near, far). Returns
## {maps: world -> (u, v, depth) of each cascade, splits, ranges}.
static func build(
	sun: DirectionalLight3D, cam: Transform3D, lens: Vector4, atlas_size: float
) -> Dictionary:
	var side := atlas_size / 2.0
	var far := minf(sun.directional_shadow_max_distance, lens.w)
	var cuts: Array[float] = [lens.z]
	var parts: Array[float] = [
		sun.directional_shadow_split_1,
		sun.directional_shadow_split_2,
		sun.directional_shadow_split_3
	]
	for part in parts:
		cuts.append(lens.z + part * (far - lens.z))
	cuts.append(far)
	var turn := sun.global_basis.orthonormalized()
	var maps: Array[Projection] = []
	var ranges := Vector4.ZERO
	for i in 4:
		var from := cuts[i - 1] if i > 0 and sun.directional_shadow_blend_splits else cuts[i]
		var ends: Array[Vector3] = []
		var middle := Vector3.ZERO
		for z: float in [from, cuts[i + 1]]:
			for x: float in [-1.0, 1.0]:
				for y: float in [-1.0, 1.0]:
					ends.append(cam * Vector3(x * lens.x * z, y * lens.y * z, -z))
					middle += ends[-1] / 8.0
		var radius := 0.0
		for end in ends:
			radius = maxf(radius, middle.distance_to(end))
		radius *= side / (side - 2.0)
		var low := turn.z.dot(middle) - radius
		var high := turn.z.dot(middle) + radius + sun.directional_shadow_pancake_size
		var soft := 0.0
		if sun.light_angular_distance > 0.0:
			soft = tan(deg_to_rad(sun.light_angular_distance)) * (high - low)
		var unit := (radius + soft) * 4.0 / side
		var x0 := snappedf(turn.x.dot(middle) - radius - soft, unit)
		var x1 := snappedf(turn.x.dot(middle) + radius + soft, unit)
		var y0 := snappedf(turn.y.dot(middle) - radius - soft, unit)
		var y1 := snappedf(turn.y.dot(middle) + radius + soft, unit)
		ranges[i] = high - low
		var place := Vector2(i & 1, i >> 1) * 0.5
		var kx := 0.5 / (x1 - x0)
		var ky := 0.5 / (y1 - y0)
		var kz := 1.0 / (high - low)
		maps.append(
			Projection(
				Vector4(turn.x.x * kx, turn.y.x * ky, turn.z.x * kz, 0),
				Vector4(turn.x.y * kx, turn.y.y * ky, turn.z.y * kz, 0),
				Vector4(turn.x.z * kx, turn.y.z * ky, turn.z.z * kz, 0),
				Vector4(place.x - x0 * kx, place.y - y0 * ky, 1.0 - high * kz, 1)
			)
		)
	return {"maps": maps, "splits": Vector4(cuts[1], cuts[2], cuts[3], cuts[4]), "ranges": ranges}
