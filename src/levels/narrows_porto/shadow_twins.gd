class_name ShadowTwins
extends RefCounted
## Every imported model carries a second copy of its shape, kept for the shadow and depth passes.
## The engine reads that copy only through materials that leave the shape alone and show one face:
## a leaf that sways, a cloth with two faces or a cut-out edge is always drawn from the full model.
## Where no material of a model can use the copy, it is memory nothing ever reads: let it go.
## The picture cannot change. The rule is uses_shared_shadow_material() of Godot 4.7.

const _CUTTING: String = (
	"\\bdiscard\\s*;|\\bALPHA_SCISSOR_THRESHOLD\\b|\\bALPHA_HASH_SCALE\\b"
	+ "|\\b(?:VERTEX|POSITION)(?:\\.\\w+)?\\s*[-+*/]?=[^=]"
	+ "|render_mode[^;]*\\b(?:cull_disabled|cull_front|depth_prepass_alpha|world_vertex_coords)\\b"
)
const _COMMENTS: String = "//[^\\n]*|(?s:/\\*.*?\\*/)"
const _INCLUDE: String = '#include\\s+"([^"]+)"'

var _plain_by_shader: Dictionary[Shader, bool] = {}
var _cutting: RegEx = RegEx.create_from_string(_CUTTING)
var _comments: RegEx = RegEx.create_from_string(_COMMENTS)
var _include: RegEx = RegEx.create_from_string(_INCLUDE)


## Frees the copies nobody can read among the models under `root`. Returns the models lightened.
func release(root: Node) -> Array[ArrayMesh]:
	var read: Dictionary[ArrayMesh, bool] = {}
	for shown: GeometryInstance3D in root.find_children("*", "GeometryInstance3D", true, false):
		_look(shown, read)
	var lightened: Array[ArrayMesh] = []
	for mesh: ArrayMesh in read:
		if not read[mesh]:
			mesh.shadow_mesh = null
			lightened.append(mesh)
	return lightened


## True when the engine would draw the shadow of this material from the copy.
func reads_twin(material: Material) -> bool:
	if material == null:
		return true
	if material.next_pass != null and reads_twin(material.next_pass):
		return true
	if material is ShaderMaterial:
		var shader: Shader = (material as ShaderMaterial).shader
		return shader == null or _is_plain(shader)
	if material is BaseMaterial3D:
		var base := material as BaseMaterial3D
		return (
			base.cull_mode == BaseMaterial3D.CULL_BACK
			and (
				base.transparency
				in [BaseMaterial3D.TRANSPARENCY_DISABLED, BaseMaterial3D.TRANSPARENCY_ALPHA]
			)
		)
	return true


func _look(shown: GeometryInstance3D, read: Dictionary[ArrayMesh, bool]) -> void:
	var meshes: Array[Mesh] = []
	if shown is MeshInstance3D:
		meshes.append((shown as MeshInstance3D).mesh)
	elif shown is MultiMeshInstance3D and (shown as MultiMeshInstance3D).multimesh != null:
		meshes.append((shown as MultiMeshInstance3D).multimesh.mesh)
	elif shown is GPUParticles3D:
		for index: int in (shown as GPUParticles3D).draw_passes:
			meshes.append((shown as GPUParticles3D).get_draw_pass_mesh(index))
	elif shown is CPUParticles3D:
		meshes.append((shown as CPUParticles3D).mesh)
	for mesh: Mesh in meshes:
		var model := mesh as ArrayMesh
		if model == null or model.shadow_mesh == null or read.get(model, false):
			continue
		read[model] = _any_reads(shown, model)


func _any_reads(shown: GeometryInstance3D, model: ArrayMesh) -> bool:
	if shown.material_overlay != null and reads_twin(shown.material_overlay):
		return true
	if shown.material_override != null:
		return reads_twin(shown.material_override)
	for surface: int in model.get_surface_count():
		var material: Material = model.surface_get_material(surface)
		if shown is MeshInstance3D:
			material = (shown as MeshInstance3D).get_active_material(surface)
		if reads_twin(material):
			return true
	return false


func _is_plain(shader: Shader) -> bool:
	if not _plain_by_shader.has(shader):
		_plain_by_shader[shader] = _cutting.search(_whole_code(shader.code)) == null
	return _plain_by_shader[shader]


func _whole_code(code: String, depth: int = 0) -> String:
	var bare: String = _comments.sub(code, "", true)
	if depth > 8:
		return bare
	for found: RegExMatch in _include.search_all(bare):
		var part := load(found.get_string(1)) as ShaderInclude
		if part != null:
			bare = bare.replace(found.get_string(), _whole_code(part.code, depth + 1))
	return bare
