@tool
## Import script for the body of Wren. The face comes from Blender with the 52 expressions of a
## talking head, each one a whole copy of its vertices on the graphics card, and the game only shuts
## the eyes. The others stay in the .glb and out of the game. Whoever makes her smile or speak adds
## the names to USED and imports the file again. Set it as import_script/path in the .glb.import.
extends EditorScenePostImport

## The expressions the game moves (RealWren, WrenMateriali).
const USED: Array[StringName] = [&"eyeBlinkLeft", &"eyeBlinkRight"]
## First word of the names of a face, as ARKit calls them. Shapes of any other kind, like the ones
## that mend a bent limb, are left alone.
const OF_A_FACE: Array[String] = [
	"brow", "cheek", "eyeBlink", "eyeLook", "eyeSquint", "eyeWide", "jaw", "mouth", "nose", "tongue"
]


func _post_import(scene: Node) -> Object:
	for found: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		found.mesh = without_unused(found.mesh as ArrayMesh)
	return scene


static func is_unused(shape: StringName) -> bool:
	if shape in USED:
		return false
	return OF_A_FACE.any(func(word: String) -> bool: return String(shape).begins_with(word))


## The same mesh without the expressions nobody moves: every other byte is copied as it is. Gives
## back `mesh` itself when there is nothing to take away.
static func without_unused(mesh: ArrayMesh) -> ArrayMesh:
	if mesh == null:
		return null
	var kept: Array[int] = []
	var names := PackedStringArray()
	var count := mesh.get_blend_shape_count()
	for i in count:
		if not is_unused(mesh.get_blend_shape_name(i)):
			kept.append(i)
			names.append(mesh.get_blend_shape_name(i))
	if kept.size() == count:
		return mesh
	var surfaces: Array = mesh.get(&"_surfaces")
	for surface: Dictionary in surfaces:
		# One block of the same size for each shape, one after the other.
		var all: PackedByteArray = surface["blend_shapes"]
		@warning_ignore("integer_division")
		var block := all.size() / count
		var left := PackedByteArray()
		for i in kept:
			left.append_array(all.slice(i * block, (i + 1) * block))
		surface["blend_shapes"] = left
	var out := ArrayMesh.new()
	out.resource_name = mesh.resource_name
	out.blend_shape_mode = mesh.blend_shape_mode
	out.set(&"_blend_shape_names", names)
	out.set(&"_surfaces", surfaces)
	out.custom_aabb = mesh.custom_aabb
	out.shadow_mesh = mesh.shadow_mesh
	return out
