# PROTOTYPE - NOT FOR PRODUCTION
class_name SimpleNeed
extends RefCounted
## Copy of `livelli/simple_need.gd`, so that both corridors judge with the same rule.
## Stand-in for `bisogno/needed_level.gd` (same `level_for`), plus the exact visible depth of a flat panel.
##
## Any surface contains a direction of constant depth z: there one pixel covers z / f metres. Using
## depth instead of distance therefore never asks for less than needed (0.5 levels cover the diagonal).


static func level_for(texture_size: float, uv_per_metre: float, distance: float, pixels_per_metre_at_1m: float, uv_scale := 1.0) -> float:
	return log(maxf(texture_size * uv_per_metre * uv_scale * distance / pixels_per_metre_at_1m, 1e-6)) / log(2.0)


## Returns Vector2(nearest visible depth, covered pixels); (INF, 0) when outside the view.
static func visible_panel(corners: PackedVector3Array, camera: Camera3D, focal: float) -> Vector2:
	var polygon := corners
	for plane: Plane in camera.get_frustum():
		polygon = Geometry3D.clip_polygon(polygon, plane)
		if polygon.size() < 3:
			return Vector2(INF, 0.0)
	var inverse := camera.global_transform.affine_inverse()
	var nearest := INF
	var screen := PackedVector2Array()
	for point: Vector3 in polygon:
		var local := inverse * point
		nearest = minf(nearest, -local.z)
		screen.append(Vector2(local.x, local.y) * focal / maxf(-local.z, 0.01))
	var area := 0.0
	for i: int in screen.size():
		area += screen[i].cross(screen[(i + 1) % screen.size()])
	return Vector2(nearest, absf(area) * 0.5)
