## A ring of ink on the ground where the aimed sling shot will come down
## (I-156). It lies on the surface it falls on, a little wider than the
## crosshair at any distance, so it shows how far that point is, and it parts
## from the crosshair when something is in the way. Red on a creature.
class_name SlingLanding
extends MeshInstance3D

## Diameter in metres for each metre from the camera, and its limits.
@export var size_per_metre: float = 0.17
@export var size_range := Vector2(0.7, 5.0)
## How fast the ring follows the aim, per second.
@export var follow_rate: float = 24.0
## Lift from the surface, against flicker.
@export var lift: float = 0.03

var player: Player

var _material: ShaderMaterial


func _ready() -> void:
	top_level = true
	visible = false
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE
	mesh = plane
	_material = ShaderMaterial.new()
	_material.shader = load("res://src/shaders/sling_landing.gdshader")
	_material.set_shader_parameter("ink", UiPalette.SEPIA)
	_material.set_shader_parameter("paper", UiPalette.PAPER)
	material_override = _material


func _physics_process(delta: float) -> void:
	if player == null or not player.is_aiming():
		visible = false
		return
	var shot := SlingAim.launch(player, player.sling_charge())
	var space := get_world_3d().direct_space_state
	var profile := player.shooter.profile
	var hit := SlingAim.landing(
		space, shot[0], shot[1], [player.get_rid()], profile.lifetime, profile.gravity_scale
	)
	if hit.is_empty():
		visible = false
		return
	var kind := Crosshair.kind_for(hit["collider"])
	_material.set_shader_parameter("ink", Crosshair.COLORS[kind])
	_place(hit["position"], hit["normal"], 1.0 - exp(-follow_rate * delta))


func _place(at: Vector3, normal: Vector3, follow: float) -> void:
	var up := normal if normal.length_squared() > 0.5 else Vector3.UP
	var side := up.cross(Vector3.FORWARD if absf(up.z) < 0.9 else Vector3.RIGHT).normalized()
	var camera := get_viewport().get_camera_3d()
	var far := camera.global_position.distance_to(at) if camera != null else 10.0
	var width := clampf(far * size_per_metre, size_range.x, size_range.y)
	var turned := Basis(side, up, side.cross(up)).scaled(Vector3.ONE * width)
	var wanted := Transform3D(turned, at + up * lift)
	if visible:
		wanted.origin = global_position.lerp(wanted.origin, follow)
	global_transform = wanted
	visible = true
