@tool
## Import script for the libraries of plants of the shore: their leaves are cut on their shape when
## the file is imported, so the game loads them ready. Set it as import_script/path in the
## .glb.import.
extends EditorScenePostImport

const LeafTrim := preload("res://src/levels/narrows_porto/riva/leaf_trim.gd")


func _post_import(scene: Node) -> Object:
	for found: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		var whole := found.mesh as ArrayMesh
		var cut := LeafTrim.trim(_prepare(whole, found.name))
		if cut == whole:
			continue
		# ShorePlants chooses the shadow of a plant by how heavy its shape was drawn.
		@warning_ignore("integer_division")
		cut.set_meta(LeafTrim.DRAWN, whole.get_faces().size() / 3)
		found.mesh = cut
	return scene


## What is done to `mesh` before its leaves are cut.
func _prepare(mesh: ArrayMesh, _title: String) -> ArrayMesh:
	return mesh
