## Dresses the steep banks of a land with modelled rock: faces with beds, joints and ledges on
## the walls, broken blocks at their foot. It reads only the height of the ground, so the rock
## follows by itself any hill, terrace or gorge the level gains later.
class_name CliffDressing
extends Node3D

const DIR := "res://assets/art/3d/environments/rocks/"
const SHADER := preload("res://assets/art/shaders/storybook_cliff.gdshader")
const LAYER_WORLD := 1
## Distance (m) at which each level of detail gives way to the next.
const LOD_ENDS: Array[float] = [34.0, 95.0]
## Step of the search for steep ground, and base of the slope measure (m).
const SEARCH_STEP := 3.0
const SLOPE_BASE := 3.0
## Height of a face above its origin and depth of its top (m, at scale 1).
const FACE_HEIGHT := 5.2
const FACE_DEPTH := 3.0
## Sizes used, so that the collision shapes are few and shared.
const SIZES: Array[float] = [0.8, 1.05, 1.4]
## A face comes this far out of the hill, so that it hides the ground behind it (m).
const COME_OUT := 0.7
## A face kept under the rim may still show this much over it (m).
const RIM_OVER := 0.25
## A base goes this far under the lowest ground below it, so no side hangs in the air (m).
const SEAT_MARGIN := 0.15
## The most a piece sinks to seat its base, as a share of its height above its origin: the
## rest stays in sight also where the ground drops away sharply.
const FACE_SEAT := 0.35
const SCREE_SEAT := 0.5
## Side of the groups drawn together (m).
const CELL := 64.0

static var _meshes: Dictionary[String, Mesh] = {}

var _spec: Dictionary = {}
var _half := 0.0
var _height_source: Callable
var _material: ShaderMaterial
var _shapes: Dictionary[String, Shape3D] = {}
var _taken: Dictionary[Vector2i, Array] = {}
var _clear: Dictionary[Vector2i, bool] = {}
var _placed: Dictionary[String, int] = {}


## Lets go of what the land just left has loaded (LandMemory).
static func forget() -> void:
	_meshes.clear()


## `spec`: seed, faces and scree (names of models), min_slope (rise over run), spacing (m),
## scree_spacing (m), clear (m kept free around paths and objects), visible_to (m), colours
## (light, mid, dark, top), sizes (few: each has its own collision), clear_objects (m, when it is
## not the same as for the paths), bed_metres (height of the painted beds), depth (share of the
## thickness of the faces), folds (0-1, see
## the shader), skip (areas [x0, x1, z0, z1] with walls of their own), under_rim (true: no
## face rises over the ground behind the wall), flush (areas [x0, x1, z0, z1] where the faces
## sink until their tops meet the ground behind them), steeper (areas [x0, x1, z0, z1, min_slope]
## where only steeper ground is rock), library, library_metres, library_depth
## (rock of the library over the faces, see LibraryRock).
## `height_at` is a Callable(x, z) -> float.
func build(
	spec: Dictionary,
	patches: Dictionary,
	layout: StillmereLayout,
	terrain_size: float,
	height_at: Callable
) -> void:
	_spec = spec
	_half = terrain_size * 0.5 - SLOPE_BASE * 3.0
	_height_source = height_at
	_material = ShaderMaterial.new()
	_material.shader = SHADER
	for key: String in spec.get("colours", {}):
		_material.set_shader_parameter("%s_color" % key, Color(spec["colours"][key]))
	_material.set_shader_parameter("folds", float(spec.get("folds", 0.0)))
	if spec.has("bed_metres"):
		_material.set_shader_parameter("bed_metres", float(spec["bed_metres"]))
	LibraryRock.wear(_material, spec)
	GroundPatches.apply(_material, patches)
	_keep_clear(layout)
	var groups: Dictionary[String, Array] = {}
	_find_places(groups)
	for key: String in groups:
		_add_group(key, groups[key])
	_taken.clear()
	_clear.clear()


## Pieces placed of a model ("cliff_a"), or of all of them with an empty name.
func placed(model: String = "") -> int:
	if model != "":
		return _placed.get(model, 0)
	var total := 0
	for key in _placed:
		total += _placed[key]
	return total


func _find_places(groups: Dictionary[String, Array]) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(_spec.get("seed", 1))
	var steep := float(_spec["min_slope"])
	var walls: Array[Vector3] = []
	var feet: Array[Vector3] = []
	var count := int(_half * 2.0 / SEARCH_STEP)
	for i in count:
		for j in count:
			var x := -_half + (i + rng.randf()) * SEARCH_STEP
			var z := -_half + (j + rng.randf()) * SEARCH_STEP
			var rise := _rise(x, z)
			var slope := rise.length()
			var least := _least_slope(Vector3(x, 0.0, z), steep)
			if slope > least:
				walls.append(Vector3(x, slope, z))
			elif slope > 0.04:
				# The foot of a wall: gentle here, steep a few metres uphill.
				var up := Vector2(x, z) + rise / slope * 5.0
				if _rise(up.x, up.y).length() > least:
					feet.append(Vector3(x, slope, z))
	_shuffle(walls, rng)
	_shuffle(feet, rng)
	var faces: Array = _spec["faces"]
	var sizes: Array = _spec.get("sizes", SIZES)
	for at in walls:
		var size := float(sizes[rng.randi() % sizes.size()])
		if _is_clear(at) and _take(at, float(_spec["spacing"]) * size):
			var sink := maxf(0.4, FACE_HEIGHT - FACE_DEPTH * at.y) * size
			if _spec.get("under_rim", false):
				sink = maxf(sink, _over_rim(at, size))
			var model := String(faces[rng.randi() % faces.size()])
			if _within("flush", at):
				sink = maxf(sink, _flush(model, at, size)) + 2.0
			_put(groups, model, at, size, sink, rng)
	_taken.clear()
	var scree: Array = _spec["scree"]
	for at in feet:
		var size := float(sizes[rng.randi() % sizes.size()])
		if _is_clear(at) and _take(at, float(_spec["scree_spacing"]) * size):
			_put(groups, String(scree[rng.randi() % scree.size()]), at, size, 0.05, rng)


## How deep a face must sink to end level with the highest ground just behind it (m).
func _over_rim(at: Vector3, size: float) -> float:
	var up := _rise(at.x, at.z).normalized()
	var here: float = _height_source.call(at.x, at.z)
	var rim := here
	for step: float in [1.5, 3.0, 4.5, 6.0]:
		rim = maxf(rim, float(_height_source.call(at.x + up.x * step, at.z + up.y * step)))
	return FACE_HEIGHT * size - (rim - here) - RIM_OVER


## How deep a face must sink to end level with the lowest ground its rock reaches back to: on
## a narrow spur the flat top of a face would hang in the air over the far side.
func _flush(model: String, at: Vector3, size: float) -> float:
	var mesh := mesh_of(model)
	if mesh == null:
		return 0.0
	var box := mesh.get_aabb()
	var up := _rise(at.x, at.z).normalized()
	var side := Vector2(-up.y, up.x)
	var here: float = _height_source.call(at.x, at.z)
	var deep := -box.position.z * size * float(_spec.get("depth", 1.0))
	var low := INF
	for share: float in [0.4, 0.7, 1.0]:
		for across: float in [-0.35, 0.0, 0.35]:
			var back := Vector2(at.x, at.z) + up * deep * share + side * box.size.x * size * across
			low = minf(low, float(_height_source.call(back.x, back.y)))
	return box.end.y * size - (low - here) - RIM_OVER


## Rise over run from which the ground is rock at a spot: `steeper` has turf on its lesser banks.
func _least_slope(at: Vector3, usual: float) -> float:
	for area: Array in _spec.get("steeper", []):
		if at.x > area[0] and at.x < area[1] and at.z > area[2] and at.z < area[3]:
			return maxf(usual, float(area[4]))
	return usual


## True when `at` lies in one of the areas [x0, x1, z0, z1] listed under `key`.
func _within(key: String, at: Vector3) -> bool:
	for area: Array in _spec.get(key, []):
		if at.x > area[0] and at.x < area[1] and at.z > area[2] and at.z < area[3]:
			return true
	return false


## Uphill direction with the slope (rise over run) as its length.
func _rise(x: float, z: float) -> Vector2:
	var b := SLOPE_BASE
	var east: float = _height_source.call(x + b, z)
	var west: float = _height_source.call(x - b, z)
	var south: float = _height_source.call(x, z + b)
	var north: float = _height_source.call(x, z - b)
	return Vector2(east - west, south - north) / (b * 2.0)


## Adds a piece that turns its back to the hill, at least `sink` metres into the ground.
func _put(
	groups: Dictionary[String, Array],
	model: String,
	at: Vector3,
	size: float,
	sink: float,
	rng: RandomNumberGenerator
) -> void:
	var rise := _rise(at.x, at.z)
	var turn := atan2(-rise.x, -rise.y) + rng.randf_range(-0.16, 0.16)
	var height: float = _height_source.call(at.x, at.z)
	var thick := float(_spec.get("depth", 1.0))
	var basis := Basis(Vector3.UP, turn).scaled_local(Vector3(size, size, size * thick))
	var out := -rise.normalized() * (COME_OUT * thick if at.y > float(_spec["min_slope"]) else 0.0)
	var spot := Transform3D(basis, Vector3(at.x + out.x, height, at.z + out.y))
	spot.origin.y -= _seat(model, spot, size, sink)
	var key := "%s_%d_%d" % [model, floori(at.x / CELL), floori(at.z / CELL)]
	if not groups.has(key):
		groups[key] = []
	groups[key].append([model, size, spot])


## `sink`, or more when the ground drops away under the width of the base of the piece. `spot`
## is the piece before sinking, at the height of the ground of its place.
func _seat(model: String, spot: Transform3D, size: float, sink: float) -> float:
	var mesh := mesh_of(model)
	if mesh == null:
		return sink
	var box := mesh.get_aabb()
	var low := spot.origin.y
	for share: float in [0.05, 0.275, 0.5, 0.725, 0.95]:
		var x := box.position.x + box.size.x * share
		for z: float in [box.position.z * 0.4, 0.0, box.end.z * 0.6]:
			var under := spot * Vector3(x, 0.0, z)
			low = minf(low, float(_height_source.call(under.x, under.z)))
	# The bottom of the model is under its origin by box.position.y already.
	var need := spot.origin.y - low + box.position.y * size + SEAT_MARGIN
	var most := box.end.y * size * (SCREE_SEAT if _spec["scree"].has(model) else FACE_SEAT)
	return maxf(sink, minf(need, most))


func _add_group(key: String, pieces: Array) -> void:
	var model := String(pieces[0][0])
	var mesh := mesh_of(model)
	if mesh == null:
		push_warning("CliffDressing: %s is not complete" % model)
		return
	var origin: Vector3 = (pieces[0][2] as Transform3D).origin
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = mesh
	multi.instance_count = pieces.size()
	var body := StaticBody3D.new()
	body.name = "%s_body" % key
	body.collision_layer = LAYER_WORLD
	body.position = origin
	for i in pieces.size():
		var at: Transform3D = pieces[i][2]
		at.origin -= origin
		multi.set_instance_transform(i, at)
		var part := CollisionShape3D.new()
		part.shape = _shape_of(model, float(pieces[i][1]))
		part.transform = at.orthonormalized()
		body.add_child(part)
	var instance := MultiMeshInstance3D.new()
	instance.name = key
	instance.set_meta("model", model)
	instance.position = origin
	instance.multimesh = multi
	instance.material_override = _material
	instance.visibility_range_end = float(_spec.get("visible_to", 600.0))
	add_child(instance)
	_add_shadow(instance)
	add_child(body)
	_placed[model] = placed(model) + pieces.size()


## The shadow of a cliff starts from the second level: the sun draws it up to four times.
func _add_shadow(source: MultiMeshInstance3D) -> void:
	var multi := source.multimesh.duplicate() as MultiMesh
	multi.mesh = mesh_of(source.get_meta("model"), 1)
	var caster := MultiMeshInstance3D.new()
	caster.name = "Shadow"
	caster.multimesh = multi
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.visibility_range_end = minf(source.visibility_range_end, LandDressing.SHADOW_RANGE)
	source.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	source.add_child(caster)


## Mesh of a model with its levels of detail, from the level `finest` on. Null when a file is
## missing.
static func mesh_of(model: String, finest: int = 0) -> Mesh:
	var key := "%s|%d" % [model, finest]
	if _meshes.has(key):
		return _meshes[key]
	var levels: Array[Mesh] = []
	for level in range(finest, LOD_ENDS.size() + 1):
		var source := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, level])
		if source == null:
			return null
		levels.append(source)
	var joined := ArrayMesh.new()
	LodMesh.join(joined, levels, LOD_ENDS.slice(0, levels.size() - 1))
	_meshes[key] = joined
	return joined


## Collision of a model at one of the SIZES, from its coarsest level.
func _shape_of(model: String, size: float) -> Shape3D:
	var key := "%s_%.2f" % [model, size]
	if not _shapes.has(key):
		var last := LOD_ENDS.size()
		var source := LandDressing.mesh_from_scene("%s%s_LOD%d.glb" % [DIR, model, last])
		var faces := source.get_faces()
		for i in faces.size():
			faces[i] *= Vector3(size, size, size * float(_spec.get("depth", 1.0)))
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		_shapes[key] = shape
	return _shapes[key]


func _keep_clear(layout: StillmereLayout) -> void:
	for spot: Array in layout.data.get("no_cliffs", []):  # built slopes: walls, not rock
		_clear_disc(Vector2(float(spot[0]), float(spot[1])), float(spot[2]))
	var margin := float(_spec.get("clear", 6.0))
	var paths := layout.paths()
	for key: String in paths:
		var points: Array = paths[key]["pts"]
		for i in points.size() - 1:
			var a := Vector2(float(points[i][0]), float(points[i][1]))
			var b := Vector2(float(points[i + 1][0]), float(points[i + 1][1]))
			var steps := maxi(1, int(a.distance_to(b) / 2.0))
			for step in steps + 1:
				_clear_disc(a.lerp(b, float(step) / steps), margin)
	var beside := float(_spec.get("clear_objects", margin))
	for item: Dictionary in layout.data.get("objects", []):
		_clear_disc(Vector2(float(item["x"]), float(item["z"])), beside)


func _clear_disc(center: Vector2, radius: float) -> void:
	var reach := ceili(radius / 2.0)
	var base := Vector2i((center / 2.0).floor())
	for dx in range(-reach, reach + 1):
		for dz in range(-reach, reach + 1):
			if Vector2(dx, dz).length() * 2.0 <= radius:
				_clear[base + Vector2i(dx, dz)] = true


func _is_clear(at: Vector3) -> bool:
	if _within("skip", at):
		return false
	return not _clear.has(Vector2i(floori(at.x / 2.0), floori(at.z / 2.0)))


## Takes the place when no other piece is nearer than `spacing`. The distance counts the
## height too: on a tall wall the faces stack in rows.
func _take(at: Vector3, spacing: float) -> bool:
	var spot := Vector3(at.x, float(_height_source.call(at.x, at.z)), at.z)
	var cell := Vector2i(floori(at.x / 8.0), floori(at.z / 8.0))
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for other: Vector3 in _taken.get(cell + Vector2i(dx, dz), []):
				if other.distance_to(spot) < spacing:
					return false
	if not _taken.has(cell):
		_taken[cell] = []
	_taken[cell].append(spot)
	return true


func _shuffle(list: Array[Vector3], rng: RandomNumberGenerator) -> void:
	for i in range(list.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var kept := list[i]
		list[i] = list[j]
		list[j] = kept
