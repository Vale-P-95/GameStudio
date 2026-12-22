## A cloud of burnt paper flakes (mossa 29). A creature cannot see Wren
## while Wren stands inside: it loses the target and searches.
class_name SmokeCloud
extends Node3D

const GROUP := &"smoke_cloud"
## Pale smoke of burnt paper; thick, because it has to hide.
const LIGHT := Color(0.86, 0.82, 0.74)
const SHADE := Color(0.44, 0.40, 0.37)
const OPACITY := 0.75

var tool: QuickToolData
var _age := 0.0


## Creates a ready-to-add cloud for `quick_tool`.
static func create(quick_tool: QuickToolData) -> SmokeCloud:
	var cloud := SmokeCloud.new()
	cloud.tool = quick_tool
	var height := quick_tool.radius * 0.7
	cloud.add_child(
		GasCloud.create(quick_tool.radius, height, quick_tool.duration, LIGHT, SHADE, OPACITY)
	)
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
