## A cloud of burnt paper flakes (mossa 29). A creature cannot see Wren
## while Wren stands inside: it loses the target and searches.
class_name SmokeCloud
extends Node3D

const GROUP := &"smoke_cloud"

var tool: QuickToolData
var _age := 0.0


## Creates a ready-to-add cloud for `quick_tool`.
static func create(quick_tool: QuickToolData) -> SmokeCloud:
	var cloud := SmokeCloud.new()
	cloud.tool = quick_tool
	var mesh := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = quick_tool.radius
	sphere.height = quick_tool.radius * 1.2
	mesh.mesh = sphere
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(0.82, 0.78, 0.7, 0.45)
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.material_override = material
	cloud.add_child(mesh)
	return cloud


func _ready() -> void:
	add_to_group(GROUP)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age >= tool.duration:
		queue_free()


## True if `point` is inside the cloud.
func covers(point: Vector3) -> bool:
	return point.distance_to(global_position) <= tool.radius


## True if any cloud in the tree hides `point`.
static func hides(tree: SceneTree, point: Vector3) -> bool:
	for node in tree.get_nodes_in_group(GROUP):
		if (node as SmokeCloud).covers(point):
			return true
	return false
