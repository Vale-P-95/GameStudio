@tool
## Import script for the creatures that have pose memory: the softness map goes into
## the imported mesh, so the game neither works it out while loading nor keeps two
## copies of the body in memory. Set it as import_script/path in the .glb.import.
extends EditorScenePostImport

const Maps := preload("res://src/gameplay/creatures/living/living_mesh.gd")


func _post_import(scene: Node) -> Object:
	var skeletons := scene.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return scene
	var skeleton: Skeleton3D = skeletons[0]
	var meshes := Maps.skinned(scene)
	var reach := Maps.radii(meshes, skeleton)
	for mesh in meshes:
		mesh.mesh = Maps.build(mesh, skeleton, reach)
	return scene
