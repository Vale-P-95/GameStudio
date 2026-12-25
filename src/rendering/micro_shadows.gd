## The small shadows where things touch the ground: under a stone, along a plank, at the foot of a
## barrel, behind a boot. ContactShadows finds them in the picture; this node puts them in the
## shaders of a land. Only solid things count, so that the grass does not shimmer: the shade
## inside the grass is the work of MeadowShade. Off unless asked: the land adds the node with
## `false` and nothing changes until `set_enabled(true)` or the `--micro-shadows` user argument.
class_name MicroShadows
extends Node

const ARGUMENT := "--micro-shadows"
## Seconds between two looks at the shader of the terrain, which others rewrite too.
const LOOK_EVERY := 0.5

## See ContactShadows.
@export var reach := 0.6
@export var thickness := 0.25
@export var distance_end := 30.0

var effect: ContactShadows

var _start_on := false
var _world: StillmereWorld
var _dressed: Array[Shader] = []
var _next_look := 0.0


func _init(on := false) -> void:
	name = "MicroShadows"
	_start_on = on


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	set_process(false)
	if _start_on or ARGUMENT in OS.get_cmdline_user_args():
		if not _world.is_node_ready():
			await _world.ready
		set_enabled(true)


func _exit_tree() -> void:
	set_enabled(false)


func is_enabled() -> bool:
	return effect != null


## Switches the technique on or off at run time. Returns false when there is no compute.
func set_enabled(on: bool) -> bool:
	if on == is_enabled():
		return true
	if not on:
		_switch_off()
		return true
	if RenderingServer.get_rendering_device() == null:
		return false
	effect = ContactShadows.new()
	effect.solid_only = true
	effect.reach = reach
	effect.thickness = thickness
	effect.distance_end = distance_end
	effect.sun = _world.sun
	ContactShadows.apply(_environment(), effect)
	for shader in worn_by(_world):
		_dress(shader)
	_dress(_world.terrain.material.shader_override)
	set_process(true)
	return true


## Every shader worn under `land`, once each.
static func worn_by(land: Node) -> Array[Shader]:
	var found: Dictionary[Shader, bool] = {}
	for node: Node in land.find_children("*", "GeometryInstance3D", true, false):
		var paints: Array[Material] = [(node as GeometryInstance3D).material_override]
		var mesh: Mesh = null
		if node is MeshInstance3D:
			mesh = (node as MeshInstance3D).mesh
			for i in (node as MeshInstance3D).get_surface_override_material_count():
				paints.append((node as MeshInstance3D).get_surface_override_material(i))
		elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
			mesh = (node as MultiMeshInstance3D).multimesh.mesh
		if mesh != null:
			for i in mesh.get_surface_count():
				paints.append(mesh.surface_get_material(i))
		for paint in paints:
			if paint is ShaderMaterial and (paint as ShaderMaterial).shader != null:
				found[(paint as ShaderMaterial).shader] = true
	return found.keys()


func _process(delta: float) -> void:
	_next_look -= delta
	if _next_look <= 0.0:
		_next_look = LOOK_EVERY
		_dress(_world.terrain.material.shader_override)


func _dress(shader: Shader) -> void:
	if shader == null or not MicroShadowsCode.fits(shader.code):
		return
	shader.code = MicroShadowsCode.dressed(shader.code)
	if not _dressed.has(shader):
		_dressed.append(shader)


func _environment() -> WorldEnvironment:
	return _world.find_children("*", "WorldEnvironment", true, false)[0] as WorldEnvironment


func _switch_off() -> void:
	set_process(false)
	for shader in _dressed:
		shader.code = MicroShadowsCode.undressed(shader.code)
	_dressed.clear()
	ContactShadows.apply(_environment(), null)
	effect = null
