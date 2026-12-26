## Finds the walls, rocks and objects around some points of a land and frames each of them as the
## player sees it, about two metres away: the pictures in which a flat surface shows.
##
## Usage: godot --path . --rendering-method forward_plus res://tools/godot/surface_closeups.tscn \
##   -- <land> <jobs_dir>
## Works as light_lab (same jobs and same views). One more kind of job, {"scan": views.json out,
## "points": [[x, height above ground, z], ...], "rays": 12, "reach": 30, "away": 2.2, "most": 40},
## writes the views it found, with the name of each piece, for the next job to shoot. "light" is
## their hour.
## With "shaders": [paths] a job reads those shader files again; with "atlas": the start of the
## path of two files (`...albedo.png` and `...volume.webp`) it tries another atlas on the kit;
## with "rock": {parameter: value, or the path of a texture} other values on the rock walls.
extends "res://tools/godot/light_lab.gd"

const EYE_TILT := 0.12
## Two views closer than this look at the same surface.
const APART := 2.5


func _run(path: String) -> void:
	var job: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	for file: String in job.get("shaders", []):
		var shader := load(file) as Shader
		shader.code = FileAccess.get_file_as_string(ProjectSettings.globalize_path(file))
	if job.has("scan"):
		await _scan(job)
		DirAccess.rename_absolute(path, path.get_basename() + ".done")
		return
	if job.has("atlas"):
		_wear(job["atlas"])
	if job.has("rock"):
		_carve(job["rock"])
	await super(path)


## Dresses the kit pieces of the land with the atlas files `base`albedo.png and `base`volume.webp.
func _wear(base: String) -> void:
	var worn: Array[ImageTexture] = []
	for end: String in ["albedo.png", "volume.webp"]:
		var image := Image.load_from_file(base + end)
		image.generate_mipmaps()
		worn.append(ImageTexture.create_from_image(image))
	for node: GeometryInstance3D in _world.find_children("*", "GeometryInstance3D", true, false):
		var mesh: Mesh = null
		if node is MeshInstance3D:
			mesh = (node as MeshInstance3D).mesh
		elif node is MultiMeshInstance3D and (node as MultiMeshInstance3D).multimesh != null:
			mesh = (node as MultiMeshInstance3D).multimesh.mesh
		var paints: Array[Material] = [node.material_override]
		for i in mesh.get_surface_count() if mesh != null else 0:
			paints.append(mesh.surface_get_material(i))
			if node is MeshInstance3D:
				paints.append((node as MeshInstance3D).get_surface_override_material(i))
		for paint in paints:
			if paint == null or not paint.has_meta("kit_key"):
				continue
			var kit := paint as ShaderMaterial
			var now := kit.get_shader_parameter("albedo_atlas") as Texture2D
			if now != null and now.resource_path.contains("hollow_plains/h"):
				continue
			kit.set_shader_parameter("albedo_atlas", worn[0])
			kit.set_shader_parameter("normal_atlas", worn[1])
			kit.set_shader_parameter("volume", 1.0)


## Sets the parameters `look` of every material that wears the shader of the rock walls.
func _carve(look: Dictionary) -> void:
	for node: GeometryInstance3D in _world.find_children("*", "GeometryInstance3D", true, false):
		var rock := node.material_override as ShaderMaterial
		if rock == null or not rock.shader.resource_path.ends_with("gorge_rock.gdshader"):
			continue
		for key: String in look:
			var value: Variant = look[key]
			if value is String:
				value = load(value as String)
			elif value is Array:
				value = Vector3(value[0], value[1], value[2])
			rock.set_shader_parameter(key, value)


func _scan(job: Dictionary) -> void:
	RenderingServer.render_loop_enabled = false
	var space := _camera.get_world_3d().direct_space_state
	var rays: int = job.get("rays", 12)
	var away: float = job.get("away", 2.2)
	var found := {}
	var taken: Array[Vector3] = []
	var pieces := {}
	for point: Array in job["points"]:
		var from := Vector3(point[0], _floor(point[0], point[2]) + float(point[1]), point[2])
		# What is streamed in around the camera needs some frames to arrive.
		_camera.global_position = from
		for i in 4:
			await get_tree().physics_frame
		for ray in rays:
			var way := Vector3.FORWARD.rotated(Vector3.UP, TAU * ray / rays)
			var query := PhysicsRayQueryParameters3D.create(
				from, from + way * float(job.get("reach", 30.0))
			)
			var hit := space.intersect_ray(query)
			if hit.is_empty() or hit["collider"] == _world.terrain:
				continue
			var at: Vector3 = hit["position"]
			var normal: Vector3 = hit["normal"]
			var piece := _piece_of(hit["collider"] as Node)
			if normal.y > 0.8 or int(pieces.get(piece, 0)) >= 2:
				continue
			if taken.any(func(other: Vector3) -> bool: return other.distance_to(at) < APART):
				continue
			var side := normal.cross(Vector3.UP).normalized() * away * 0.45
			var eye := at + normal * away + side + Vector3.UP * EYE_TILT
			if not (
				space
				. intersect_ray(PhysicsRayQueryParameters3D.create(eye, at + normal * 0.1))
				. is_empty()
			):
				continue
			taken.append(at)
			pieces[piece] = int(pieces.get(piece, 0)) + 1
			var view_name := "%02d_%s" % [found.size(), piece.validate_filename()]
			found[view_name] = {
				"eye": [eye.x, eye.y - _floor(eye.x, eye.z), eye.z],
				"at": [at.x, at.y, at.z],
				"fov": 60.0,
				"light": job.get("light", "15.5"),
			}
			if found.size() >= int(job.get("most", 40)):
				break
		if found.size() >= int(job.get("most", 40)):
			break
	RenderingServer.render_loop_enabled = true
	var file := FileAccess.open(job["scan"], FileAccess.WRITE)
	file.store_string(JSON.stringify(found, "\t"))
	print("surface_closeups: %d views in %s" % [found.size(), job["scan"]])


## Name of the scene or of the kit piece that owns `node`.
func _piece_of(node: Node) -> String:
	var at := node
	while at != null and at != _world:
		if at.scene_file_path != "":
			return at.scene_file_path.get_file().get_basename()
		at = at.get_parent()
	return "%s-%s" % [node.get_parent().name, node.name]
