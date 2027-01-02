## The shaders of the leaves of the harbour as they were before they were made lighter, to compare.
extends RefCounted

const Plants := preload("res://src/levels/narrows_porto/riva/shore_plants.gd")
## How the leaves from the second level on are drawn with their relief.
const WITH_RELIEF: Dictionary[Shader, Shader] = {
	Plants.FLAT_LEAVES: Plants.LEAVES, Plants.STILL_FLAT_LEAVES: Plants.STILL_LEAVES
}
## Those whose wind is worked out in the world.
const IN_WORLD := "render_mode world_vertex_coords, "
const WORLD := "(MODEL_MATRIX * vec4(VERTEX, 1.0))"

static var _made: Dictionary[Shader, Shader] = {}


## `shader` with the push of the wind brought back into the model by an inverse matrix for every
## corner of every leaf, or null if its wind was never worked out so.
static func with_old_wind(shader: Shader) -> Shader:
	if not shader.code.contains(IN_WORLD):
		return null
	if _made.has(shader):
		return _made[shader]
	var code := shader.code.replace(IN_WORLD, "render_mode ")
	var included := RegEx.create_from_string('#include "(res://assets/art/environments/[^"]+)"')
	var found := included.search(code)
	code = code.replace(found.get_string(), (load(found.get_string(1)) as ShaderInclude).code)
	var push := RegEx.create_from_string("VERTEX \\+= (wind_offset\\([A-Z_]+, )VERTEX(.*);")
	code = push.sub(code, "VERTEX += (inverse(MODEL_MATRIX) * vec4($1%s.xyz$2, 0.0)).xyz;" % WORLD)
	code = code.replace("dot(VERTEX.xz,", "dot(%s.xz," % WORLD)
	code = code.replace("VERTEX.y * 0.35", "%s.y * 0.35" % WORLD)
	var old := Shader.new()
	old.code = code
	_made[shader] = old
	return old


## Every material of leaves worn under `root`, each once.
static func leaves_under(root: Node) -> Array[ShaderMaterial]:
	var seen: Dictionary[ShaderMaterial, bool] = {}
	for drawn: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in drawn.get_surface_override_material_count():
			var worn := drawn.get_active_material(i) as ShaderMaterial
			if worn != null and worn.shader != null and worn.shader.code.contains(IN_WORLD):
				seen[worn] = true
	return seen.keys()
