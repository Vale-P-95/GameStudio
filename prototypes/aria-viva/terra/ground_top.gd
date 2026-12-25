## Where the air of a land rests, in textures that follow the camera.
##
## `near_heights` and `far_heights` are RG32F: red is the ground (or the water over it), green the
## top of what blocks the wind, both in metres of the world. `near_marks` and `far_marks` are RGBA8:
## friction of trunks (1 is `rough_full_per_m`), crowns overhead, water, a bridge or an eave above.
## Read them with nearest or linear filter at `(xz - window.xy) / window.z`, `window` from
## `window(far)`: (corner x, corner z, side, side of a cell).
##
## The whole land is worked out once on a worker thread; then a window is a plain cut of it, so
## following the camera costs one small upload every `step_cells` cells. Add it to the world and
## call `setup`; wait for `built`.
class_name AirGround
extends Node

## The land is worked out and the textures hold it.
signal built
## A window moved by whole cells: who keeps a moving field on it has to shift it as much.
signal moved(far: bool, cells: Vector2i)

const Job := preload("ground_job.gd")
const RULES := "data/ground.json"

var near_heights: ImageTexture
var near_marks: ImageTexture
var far_heights: ImageTexture
var far_marks: ImageTexture
## (ground, top, drag of the plants, 0) for HeavyAir; made only after `with_flow` is set.
var near_flow: ImageTexture
var far_flow: ImageTexture
var with_flow := false
## The camera to follow; the one of the viewport if null.
var camera: Camera3D
var job: Job
## Milliseconds of the main thread spent on reading the scene, in all and in the worst frame.
var collect_ms := 0.0
var worst_ms := 0.0

var _rules: Dictionary = {}
var _todo: Array[Node] = []
var _shapes: Dictionary[Shape3D, Array] = {}
var _task := -1
var _cells: Array[Vector2i] = [Vector2i.ZERO, Vector2i.ZERO]


## Starts reading `world` (a land of the game: it has a `terrain`). `water` is the block of the
## same name in the air file of the land. False if the land has no terrain to read.
func setup(world: Node3D, water: Dictionary = {}) -> bool:
	var folder := (get_script() as Script).resource_path.get_base_dir()
	_rules = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join(RULES)))
	job = Job.new()
	job.rules = _rules
	if not _read_terrain(world.get("terrain")):
		return false
	_read_water(world.get("layout"), water)
	_todo.assign([world])
	set_process(true)
	return true


func is_built() -> bool:
	return near_heights != null


## Corner x, corner z, side and side of a cell of a window, in metres.
func window(far: bool) -> Vector4:
	var spec := _spec(far)
	var cell := float(spec["cell_m"])
	var origin := job.far_origin if far else job.near_origin
	var at := origin + Vector2(_cells[int(far)]) * cell
	return Vector4(at.x, at.y, cell * float(spec["cells"]), cell)


## The texture as the rendering device knows it, for a compute shader. On the render thread.
func device_texture(texture: Texture2D) -> RID:
	return RenderingServer.texture_get_rd_texture(texture.get_rid())


## Ground and top at a place, in metres; the edge of the land goes on for ever.
func heights_at(x: float, z: float) -> Vector2:
	var image := job.near_heights
	var cell := float(_rules["near"]["cell_m"])
	var at := Vector2i(((Vector2(x, z) - job.near_origin) / cell).floor())
	at = at.clamp(Vector2i.ZERO, image.get_size() - Vector2i.ONE)
	var pair := image.get_pixelv(at)
	return Vector2(pair.r, pair.g)


## Height of the bottom of the valley around a place: the ground under which only `share` of the
## land lies within `reach` metres. The low air is measured from here, on a ridge and in a gorge.
func floor_around(at: Vector3, reach: float, share: float) -> float:
	var found := PackedFloat32Array()
	var step := reach / 8.0
	for j in range(-8, 9):
		for i in range(-8, 9):
			var by := Vector2(i, j) * step
			if by.length() <= reach:
				found.append(heights_at(at.x + by.x, at.z + by.y).x)
	found.sort()
	return found[int(share * (found.size() - 1))]


## Where the camera is, in the world.
func eye() -> Vector3:
	var lens := camera if is_instance_valid(camera) else get_viewport().get_camera_3d()
	return lens.global_position if lens != null else Vector3.ZERO


## Moves the windows over a place. True when at least one of them changed.
func follow(at: Vector3) -> bool:
	var changed := false
	for far: bool in [false, true]:
		var spec := _spec(far)
		var step := int(spec["step_cells"])
		var half := int(spec["cells"]) / 2
		var image := job.far_heights if far else job.near_heights
		var origin := job.far_origin if far else job.near_origin
		var here := (Vector2(at.x, at.z) - origin) / float(spec["cell_m"]) - Vector2.ONE * half
		var before := _cells[int(far)]
		# Half a step of slack, or a camera on the line would flip the window at every frame.
		var away := (here - Vector2(before)).abs()
		var ready_before := (far_heights if far else near_heights) != null
		if ready_before and maxf(away.x, away.y) < step:
			continue
		var to := Vector2i((here / step).round()) * step
		to = to.clamp(Vector2i.ZERO, image.get_size() - Vector2i.ONE * half * 2)
		if to == before and ready_before:
			continue
		_cells[int(far)] = to
		_upload(far, Rect2i(to, Vector2i.ONE * half * 2))
		moved.emit(far, to - before)
		changed = true
	return changed


## A picture of a window or of the whole land from above, north up, to look at with one's own
## eyes: ground in greys with its slope, blue water, red obstacles, green friction, yellow spans.
func picture(far: bool, whole := false) -> Image:
	var heights := job.far_heights if far else job.near_heights
	var marks := job.far_marks if far else job.near_marks
	var side := int(_spec(far)["cells"])
	var area := Rect2i(_cells[int(far)], Vector2i.ONE * side)
	if whole:
		area = Rect2i(Vector2i.ONE * side / 2, heights.get_size() - Vector2i.ONE * side)
	var least := INF
	var most := -INF
	for j in range(area.position.y, area.end.y):
		for i in range(area.position.x, area.end.x):
			var height := heights.get_pixel(i, j).r
			least = minf(least, height)
			most = maxf(most, height)
	var out := Image.create_empty(area.size.x, area.size.y, false, Image.FORMAT_RGB8)
	var last := heights.get_size() - Vector2i.ONE
	for j in area.size.y:
		for i in area.size.x:
			var at := area.position + Vector2i(i, j)
			var pair := heights.get_pixelv(at)
			var beside := heights.get_pixelv((at + Vector2i.ONE).min(last)).r
			var mark := marks.get_pixelv(at)
			var level := (pair.r - least) / maxf(most - least, 0.01)
			var shade := clampf(0.2 + 0.6 * level + (pair.r - beside) * 0.06, 0.0, 1.0)
			var tint := Color(shade, shade, shade)
			tint = tint.lerp(Color(0.1, 0.4, 0.9), mark.b * 0.8)
			tint = tint.lerp(Color(0.1, 0.6, 0.2), maxf(minf(mark.r * 3.0, 0.8), mark.g * 0.25))
			tint = tint.lerp(Color(1.0, 0.85, 0.1), mark.a * 0.6)
			var tall := clampf((pair.g - pair.r) / 8.0, 0.0, 1.0)
			if tall > 0.0:
				tint = tint.lerp(Color(1.0, 0.15, 0.1), 0.35 + 0.65 * tall)
			out.set_pixel(i, j, tint)
	return out


func _process(_delta: float) -> void:
	if not _todo.is_empty():
		_collect()
		return
	if _task >= 0:
		if not WorkerThreadPool.is_task_completed(_task):
			return
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
		follow(eye())
		built.emit()
		return
	if is_built():
		follow(eye())


func _exit_tree() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1


func _spec(far: bool) -> Dictionary:
	return _rules["far" if far else "near"]


func _upload(far: bool, area: Rect2i) -> void:
	var heights := (job.far_heights if far else job.near_heights).get_region(area)
	var marks := (job.far_marks if far else job.near_marks).get_region(area)
	if far:
		far_heights = _put(far_heights, heights)
		far_marks = _put(far_marks, marks)
	else:
		near_heights = _put(near_heights, heights)
		near_marks = _put(near_marks, marks)
	if not with_flow:
		return
	var land := (job.far_flow if far else job.near_flow).get_region(area)
	if far:
		far_flow = _put(far_flow, land)
	else:
		near_flow = _put(near_flow, land)


## The texture stays the same object for its whole life: its RID can be kept.
func _put(texture: ImageTexture, image: Image) -> ImageTexture:
	if texture == null:
		return ImageTexture.create_from_image(image)
	texture.update(image)
	return texture


## Copies the heights region by region, straight from the images of Terrain3D.
func _read_terrain(terrain: Object) -> bool:
	if terrain == null or terrain.get("data") == null:
		return false
	var regions: Array = terrain.get("data").call("get_regions_active")
	if regions.is_empty():
		return false
	var side := int(terrain.get("region_size"))
	var least := Vector2i.MAX
	var most := Vector2i.MIN
	var rows: Dictionary[Vector2i, PackedFloat32Array] = {}
	for region: Object in regions:
		var at: Vector2i = region.get("location")
		var image := region.get("height_map") as Image
		if image.get_format() != Image.FORMAT_RF:
			push_warning("AirGround: a region of the terrain is not in RF")
			return false
		rows[at] = image.get_data().slice(0, side * side * 4).to_float32_array()
		least = least.min(at)
		most = most.max(at)
	var count := most - least + Vector2i.ONE
	var empty := PackedFloat32Array()
	empty.resize(side)
	empty.fill(NAN)
	var heights := PackedFloat32Array()
	for j in count.y * side:
		for i in count.x:
			var region := least + Vector2i(i, j / side)
			var from := (j % side) * side
			heights.append_array(
				rows[region].slice(from, from + side) if rows.has(region) else empty
			)
	job.heights = heights
	job.columns = count.x * side
	job.spacing = float(terrain.get("vertex_spacing"))
	job.corner = Vector2(least * side) * job.spacing
	return true


func _read_water(layout: Object, water: Dictionary) -> void:
	if layout == null:
		return
	var data: Dictionary = layout.get("data")
	if layout.call("has_water"):
		job.pools.append(
			{
				"centre": Vector2.ZERO,
				"half": Vector2(INF, INF),
				"level": float(layout.call("water_level"))
			}
		)
	for key: String in water.get("pools", []):
		var pool: Dictionary = data[key]
		job.pools.append(
			{
				"centre": Vector2(pool["c"][0], pool["c"][1]),
				"half": Vector2(pool["a"], pool["b"]),
				"level": float(pool["y"])
			}
		)
	for spec: Dictionary in water.get("streams", []):
		var line: Variant = data[spec["key"]]
		var points := PackedVector2Array()
		for spot: Array in line["pts"] if line is Dictionary else line:
			points.append(Vector2(spot[0], spot[1]))
		job.streams.append(
			{
				"points": points,
				"width": float(spec["width_m"]),
				"depth": float(water.get("stream_depth_m", 0.0))
			}
		)


## Walks the scene a few milliseconds per frame and copies what stands on the ground.
func _collect() -> void:
	var from := Time.get_ticks_usec()
	var limit := float(_rules["collect_ms_per_frame"]) * 1000.0
	while not _todo.is_empty() and Time.get_ticks_usec() - from < limit:
		var node: Node = _todo.pop_back()
		if not is_instance_valid(node):
			continue
		if node is StaticBody3D and not node is AnimatableBody3D:
			_read_body(node as StaticBody3D)
		_todo.append_array(node.get_children())
	var spent := (Time.get_ticks_usec() - from) / 1000.0
	collect_ms += spent
	worst_ms = maxf(worst_ms, spent)
	if _todo.is_empty():
		_shapes.clear()
		_task = WorkerThreadPool.add_task(job.run, false, "Air: ground of the land")


func _read_body(body: StaticBody3D) -> void:
	if body.collision_layer & int(_rules["collision_layer"]) == 0:
		return
	var trees: Dictionary = _rules["trees"]
	var kind := String(body.get_meta(&"floor", ""))
	var soft := false
	for pattern: String in trees["soft_kinds"]:
		soft = soft or kind.match(pattern)
	for child in body.get_children():
		var collider := child as CollisionShape3D
		if collider == null or collider.disabled or collider.shape == null:
			continue
		_read_shape(collider.shape, collider.global_transform, soft, trees)


func _read_shape(shape: Shape3D, place: Transform3D, soft: bool, trees: Dictionary) -> void:
	var radius := 0.0
	var tall := 0.0
	if shape is CylinderShape3D:
		radius = (shape as CylinderShape3D).radius
		tall = (shape as CylinderShape3D).height
	elif shape is CapsuleShape3D:
		radius = (shape as CapsuleShape3D).radius
		tall = (shape as CapsuleShape3D).height
	var over := place.origin.y + tall * 0.5
	# A standing pole is a trunk; a wide low cylinder is a solid like the others.
	if radius > 0.0 and tall > radius * 2.0 * float(trees["trunk_aspect"]):
		job.trunks.append(Vector4(place.origin.x, place.origin.z, radius, over))
		return
	if not _shapes.has(shape):
		_shapes[shape] = _points_of(shape)
	var known := _shapes[shape]
	if known.is_empty():
		return
	var box: AABB = place * (known[2] as AABB)
	if soft:
		var middle := box.get_center()
		var crown := maxf(box.size.x, box.size.z) * 0.5
		job.plants.append(Vector4(middle.x, middle.z, crown, box.end.y))
		return
	var limits: Dictionary = _rules["obstacles"]
	if (
		box.size.y < float(limits["min_height_m"])
		or maxf(box.size.x, box.size.z) < float(limits["min_side_m"])
	):
		return
	job.solids.append([known[0], place, known[1]])


## Points of a shape, true if they are faces, and the box around them. Empty for other shapes.
func _points_of(shape: Shape3D) -> Array:
	var points := PackedVector3Array()
	var faces := false
	if shape is ConcavePolygonShape3D:
		points = (shape as ConcavePolygonShape3D).get_faces()
		faces = true
	elif shape is ConvexPolygonShape3D:
		points = (shape as ConvexPolygonShape3D).points
	elif shape is BoxShape3D:
		var box := BoxMesh.new()
		box.size = (shape as BoxShape3D).size
		points = box.get_faces()
		faces = true
	elif shape is CylinderShape3D:
		var drum := CylinderMesh.new()
		drum.top_radius = (shape as CylinderShape3D).radius
		drum.bottom_radius = drum.top_radius
		drum.height = (shape as CylinderShape3D).height
		drum.radial_segments = 12
		points = drum.get_faces()
		faces = true
	if points.is_empty():
		return []
	var around := AABB(points[0], Vector3.ZERO)
	for point in points:
		around = around.expand(point)
	return [points, faces, around]
