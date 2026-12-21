## The Tarantasio's fever fog (t_fever_breath, phase 2): a cloud that stays
## for a while and drains Wren's stamina inside it. Burnt paper smoke
## (the quick tool or a brazier) clears it where the two overlap.
class_name FeverCloud
extends Node3D

const GROUP := &"fever_cloud"

## Radius in metres.
@export var radius: float = 10.0
## Seconds the cloud stays.
@export var lifetime: float = 20.0
## Stamina drained per second from Wren inside.
@export var stamina_drain: float = 8.0

var _age := 0.0


## Creates a ready-to-add cloud.
static func create(cloud_radius: float, seconds: float, drain: float) -> FeverCloud:
	var cloud := FeverCloud.new()
	cloud.radius = cloud_radius
	cloud.lifetime = seconds
	cloud.stamina_drain = drain
	var mesh := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = cloud_radius
	sphere.height = cloud_radius * 0.8
	mesh.mesh = sphere
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.albedo_color = Color(0.78, 0.74, 0.32, 0.35)
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.material_override = material
	cloud.add_child(mesh)
	return cloud


func _ready() -> void:
	add_to_group(GROUP)


func _physics_process(delta: float) -> void:
	_age += delta
	if _age >= lifetime:
		queue_free()
		return
	for node in get_tree().get_nodes_in_group(&"player"):
		var player := node as Player
		if player == null or not covers(player.global_position):
			continue
		if SmokeCloud.hides(get_tree(), player.global_position):
			continue
		player.stamina.drain(stamina_drain, delta)


## True if `point` is inside the cloud.
func covers(point: Vector3) -> bool:
	var flat := point - global_position
	flat.y = 0.0
	return flat.length() <= radius


## Removes every fever cloud (a breath sac broke).
static func clear_all(tree: SceneTree) -> void:
	for node in tree.get_nodes_in_group(GROUP):
		node.queue_free()
