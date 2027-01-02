@tool
## Import script for what throws the shadows of the rooms: in place of each whole shape it lays the
## same triangles in pieces. A light draws all of a mesh in each of its six pictures, even when only
## a corner of it falls in one; of the pieces each picture takes its own. Set it as
## import_script/path in the .glb.import.
extends EditorScenePostImport

const ShapePieces := preload("res://src/levels/narrows_porto/shape_pieces.gd")


func _post_import(scene: Node) -> Object:
	for whole: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		for piece in ShapePieces.cut(whole.mesh as ArrayMesh):
			var drawn := MeshInstance3D.new()
			drawn.name = ShapePieces.PIECE
			drawn.mesh = piece
			whole.add_child(drawn, true)
			drawn.owner = scene
		ShapePieces.put_away(whole)
	return scene
