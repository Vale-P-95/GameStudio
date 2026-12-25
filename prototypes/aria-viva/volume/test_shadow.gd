## PROTOTYPE - NOT FOR PRODUCTION
## The visibility our cells hold, against rays traced to the sun through the boxes of the house.
## ./scatto.sh volume/test_shadow.gd        exits 1 if it fails.
extends SceneTree

const Valle := preload("res://comune/valle.gd")
const Scene := preload("air_scene.gd")


func _initialize() -> void:
	var land := Valle.build(root, "casa")
	# The wood on the hill throws leaf shadows on the house: the truth below knows only boxes.
	for wood in root.find_children("*", "MultiMeshInstance3D", true, false):
		wood.free()
	RenderingServer.environment_set_volumetric_fog_volume_size(48, 48)
	var air := Scene.add_air(land)
	air.size = 48
	air.depth = 48
	RenderingServer.environment_set_volumetric_fog_volume_size(48, 48)
	for i in 8:
		await RenderingServer.frame_post_draw
	var cells: Array = []
	RenderingServer.call_on_render_thread(func() -> void: cells.append(air.read_visibility()))
	await RenderingServer.frame_post_draw
	var vis: PackedFloat32Array = cells[0].values
	var grid: Vector3i = cells[0].grid
	var boxes := _boxes()
	var toward := (land.sun as DirectionalLight3D).global_basis.z
	var camera: Camera3D = land.camera
	var floor_y := Valle.height(0.0, 0.0)
	var s := Valle.HOUSE_SIZE
	var inner := AABB(Vector3(-s.x / 2, floor_y, -s.z / 2), s).grow(-0.45)
	var sums := {"shadow": Vector2.ZERO, "sun": Vector2.ZERO}
	var error := Vector2.ZERO
	for k in grid.z:
		for j in grid.y:
			for i in grid.x:
				var middle := _point(camera, air, Vector3(i + 0.5, j + 0.5, k + 0.5) / Vector3(grid))
				if not inner.has_point(middle):
					continue
				# Truth of the cell: rays from 27 points spread over its whole volume.
				var lit := 0.0
				for n in 27:
					var part := (Vector3(n % 3, n / 3 % 3, n / 9) + Vector3.ONE * 0.5) / 3.0
					var q := _point(camera, air, (Vector3(i, j, k) + part) / Vector3(grid))
					lit += 0.0 if _blocked(boxes, q, toward) else 1.0 / 27.0
				var held := vis[(k * grid.y + j) * grid.x + i]
				error += Vector2(absf(held - lit), 1.0)
				if lit < 0.001:
					sums.shadow += Vector2(held, 1.0)
				elif lit > 0.999:
					sums.sun += Vector2(held, 1.0)
	var dark: Vector2 = sums.shadow
	var bright: Vector2 = sums.sun
	var mean_dark := dark.x / maxf(dark.y, 1.0)
	var mean_bright := bright.x / maxf(bright.y, 1.0)
	print("cells in shadow %d mean visibility %.3f (want < 0.08)" % [dark.y, mean_dark])
	print("cells in the sun %d mean visibility %.3f (want > 0.75)" % [bright.y, mean_bright])
	var mean_error := error.x / maxf(error.y, 1.0)
	print("all %d cells of the room, mean absolute error %.3f (want < 0.05)" % [error.y, mean_error])
	var good := mean_dark < 0.05 and mean_bright > 0.75 and bright.y > 20 and mean_error < 0.05
	quit(0 if good else 1)


## World position of a point of the cell volume, unit = 0..1 along each side.
func _point(camera: Camera3D, air: Scene.Volume, unit: Vector3) -> Vector3:
	var tall := tan(deg_to_rad(camera.fov) * 0.5)
	var half := Vector2(tall * 16.0 / 9.0, tall)
	var z := pow(unit.z, air.spread) * air.length_m
	var u := unit.x * 2.0 - 1.0
	var v := 1.0 - unit.y * 2.0
	return camera.global_transform * Vector3(u * half.x * z, v * half.y * z, -z)


func _boxes() -> Array[AABB]:
	var out: Array[AABB] = []
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var one := node as MeshInstance3D
		if one.mesh is BoxMesh and is_zero_approx(one.rotation.y):
			var size := (one.mesh as BoxMesh).size
			out.append(AABB(one.position - size * 0.5, size))
	return out


func _blocked(boxes: Array[AABB], from: Vector3, toward: Vector3) -> bool:
	for box in boxes:
		if box.intersects_ray(from, toward) != null:
			return true
	return false
