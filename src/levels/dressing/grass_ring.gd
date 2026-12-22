## Dense grass around the viewer only: a square of cells that follows the camera, each a
## MultiMesh refilled when it enters the square. A wide plain gets thick grass underfoot at a
## fixed cost, whatever its size. Every cell is seeded by its own coordinates, so the grass is
## the same each time the player comes back.
class_name GrassRing
extends Node3D

const WIND_MATERIAL := "res://src/vfx/wind_foliage.tres"

var _spec: Dictionary = {}
var _height_source: Callable
var _allowed: Callable
var _cell := 12.0
var _reach := 4
var _cells: Dictionary[Vector2i, MultiMeshInstance3D] = {}
var _center := Vector2i(1 << 20, 0)
var _mesh: Mesh
var _zones: LandZones


## `spec`: cell (m), reach (cells on each side), per_cell, scale, wind (colours, strength,
## height). `height_at` is a Callable(x, z) -> float; `allowed` a Callable(x, z) -> bool that
## keeps the grass off roads and fields. `zones`, when given, colours it like the ground.
func setup(
	spec: Dictionary, height_at: Callable, allowed: Callable, zones: LandZones = null
) -> void:
	_zones = zones
	_spec = spec
	_height_source = height_at
	_allowed = allowed
	_cell = float(spec["cell"])
	_reach = int(spec["reach"])
	_mesh = LandDressing.tuft_mesh(12, 0.62, 0.016, 0.26)
	_mesh.surface_set_material(0, LandDressing.wind_material(spec["wind"]))


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera != null and not _spec.is_empty():
		follow(camera.global_position)


## Moves the square of cells so that it is centred on `viewer`.
func follow(viewer: Vector3) -> void:
	var center := Vector2i(floori(viewer.x / _cell), floori(viewer.z / _cell))
	if center == _center:
		return
	_center = center
	var spare: Array[MultiMeshInstance3D] = []
	for cell: Vector2i in _cells.keys():
		var away := (cell - center).abs()
		if maxi(away.x, away.y) > _reach:
			spare.append(_cells[cell])
			_cells.erase(cell)
	for dx in range(-_reach, _reach + 1):
		for dz in range(-_reach, _reach + 1):
			var cell := center + Vector2i(dx, dz)
			if _cells.has(cell):
				continue
			var holder: MultiMeshInstance3D = spare.pop_back() if spare else _new_holder()
			_fill(holder, cell)
			_cells[cell] = holder


## Number of cells alive now.
func cell_count() -> int:
	return _cells.size()


func _new_holder() -> MultiMeshInstance3D:
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = _zones != null
	multi.mesh = _mesh
	multi.instance_count = int(_spec["per_cell"])
	var holder := MultiMeshInstance3D.new()
	holder.multimesh = multi
	holder.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(holder)
	return holder


func _fill(holder: MultiMeshInstance3D, cell: Vector2i) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell)
	var corner := Vector2(cell) * _cell
	var origin := Vector3(corner.x, _height_source.call(corner.x, corner.y), corner.y)
	holder.position = origin
	var limits: Array = _spec["scale"]
	var count := 0
	for i in int(_spec["per_cell"]):
		var x := corner.x + rng.randf() * _cell
		var z := corner.y + rng.randf() * _cell
		var size := rng.randf_range(float(limits[0]), float(limits[1]))
		var turn := rng.randf() * TAU
		if not _allowed.call(x, z):
			continue
		var at := Vector3(x, _height_source.call(x, z), z) - origin
		var basis := Basis(Vector3.UP, turn).scaled(Vector3(size, size, size))
		holder.multimesh.set_instance_transform(count, Transform3D(basis, at))
		if _zones != null:
			holder.multimesh.set_instance_color(count, _zones.tint_at(x, z))
		count += 1
	holder.multimesh.visible_instance_count = count
