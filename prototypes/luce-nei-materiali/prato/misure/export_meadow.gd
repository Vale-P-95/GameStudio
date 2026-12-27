# PROTOTYPE - NOT FOR PRODUCTION
## Writes tiles of the real meadow as triangles for tracer.c: same meshes, density and sizes as
## GrassRing, one kind at a time. Usage: godot --headless --path . -s res://misure/export_meadow.gd
extends SceneTree

const TILE := 6.0


func _init() -> void:
	var spec: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://hollow_plains_grass.json")
	)["grass_rings"][0]
	var kinds: Array = spec["kinds"]
	for k in kinds.size():
		var mesh := GrassMeshes.patch_with_levels(kinds[k])
		_write(kinds[k], mesh, spec, (k + 0.5) / kinds.size())
	quit()


func _write(kind: String, mesh: ArrayMesh, spec: Dictionary, clump: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var arrays := mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var count := int(float(spec["per_cell"]) * TILE * TILE / (float(spec["cell"]) ** 2))
	var out := PackedFloat32Array()
	for i in count:
		var limits: Array = spec["scale"]
		var size := rng.randf_range(limits[0], limits[1]) * (0.75 + 0.5 * clump)
		var side := ceili(sqrt(count))
		var at := Vector3(
			(i % side + rng.randf()) * TILE / side, 0, (floorf(float(i) / side) + rng.randf()) * TILE / side
		)
		var lay := Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * size), at)
		for v in index:
			var p := lay * points[v]
			out.append_array([p.x, p.y, p.z, colors[v].r, colors[v].b])
	var file := FileAccess.open("res://misure/%s.bin" % kind, FileAccess.WRITE)
	file.store_32(out.size() / 15)
	file.store_buffer(out.to_byte_array())
	print("%s: %d patches, %d triangles in a patch" % [kind, count, index.size() / 3])
