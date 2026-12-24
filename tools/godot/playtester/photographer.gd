## Takes a photo of every defect, with a red mark on the spot. Needs a renderer: a real card, or a
## software one behind xvfb-run.
extends RefCounted

const MARK_COLOR := Color(1.0, 0.1, 0.05, 0.75)
## Places tried for the camera around the spot: [turn (deg), distance, height] (m).
const STANDS := [
	[0.0, 5.0, 2.6],
	[45.0, 5.0, 2.6],
	[-45.0, 5.0, 2.6],
	[90.0, 5.0, 2.6],
	[-90.0, 5.0, 2.6],
	[180.0, 5.0, 2.6],
	[0.0, 3.0, 2.0],
	[90.0, 3.0, 2.0],
	[180.0, 3.0, 2.0],
	[0.0, 2.0, 5.0],
]
const SETTLE := 6
## On a software card: fewer frames, and nothing far away.
const DRAFT_SETTLE := 2
const DRAFT_FAR := 90.0

var _world: StillmereWorld
var _tree: SceneTree


func _init(world: StillmereWorld) -> void:
	_world = world
	_tree = world.get_tree()


## Fills in "photo" of up to `most` defects, the worst first. Pictures go in `folder`/foto.
func shoot(findings: Array, folder: String, most: int) -> void:
	DirAccess.make_dir_recursive_absolute(folder + "/foto")
	var camera := Camera3D.new()
	camera.fov = 65.0
	camera.far = 3000.0
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_world.add_child(camera)
	camera.make_current()
	for host in _tree.root.find_children("*", "PhantomCameraHost", true, false):
		host.process_mode = Node.PROCESS_MODE_DISABLED
	var hud := _world.get_node_or_null("Hud")
	if hud != null:
		hud.set("visible", false)
	var mark := _make_mark()
	_world.add_child(mark)
	var settle := SETTLE
	if is_software():
		settle = DRAFT_SETTLE
		make_draft(camera)
	for finding: Dictionary in findings.slice(0, most):
		var at := Vector3(finding["at"][0], finding["at"][1], finding["at"][2])
		if at == Vector3.ZERO or finding.has("photo"):
			continue
		if _world.player != null:
			_world.player.global_position = at + Vector3.UP * 0.05
		mark.global_position = at + Vector3.UP * 2.3
		await _tree.physics_frame
		_stand(camera, at)
		for i in settle:
			await _tree.process_frame
		await RenderingServer.frame_post_draw
		var photo := "foto/difetto_%03d.jpg" % finding["id"]
		_tree.root.get_texture().get_image().save_jpg("%s/%s" % [folder, photo], 0.85)
		finding["photo"] = photo
		print("photo %d of %d" % [finding["id"], mini(most, findings.size())])
	mark.queue_free()


func _stand(camera: Camera3D, at: Vector3) -> void:
	var space := _world.get_world_3d().direct_space_state
	var target := at + Vector3.UP * 1.0
	var best := Vector3.ZERO
	var room := 0.0
	for stand: Array in STANDS:
		var back := Vector3.BACK.rotated(Vector3.UP, deg_to_rad(stand[0])) * float(stand[1])
		var eye := target + back + Vector3.UP * float(stand[2])
		eye.y = maxf(eye.y, _world.height_at(eye.x, eye.z) + 1.0)
		var ray := PhysicsRayQueryParameters3D.create(target, eye, StillmereWorld.LAYER_WORLD)
		var hit := space.intersect_ray(ray)
		var free: float = target.distance_to(hit["position"] if not hit.is_empty() else eye)
		if hit.is_empty():
			best = eye
			break
		if free > room:
			room = free
			best = target.lerp(hit["position"], 0.85)
	camera.global_position = best
	camera.look_at(target, Vector3.UP)


func _make_mark() -> Node3D:
	var cone := CylinderMesh.new()
	cone.top_radius = 0.18
	cone.bottom_radius = 0.0
	cone.height = 0.45
	var paint := StandardMaterial3D.new()
	paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	paint.albedo_color = MARK_COLOR
	paint.no_depth_test = true
	paint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var mark := MeshInstance3D.new()
	mark.mesh = cone
	mark.material_override = paint
	return mark


## True on a card imitated by the processor (llvmpipe): right shapes, very slow.
static func is_software() -> bool:
	return RenderingServer.get_video_adapter_name().contains("llvmpipe")


## Leaves out what costs most and does not help to recognise a defect.
func make_draft(camera: Camera3D) -> void:
	camera.far = DRAFT_FAR
	_world.sun.shadow_enabled = false
	_world.get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	_world.environment.glow_enabled = false
	_world.environment.volumetric_fog_enabled = false
	for probe in _world.find_children("*", "ReflectionProbe", true, false):
		(probe as ReflectionProbe).visible = false
	# The software card crashes on this filter of the ground.
	var ground: Shader = _world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	RenderingServer.render_loop_enabled = true
