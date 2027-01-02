## Models named by path in the data resources, so that knowing a weapon's numbers does not
## put its textures in video memory: the model is read when something shows it, and leaves
## memory when nothing does.
class_name LazyScene
extends RefCounted


## The scene at `path`, or null when the path is empty.
static func fetch(path: String) -> PackedScene:
	return null if path.is_empty() else load(path) as PackedScene


## Path to keep for `scene`, which must be saved on disk; empty for null.
static func path_of(scene: PackedScene) -> String:
	assert(scene == null or not scene.resource_path.is_empty(), "the scene has no file")
	return "" if scene == null else scene.resource_path
