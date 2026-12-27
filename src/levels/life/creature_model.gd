## Loads the model or the scene of a creature. A creature that cannot be loaded must never stop
## the land around it from being built: the error is reported and the land goes on without it.
class_name CreatureModel
extends RefCounted


## The root of the scene at `path`; null, with an error, if it is missing or not imported.
static func instance(path: String) -> Node3D:
	var scene: PackedScene = null
	if ResourceLoader.exists(path):
		scene = load(path) as PackedScene
	if scene == null:
		push_error("Creature missing, the land goes on without it: %s" % path)
		return null
	return scene.instantiate() as Node3D
