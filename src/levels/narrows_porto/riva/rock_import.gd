@tool
## Import script for the cliffs and reefs of the harbour: gives them the lighter levels that the
## engine could not make. Their paint is laid from the world and never looks at the unwrapping,
## whose seams tore every rock in a thousand islands: no edge between them could be taken away, so
## a cliff was drawn whole from 100 m. The nearest level stays the same, triangle by triangle.
## Set it as import_script/path in the .glb.import.
extends EditorScenePostImport

## Materials that do not read the unwrapping (masso_marea.gdshader with its tint in the vertices).
const UNWRAPPED: Array[String] = ["rupe_fondo", "cava", "roccia_lame", "roccia_secca"]
## The same angles as the importer (degrees).
const MERGE := 25.0
const SPLIT := 60.0


func _post_import(scene: Node) -> Object:
	for found: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		found.mesh = with_levels(found.mesh as ArrayMesh)
	return scene


## `mesh` with the lighter levels of its rocks, or itself if it has none.
static func with_levels(mesh: ArrayMesh) -> ArrayMesh:
	for i in mesh.get_surface_count():
		var material := mesh.surface_get_material(i)
		if material == null or material.resource_name not in UNWRAPPED:
			return mesh
	var made := ImporterMesh.new()
	for i in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(i)
		arrays[Mesh.ARRAY_TEX_UV] = null
		arrays[Mesh.ARRAY_TANGENT] = null
		made.add_surface(
			Mesh.PRIMITIVE_TRIANGLES,
			arrays,
			[],
			{},
			mesh.surface_get_material(i),
			mesh.surface_get_name(i),
			mesh.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		)
	made.generate_lods(MERGE, SPLIT, [])
	var light := made.get_mesh()
	light.resource_name = mesh.resource_name
	light.shadow_mesh = _shade_of(made)
	return light


## What throws the shadow of `made`: the same levels, with the corners that share a place made one.
static func _shade_of(made: ImporterMesh) -> ArrayMesh:
	var shade := ArrayMesh.new()
	for i in made.get_surface_count():
		var arrays := made.get_surface_arrays(i)
		var corners: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var places := PackedVector3Array()
		var place_of := {}
		var moved := PackedInt32Array()
		for corner in corners:
			if not place_of.has(corner):
				place_of[corner] = places.size()
				places.append(corner)
			moved.append(place_of[corner])
		var levels := {}
		for level in made.get_surface_lod_count(i):
			levels[made.get_surface_lod_size(i, level)] = _moved(
				made.get_surface_lod_indices(i, level), moved
			)
		var plain := []
		plain.resize(Mesh.ARRAY_MAX)
		plain[Mesh.ARRAY_VERTEX] = places
		plain[Mesh.ARRAY_INDEX] = _moved(arrays[Mesh.ARRAY_INDEX], moved)
		shade.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, plain, [], levels, made.get_surface_format(i)
		)
	return shade


static func _moved(indices: PackedInt32Array, moved: PackedInt32Array) -> PackedInt32Array:
	var now := PackedInt32Array()
	now.resize(indices.size())
	for i in indices.size():
		now[i] = moved[indices[i]]
	return now
