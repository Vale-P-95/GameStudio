## Scatters the vegetation and rocks of a land with MultiMesh, from a JSON rule list
## (data/<land>_dressing.json). Everything is deterministic: the same seed gives the same land.
## Props have no collision, except the trunks (`trunk`) and the boulders (`solid`).
## A candidate position is rejected when it is outside its height or slope range, on a path, or
## inside a point of interest.
class_name LandDressing
extends Node3D

## Distance at which a stone one metre wide stops casting a shadow (m).
const SHADOW_REACH := 75.0
## Side of the cells of the "keep clear" grid (m).
const CLEAR_CELL := 4.0
## Side of the squares that hold the rooms of the trunks: no room is wider (m).
const ROOM_CELL := 16.0
const LAYER_WORLD := 1
## Height of the floating leaves over still water (m).
const AFLOAT := 0.03
## Distance from a path centre line that stays free of props (m).
const PATH_CLEARANCE := 3.0
## Sample distance for the slope check (m).
const SLOPE_STEP := 2.0
## Points around a trunk where the ground is read (`seat`).
const SEAT_POINTS := 8
## A patch that hugs the ground reads the slope over this step (m) and never leans more.
const HUG_STEP := 0.6
const HUG_LIMIT := 0.9
## Attempts per requested instance before the rule gives up.
const ATTEMPTS_PER_INSTANCE := 6
## The same for a rule that grows only in one zone, where most candidates fall outside.
const ATTEMPTS_IN_ZONE := 30
## Cell side of a rule that does not name one, as a share of its visibility range, and the
## smallest side used (m).
const CELL_SHARE := 0.5
const MIN_CELL := 48.0
## The shadows of the sun end at 190 m (DayNightCycle); a cell reaches a little further.
const SHADOW_RANGE := 220.0
const DEFAULT_RANGE := 300.0
## Beyond their last level of detail the trees of this many cells on each side are drawn as one
## block: the far forest costs a tenth of the draw calls and looks the same.
const FAR_BLOCK := 3
## Wide cells join two by two, or the blocks draw too many trees out of the view.
const FAR_WIDE := 32.0
## Cells wider than this (m) are not joined: the block would begin too far away.
const FAR_CELL_LIMIT := 48.0
## A block that would begin past this share of the distance where the trees vanish is not worth it.
const FAR_SHARE := 0.75
## A joined tree takes its thinnest level (ThinMesh) at this many times the distance where the
## last model begins, when the change that leads there is over; a shadow does it from THIN_SHADOW
## (m): nobody counts its leaves.
const THIN_FROM := 2.5
const THIN_SHADOW := 70.0
const WIND_MATERIAL := "res://src/vfx/wind_foliage.tres"
const STONE_SHADER := preload("res://assets/art/shaders/storybook_stone.gdshader")
const OUTLINE_SHADER := "res://assets/art/shaders/land_line.gdshader"

static var _ink: ShaderMaterial

var _rules: Array = []
var _seed := 1
var _history: ScatterHistory
var _blocked: Dictionary[Vector2i, bool] = {}
var _height_source: Callable
var _half := 0.0
var _fields: Array = []
var _layout: StillmereLayout
var _zones: LandZones
var _patches: Dictionary = {}
## Free radius (m) of the points of interest that do not keep the usual share of theirs.
var _clearings: Dictionary = {}
var _trunks := TrunkBodies.new()
var _lanes: WalkLanes
## Cells close to the objects of the layout, by distance (`off_objects`).
var _by_objects: Dictionary[float, Dictionary] = {}
var _hulls: Dictionary[Mesh, ConvexPolygonShape3D] = {}
## Trunks and rocks that keep their own room: x, z and radius, by squares of ROOM_CELL.
var _rooms: Dictionary[Vector2i, PackedVector3Array] = {}


## Reads the rule file. Returns null when it is missing or not valid JSON.
static func load_rules(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


## Builds all the rules of `rules` over a land of `terrain_size` metres.
## `height_at` is a Callable(x, z) -> float. `layout` supplies paths and POIs to keep clear.
## `zones` is needed only by rules with `zone` (grow where that zone is) or `zone_tint`.
func build(
	rules: Dictionary,
	layout: StillmereLayout,
	terrain_size: float,
	height_at: Callable,
	zones: LandZones = null
) -> void:
	_layout = layout
	_zones = zones
	_patches = rules.get("patches", {})
	_clearings = rules.get("clearings", {})
	_rules = rules.get("rules", [])
	_seed = int(rules.get("seed", 1))
	_height_source = height_at
	_half = terrain_size / 2.0
	_fields = layout.data.get("fields", [])
	_mark_blocked(layout)
	var base: Dictionary = layout.data.get("scatter_base", {})
	if base.is_empty():
		for rule: Dictionary in _rules:
			_scatter(rule)
		return
	# One rejected candidate more would move every plant after it: see ScatterHistory.
	var cleared := _blocked
	_layout = ScatterHistory.before(layout, base)
	_blocked = {}
	_mark_blocked(_layout)
	_history = ScatterHistory.new(cleared, _blocked, base, CLEAR_CELL)
	for rule: Dictionary in _rules:
		_scatter(rule)
	_layout = layout
	_blocked = cleared
	_history = null
	_by_objects.clear()


## Number of instances placed by the rule with this id (0 when unknown).
func placed(rule_id: String) -> int:
	var total := 0
	for node in get_children():
		if node.get_meta("rule_id", "") == rule_id:
			total += (node as MultiMeshInstance3D).multimesh.instance_count
	return total


## Level (m) where the plants of a rule with `afloat` lie: just over the water of the land.
func float_level() -> float:
	return _layout.water_level() + AFLOAT


## True on the paths and in the open part of the points of interest.
func is_kept_clear(x: float, z: float) -> bool:
	return _is_blocked(x, z)


func _mark_blocked(layout: StillmereLayout) -> void:
	_lanes = WalkLanes.new(layout)
	var paths := layout.paths()
	for key: String in paths:
		var pts: Array = paths[key]["pts"]
		for i in pts.size() - 1:
			var a := Vector2(float(pts[i][0]), float(pts[i][1]))
			var b := Vector2(float(pts[i + 1][0]), float(pts[i + 1][1]))
			var steps := maxi(1, int(a.distance_to(b) / (CLEAR_CELL * 0.5)))
			for s in steps + 1:
				_block_disc(a.lerp(b, float(s) / steps), PATH_CLEARANCE)
	for spot: Array in layout.data.get("trodden", []):
		_block_disc(Vector2(float(spot[0]), float(spot[1])), float(spot[2]), spot.size() < 4)
	for entry: Dictionary in layout.pois():
		var reach := float(_clearings.get(entry["id"], float(entry["r"]) * 0.6))
		_block_disc(Vector2(float(entry["x"]), float(entry["z"])), reach)


## `hard` = false keeps the plants out but lets a tree stand at the edge: see ScatterHistory.
func _block_disc(center: Vector2, radius: float, hard := true) -> void:
	var reach := int(ceil(radius / CLEAR_CELL))
	var base := Vector2i(floori(center.x / CLEAR_CELL), floori(center.y / CLEAR_CELL))
	for dx in range(-reach, reach + 1):
		for dz in range(-reach, reach + 1):
			var cell := base + Vector2i(dx, dz)
			var middle := (Vector2(cell) + Vector2(0.5, 0.5)) * CLEAR_CELL
			if middle.distance_to(center) <= radius + CLEAR_CELL * 0.5:
				_blocked[cell] = hard or _blocked.get(cell, false)


func _is_blocked(x: float, z: float) -> bool:
	return _blocked.has(Vector2i(floori(x / CLEAR_CELL), floori(z / CLEAR_CELL)))


## True inside a ploughed field of the layout (`fields`: centre, size, yaw).
func _in_field(x: float, z: float) -> bool:
	for field: Dictionary in _fields:
		var offset := Vector2(x - float(field["c"][0]), z - float(field["c"][1]))
		var local := offset.rotated(deg_to_rad(float(field["yaw"]))).abs()
		if local.x < float(field["size"][0]) * 0.5 and local.y < float(field["size"][1]) * 0.5:
			return true
	return false


## True within `reach` metres of an object of the layout (houses, walls, trees): by cells.
func _near_object(x: float, z: float, reach: float) -> bool:
	if not _by_objects.has(reach):
		var paths_and_pois := _blocked
		_blocked = {}
		for item: Dictionary in _layout.data.get("objects", []):
			_block_disc(Vector2(float(item["x"]), float(item["z"])), reach)
		_by_objects[reach] = _blocked
		_blocked = paths_and_pois
	return _by_objects[reach].has(Vector2i(floori(x / CLEAR_CELL), floori(z / CLEAR_CELL)))


## Takes a disc of `room` metres that no other trunk enters. `clear` more metres around the
## centre must be free of paths and points of interest: a giant has roots.
func _take_room(x: float, z: float, room: float, clear: float) -> bool:
	if clear > 0.0:
		for i in 8:
			var way := Vector2.from_angle(TAU * i / 8.0) * clear
			if _is_blocked(x + way.x, z + way.y):
				return false
	var cell := Vector2i(floori(x / ROOM_CELL), floori(z / ROOM_CELL))
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for other in _rooms.get(cell + Vector2i(dx, dz), PackedVector3Array()):
				if Vector2(other.x - x, other.y - z).length() < other.z + room:
					return false
	if not _rooms.has(cell):
		_rooms[cell] = PackedVector3Array()
	_rooms[cell].append(Vector3(x, z, room))
	return true


func _slope_at(x: float, z: float) -> float:
	var h: float = _height_source.call(x, z)
	var dx: float = absf(float(_height_source.call(x + SLOPE_STEP, z)) - h)
	var dz: float = absf(float(_height_source.call(x, z + SLOPE_STEP)) - h)
	return maxf(dx, dz) / SLOPE_STEP


func _scatter(rule: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = _seed + hash(String(rule["id"]))
	var wanted := int(rule["count"])
	var source := ScatterSource.new(rule, _layout, _half, rng)
	var zone := String(rule.get("zone", "")) if _zones != null else ""
	var zone_tint: bool = rule.get("zone_tint", false) and _zones != null
	var flat := float(rule.get("flat", 1.0))
	var room := float(rule.get("room", 0.0))
	var clear := float(rule.get("clear", 0.0))
	var off_objects := float(rule.get("off_objects", 0.0))
	var transforms: Array[Transform3D] = []
	var colors: Array[Color] = []
	# Drawn as before a change of the ground, to be taken away at the end.
	var uprooted: Array[int] = []
	var palette: Array = rule["colors"]
	var scale_range: Array = rule.get("scale", [1.0, 1.0])
	var attempts := wanted * (ATTEMPTS_PER_INSTANCE if zone == "" else ATTEMPTS_IN_ZONE)
	while transforms.size() < wanted and attempts > 0:
		attempts -= 1
		var spot := source.next()
		var x := spot.x
		var z := spot.y
		if absf(x) > _half or absf(z) > _half:
			continue
		if zone != "" and rng.randf() > _zones.weight_at(zone, x, z):
			continue
		if rule.get("avoid_paths", true) and _is_blocked(x, z):
			continue
		if off_objects > 0.0 and _near_object(x, z, off_objects):
			continue
		if rule.get("avoid_fields", false) and _in_field(x, z):
			continue
		var h: float = _height_source.call(x, z)
		var slope := _slope_at(x, z)
		var unfit := h < float(rule.get("min_h", -1000.0)) or h > float(rule.get("max_h", 1000.0))
		unfit = unfit or slope > float(rule.get("max_slope", 1.0))
		unfit = unfit or slope < float(rule.get("min_slope", 0.0))
		var remade := unfit and _history != null and _history.is_remade(x, z)
		if unfit and not remade:
			continue
		var scale := rng.randf_range(float(scale_range[0]), float(scale_range[1]))
		if room > 0.0 and not _take_room(x, z, room * scale, clear * scale):
			continue
		if rule.get("afloat", false):
			h = float_level()
		if rule.has("seat"):
			h = _seat(x, z, h, float(rule["seat"]) * scale)
		h -= float(rule.get("sink", 0.0)) * scale
		# `yaw` (degrees, with `yaw_jitter`): all the instances face one way, like trees that a
		# wind has bent; without it every instance turns at random.
		var turn := rng.randf() * TAU
		if rule.has("yaw"):
			var jitter := float(rule.get("yaw_jitter", 0.0))
			turn = deg_to_rad(float(rule["yaw"]) + (turn / TAU * 2.0 - 1.0) * jitter)
		var basis := Basis(Vector3.UP, turn).scaled(Vector3(1, flat, 1) * scale)
		if rule.has("tilt"):
			var lean := deg_to_rad(rng.randf_range(0.0, float(rule["tilt"])))
			basis = basis.rotated(Vector3.RIGHT.rotated(Vector3.UP, rng.randf() * TAU), lean)
		if rule.get("hug", false):
			basis = _along_the_ground(x, z) * basis
		if remade:
			uprooted.append(transforms.size())
		transforms.append(Transform3D(basis, Vector3(x, h, z)))
		var color := Color(palette[rng.randi() % palette.size()])
		colors.append(color * _zones.tint_at(x, z) if zone_tint else color)
	uprooted.reverse()
	for i in uprooted:
		transforms.remove_at(i)
		colors.remove_at(i)
	ScatterHistory.clear(rule.get("bare", []), transforms, colors)
	if _history != null:
		_history.drop(rule, transforms, colors)
	if transforms.is_empty():
		return
	var cells := _split(transforms, _cell_side(rule))
	if rule.has("bush"):
		var parts: Dictionary[Vector2i, MultiMeshInstance3D] = {}
		for cell: Vector2i in cells:
			parts[cell] = _add_bushes(rule, cell, cells[cell], transforms, colors)
		if _cell_side(rule) <= FAR_CELL_LIMIT and (rule["bush"]["lod_ends"] as Array).size() > 2:
			_join_far(rule, parts)
		return
	var mesh := mesh_from_scene(String(rule.get("mesh", "")))
	# The mesh that casts the shadow, when it is lighter than the one on screen.
	var shade: Mesh = null
	if mesh != null and rule.has("far_meshes"):
		var levels: Array[Mesh] = [mesh]
		for path: String in rule["far_meshes"]:
			levels.append(mesh_from_scene(path))
		mesh = _with_levels(levels, rule["far_from"])
		# A big rock keeps a closer shape, or its own shadow would stain it.
		var from := levels.size() - 1 if float(scale_range[1]) < 1.0 else 1
		shade = _with_levels(levels.slice(from), rule["far_from"].slice(from))
	elif rule.has("grass"):
		shade = GrassMeshes.patch_for_scatter(String(rule["shape"]), 1)
	if rule.has("grass"):
		mesh = _patch_for(rule)
	elif mesh == null:
		mesh = _mesh_for(String(rule["shape"]))
	if rule.has("tint"):
		mesh = tinted(mesh, Color(rule["tint"]) * float(rule.get("brighten", 1.0)))
	var material := _material_for(rule)
	for cell: Vector2i in cells:
		var part := _add_cell(rule, cell, cells[cell], transforms, colors, mesh, material)
		# A dead tree is a mesh of its own, not a bush: its trunk stops the player all the same.
		if rule.has("trunk"):
			add_child(_trunks.body(part, _local(cells[cell], transforms, part.position), rule))
		if shade != null and rule.get("shadow", false):
			_add_light_shadow(part, shade, _shadow_reach(rule))


static func _with_levels(levels: Array[Mesh], ends: Array) -> Mesh:
	var joined := ArrayMesh.new()
	LodMesh.join(joined, levels, ends)
	return joined


## Side of the cells of a rule: its `cell`, or a share of its visibility range.
func _cell_side(rule: Dictionary) -> float:
	var reach := float(rule.get("visible_to", DEFAULT_RANGE))
	return float(rule.get("cell", maxf(reach * CELL_SHARE, MIN_CELL)))


## Groups the instances by square cells of `side` metres. The visibility range of a MultiMesh
## is measured from the centre of its box: without cells, a rule with a short range over a wide
## land shows only near the middle of the map.
func _split(transforms: Array[Transform3D], side: float) -> Dictionary[Vector2i, PackedInt32Array]:
	var cells: Dictionary[Vector2i, PackedInt32Array] = {}
	for i in transforms.size():
		var at := transforms[i].origin
		var cell := Vector2i(floori(at.x / side), floori(at.z / side))
		if not cells.has(cell):
			cells[cell] = PackedInt32Array()
		cells[cell].append(i)
	return cells


## The plants of a `grass` rule. `far_shape` and `far_from` (m): the simpler patch of the same
## kind that takes over at that distance, or a list of both.
func _patch_for(rule: Dictionary) -> Mesh:
	if not rule.has("far_shape"):
		return GrassMeshes.patch_for_scatter(String(rule["shape"]))
	var near := GrassMeshes.patch(String(rule["shape"]))
	var shapes: Array = rule["far_shape"] if rule["far_shape"] is Array else [rule["far_shape"]]
	var ends: Array = rule["far_from"] if rule["far_from"] is Array else [rule["far_from"]]
	var patches: Array[ArrayMesh] = [near]
	for shape: String in shapes:
		patches.append(GrassMeshes.patch(shape))
	return GrassMeshes.joined(patches, ends)


## Null keeps the material of the mesh (`textured`); `grass` paints blades and flowers like the
## meadow (spec of GrassRing.make_material); `stone` paints rocks;
## `wind` sways it with the house shader.
func _material_for(rule: Dictionary) -> Material:
	if rule.has("grass"):
		var spec: Dictionary = rule["grass"].duplicate()
		var reach := float(rule.get("visible_to", DEFAULT_RANGE))
		spec["fade_out"] = [reach * 0.72, reach * 0.95]
		return GrassRing.plant_material(spec, _patches, String(rule["shape"]))
	if rule.has("stone"):
		var rock := stone_material(rule["stone"])
		rock.set_shader_parameter("foot", float(rule.get("sink", 0.0)))
		return rock
	if rule.has("wind"):
		return wind_material(rule["wind"])
	if rule.get("textured", false):
		return null
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	return paint


## Painted stone with the colours of `stone` (stone, deep, lichen, dust: all optional) and the
## rock of the library it names (see LibraryRock).
static func stone_material(stone: Dictionary) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = STONE_SHADER
	for key: String in stone:
		if not key.begins_with("library"):
			paint.set_shader_parameter("%s_color" % key, Color(stone[key]))
	LibraryRock.wear(paint, stone)
	paint.set_shader_parameter("moss", 1.0 if stone.has("moss") else 0.0)
	return paint


## A copy of `mesh` whose own materials are multiplied by `tint`: the same rock reads mossy in
## a forest and dusty on a plain without a second texture.
static func tinted(mesh: Mesh, tint: Color) -> Mesh:
	var copy := mesh.duplicate() as Mesh
	for i in copy.get_surface_count():
		var paint := copy.surface_get_material(i) as BaseMaterial3D
		if paint != null:
			paint = paint.duplicate() as BaseMaterial3D
			paint.albedo_color *= tint
			copy.surface_set_material(i, paint)
	return copy


## The wind shader of the house with the colours, strength and height (m) of `wind`.
static func wind_material(wind: Dictionary) -> ShaderMaterial:
	var sway := (load(WIND_MATERIAL) as ShaderMaterial).duplicate() as ShaderMaterial
	sway.set_shader_parameter("base_color", Color(wind["base"]))
	sway.set_shader_parameter("tip_color", Color(wind["tip"]))
	sway.set_shader_parameter("wind_strength", float(wind["strength"]))
	sway.set_shader_parameter("height_max", float(wind["height"]))
	sway.set_shader_parameter("stiffness", float(wind.get("stiffness", 1.6)))
	sway.set_shader_parameter("instance_tint", 1.0)
	return sway


func _add_cell(
	rule: Dictionary,
	cell: Vector2i,
	members: PackedInt32Array,
	transforms: Array[Transform3D],
	colors: Array[Color],
	mesh: Mesh,
	material: Material
) -> MultiMeshInstance3D:
	var origin := transforms[members[0]].origin
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	# The grass shader keeps its masks in the vertex colour: its tint travels as custom data.
	var grassy := rule.has("grass")
	multi.use_colors = not grassy
	multi.use_custom_data = grassy
	multi.mesh = mesh
	multi.instance_count = members.size()
	for i in members.size():
		var at := transforms[members[i]]
		at.origin -= origin
		multi.set_instance_transform(i, at)
		if grassy:
			var tint := colors[members[i]]
			multi.set_instance_custom_data(i, GrassRing.plant_data(tint, at, rule["shape"]))
		else:
			multi.set_instance_color(i, colors[members[i]])
	var instance := MultiMeshInstance3D.new()
	instance.name = "%s_%d_%d" % [rule["id"], cell.x, cell.y]
	instance.set_meta("rule_id", String(rule["id"]))
	instance.position = origin
	instance.multimesh = multi
	instance.material_override = material
	instance.visibility_range_end = float(rule.get("visible_to", DEFAULT_RANGE))
	instance.cast_shadow = (
		GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if rule.get("shadow", false)
		else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	)
	add_child(instance)
	if rule.get("solid", false):
		var stopping := _stopping(rule, mesh, members, transforms)
		if not stopping.is_empty():
			_add_hulls(instance, mesh, stopping, transforms)
	if rule.get("outline", false):
		_add_outline(instance, multi, float(rule.get("outline_to", 160.0)))
	return instance


## The transforms of `members`, measured from `origin`.
static func _local(
	members: PackedInt32Array, transforms: Array[Transform3D], origin: Vector3
) -> Array[Transform3D]:
	var spots: Array[Transform3D] = []
	for i in members:
		spots.append(transforms[i].translated(-origin))
	return spots


## The instances of `members` that get a collider. A rule with `solid_from` leaves out the small
## ones (scale under it) and those that reach into a walk lane: a road is never closed by a stone.
func _stopping(
	rule: Dictionary, mesh: Mesh, members: PackedInt32Array, transforms: Array[Transform3D]
) -> PackedInt32Array:
	if not rule.has("solid_from"):
		return members
	var box := mesh.get_aabb()
	var half := maxf(box.size.x, box.size.z) * 0.5
	var kept := PackedInt32Array()
	for i in members:
		var size := transforms[i].basis.x.length()
		var at := transforms[i].origin
		if size < float(rule["solid_from"]):
			continue
		if _lanes.leaves_open(Vector2(at.x, at.z), half * size):
			kept.append(i)
	return kept


## The shadow of plants and stones comes from their lighter levels.
func _add_light_shadow(part: MultiMeshInstance3D, mesh: Mesh, reach: float) -> void:
	var light := part.multimesh.duplicate() as MultiMesh
	light.mesh = mesh
	var caster := MultiMeshInstance3D.new()
	caster.name = "Shadow"
	caster.multimesh = light
	caster.material_override = part.material_override
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	# The reach is for one stone: the group is measured from its middle.
	var spots: Array[Transform3D] = []
	for i in light.instance_count:
		spots.append(light.get_instance_transform(i))
	caster.visibility_range_end = minf(part.visibility_range_end, reach + LodBounds.spread(spots))
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.add_child(caster)


## How far the shadow of the biggest stone of `rule` can still be seen (m). A pebble loses it
## soon: past that it is thinner than a dot of the shadow map.
static func _shadow_reach(rule: Dictionary) -> float:
	if rule.get("shape", "") != "rock":
		return INF
	return SHADOW_REACH * float((rule.get("scale", [1.0, 1.0]) as Array)[-1])


## Convex colliders of the instances of a cell (`solid`): nobody walks through a boulder.
func _add_hulls(
	part: MultiMeshInstance3D, mesh: Mesh, members: PackedInt32Array, transforms: Array[Transform3D]
) -> void:
	if not _hulls.has(mesh):
		_hulls[mesh] = mesh.create_convex_shape(true, true)
	var body := StaticBody3D.new()
	body.name = "%s_hulls" % part.name
	body.collision_layer = LAYER_WORLD
	body.position = part.position
	for i in members:
		var shape := CollisionShape3D.new()
		shape.shape = _hulls[mesh]
		shape.transform = transforms[i].translated(-part.position)
		body.add_child(shape)
	add_child(body)


## A cell of trees or bushes: `bush` is a spec of TreeLibrary (model, or a list the cells take
## in turn; atlas; lod_ends, the last one is where they vanish; trunk, radius of its collider;
## trunk_height, m; lying, length (m) of a log that rests on the ground at both ends; roots, see
## _add_roots; foot, see TrunkBodies). The whole cell takes one of the colours of the rule.
func _add_bushes(
	rule: Dictionary,
	cell: Vector2i,
	members: PackedInt32Array,
	transforms: Array[Transform3D],
	colors: Array[Color]
) -> MultiMeshInstance3D:
	var spec: Dictionary = rule["bush"]
	var ends: Array = spec["lod_ends"]
	var middle := Vector3.ZERO
	for i in members:
		middle += transforms[i].origin / members.size()
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	var models: Array = spec["model"] if spec["model"] is Array else [spec["model"]]
	var model := String(models[absi(cell.x * 7 + cell.y * 3) % models.size()])
	var steps := ends.slice(0, TreeLibrary.level_count() - 1)
	multi.mesh = TreeLibrary.mesh(model, String(spec["atlas"]), steps)
	multi.instance_count = members.size()
	# The places are kept here: reading them back from the renderer is slow, and a headless one
	# has none.
	var spots: Array[Transform3D] = []
	for i in members.size():
		var at := transforms[members[i]]
		if spec.has("lying"):
			at = _laid(at.origin, at.basis, float(spec["lying"]) * 0.5)
			# `middle`: how far the middle of the model is from its origin; `sink`: how deep it
			# lies in the ground. Both in metres at scale 1.
			at.origin -= at.basis.x * float(spec.get("middle", 0.0))
			at.origin.y -= float(spec.get("sink", 0.0)) * at.basis.y.length()
		at.origin -= middle
		multi.set_instance_transform(i, at)
		spots.append(at)
	var part := MultiMeshInstance3D.new()
	part.name = "%s_%d_%d" % [rule["id"], cell.x, cell.y]
	part.set_meta("rule_id", String(rule["id"]))
	part.set_meta("spots", spots)
	part.set_meta("model", model)
	part.set_meta("tint", colors[members[0]])
	part.position = middle
	part.multimesh = multi
	part.visibility_range_end = float(ends[-1])
	part.set_instance_shader_parameter("leaf_tint", colors[members[0]])
	add_child(part)
	# `shadow_level`: level of detail the shadow starts from (1, or 2 where the trees are many).
	var level := int(spec.get("shadow_level", 1))
	var shade := steps.slice(0, steps.size() - level)
	shade.append(maxf(THIN_SHADOW, float(shade[-1]) * 1.5 if shade else 0.0))
	# `shadow`: false for the small plants of a marsh, whose shade nobody misses.
	if spec.get("shadow", true):
		var light := TreeLibrary.mesh(
			model, String(spec["atlas"]), shade, level, TreeLibrary.Use.SHADOW
		)
		_add_shadow(part, light)
	else:
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if spec.has("trunk"):
		add_child(_trunks.body(part, spots, spec))
	if spec.has("roots"):
		_add_roots(part, spots, spec["roots"])
	return part


## Joins the far trees of neighbouring cells (see FAR_BLOCK). Each block shows the last level of
## detail from where all its trees have already reached it, and hides its cells in the same
## frame (visibility_parent): nothing changes on screen.
func _join_far(rule: Dictionary, parts: Dictionary[Vector2i, MultiMeshInstance3D]) -> void:
	var spec: Dictionary = rule["bush"]
	var ends: Array = spec["lod_ends"]
	var step := float(FAR_BLOCK if _cell_side(rule) <= FAR_WIDE else FAR_BLOCK - 1)
	var blocks: Dictionary[String, Array] = {}
	for cell in parts:
		var block := Vector2i(floori(cell.x / step), floori(cell.y / step))
		var key := "%s_far_%d_%d_%s" % [rule["id"], block.x, block.y, parts[cell].get_meta("model")]
		if not blocks.has(key):
			blocks[key] = []
		blocks[key].append(parts[cell])
	for key in blocks:
		var near: Array = blocks[key]
		var middle := Vector3.ZERO
		for part: MultiMeshInstance3D in near:
			middle += part.position / near.size()
		var trees: Array[Transform3D] = []
		var tints: Array[Color] = []
		var radius := 0.0
		for part: MultiMeshInstance3D in near:
			for spot: Transform3D in part.get_meta("spots"):
				var at := spot
				at.origin += part.position - middle
				trees.append(at)
				tints.append(part.get_meta("tint"))
				radius = maxf(radius, Vector2(at.origin.x, at.origin.z).length())
		# The distance is measured from the centre of the box, the trees stand around it.
		var begin := float(ends[-2]) + radius
		if begin > float(ends[-1]) * FAR_SHARE:
			continue
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.use_custom_data = true
		multi.mesh = TreeLibrary.mesh(
			String(near[0].get_meta("model")),
			String(spec["atlas"]),
			[float(ends[-2]) * THIN_FROM / GradualLevels.LATER],
			TreeLibrary.level_count() - 1
		)
		if multi.mesh == null:
			continue
		multi.instance_count = trees.size()
		for i in trees.size():
			multi.set_instance_transform(i, trees[i])
			var tint := tints[i].srgb_to_linear()
			# Alpha tells the leaves that the tint of the instance is here (storybook_leaves).
			tint.a = 1.0
			multi.set_instance_custom_data(i, tint)
		var far := MultiMeshInstance3D.new()
		far.name = key
		far.set_meta("rule_id", String(rule["id"]))
		far.position = middle
		far.multimesh = multi
		# Its trees have ended their change by then, on this screen (DrawDistance).
		far.set_meta(DrawDistance.CHANGED, Vector2(float(ends[-2]) * GradualLevels.LATER, radius))
		far.add_to_group(DrawDistance.CHANGED)
		far.visibility_range_begin = DrawDistance.begin_of(far)
		far.visibility_range_end = float(ends[-1])
		far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(far)
		for part: MultiMeshInstance3D in near:
			part.visibility_range_end = 0.0
			part.visibility_parent = part.get_path_to(far)


## The shadow of a cell comes from a lighter mesh: the sun draws each tree up to four times, and
## nobody counts the leaves of a shadow.
func _add_shadow(part: MultiMeshInstance3D, mesh: Mesh) -> void:
	if mesh == null:
		return
	var light := MultiMesh.new()
	light.transform_format = MultiMesh.TRANSFORM_3D
	light.mesh = mesh
	light.instance_count = part.multimesh.instance_count
	var spots: Array[Transform3D] = part.get_meta("spots")
	for i in spots.size():
		light.set_instance_transform(i, spots[i])
	var caster := MultiMeshInstance3D.new()
	caster.name = "Shadow"
	caster.multimesh = light
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.visibility_range_end = minf(part.visibility_range_end, SHADOW_RANGE)
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.add_child(caster)


## The transform of something `half` metres long on each side (along +X, at scale 1) that lies on
## the ground instead of cutting the slope.
func _laid(at: Vector3, basis: Basis, half: float) -> Transform3D:
	var size := basis.x.length()
	var way := basis.x / size
	var ends: Array[Vector3] = []
	for side: float in [-1.0, 1.0]:
		var spot := at + way * half * size * side
		var level := float(_height_source.call(spot.x, spot.z))
		# Past the edge of the land there is no height (NAN): one such collider breaks the
		# search of the physics engine, and the player falls through bridges far away.
		ends.append(Vector3(spot.x, level if is_finite(level) else at.y, spot.z))
	var along := (ends[1] - ends[0]).normalized()
	var across := along.cross(Vector3.UP).normalized()
	var frame := Basis(along, across.cross(along), across).scaled_local(Vector3.ONE * size)
	return Transform3D(frame, (ends[0] + ends[1]) * 0.5)


## Height of a trunk `radius` metres wide on uneven ground: the lowest of its foot, so that no
## side of it hangs in the air.
func _seat(x: float, z: float, h: float, radius: float) -> float:
	var low := h
	for i in SEAT_POINTS:
		var way := Vector2.from_angle(TAU * i / SEAT_POINTS) * radius
		var level := float(_height_source.call(x + way.x, z + way.y))
		if is_finite(level):
			low = minf(low, level)
	return low


## Shears a flat patch along the slope under it: a mat of moss follows a mound, blades stay up.
func _along_the_ground(x: float, z: float) -> Basis:
	var h := float(_height_source.call(x, z))
	var rise_x := (float(_height_source.call(x + HUG_STEP, z)) - h) / HUG_STEP
	var rise_z := (float(_height_source.call(x, z + HUG_STEP)) - h) / HUG_STEP
	if not is_finite(rise_x + rise_z):
		return Basis.IDENTITY
	return Basis(
		Vector3(1.0, clampf(rise_x, -HUG_LIMIT, HUG_LIMIT), 0.0),
		Vector3.UP,
		Vector3(0.0, clampf(rise_z, -HUG_LIMIT, HUG_LIMIT), 1.0)
	)


## Long roots that leave the trees of a cell and cross the ground. `spec`: model (list), each
## (roots per tree), from (distance from the axis at scale 1, m), length (m), scale (range, over
## the scale of the tree), visible_to (m).
func _add_roots(part: MultiMeshInstance3D, trees: Array[Transform3D], spec: Dictionary) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(part.name)
	var models: Array = spec["model"]
	var laid: Dictionary[int, Array] = {}
	for tree in trees:
		var size := tree.basis.y.length()
		var turn := rng.randf() * TAU
		for k in int(spec["each"]):
			var angle := turn + TAU * (k + rng.randf_range(-0.3, 0.3)) / int(spec["each"])
			var grow := size * rng.randf_range(float(spec["scale"][0]), float(spec["scale"][1]))
			var way := Vector3(cos(angle), 0.0, sin(angle))
			var half := float(spec["length"]) * 0.5 * grow
			var middle := part.position + tree.origin + way * (float(spec["from"]) * size + half)
			if _is_blocked(middle.x, middle.z):
				continue
			var frame := Basis(Vector3.UP, -angle).scaled(Vector3.ONE * grow)
			var at := _laid(middle, frame, half / grow)
			# The model starts at its thick end.
			at.origin -= at.basis.x * half / grow + part.position
			var pick := rng.randi() % models.size()
			if not laid.has(pick):
				var none: Array[Transform3D] = []
				laid[pick] = none
			laid[pick].append(at)
	for pick: int in laid:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.mesh = TreeLibrary.mesh(String(models[pick]), String(spec["atlas"]), spec["lod_ends"])
		many.instance_count = laid[pick].size()
		for i in many.instance_count:
			many.set_instance_transform(i, laid[pick][i])
		var roots := MultiMeshInstance3D.new()
		roots.name = "%s_roots_%d" % [part.name, pick]
		roots.set_meta("spots", laid[pick])
		roots.position = part.position
		roots.multimesh = many
		roots.visibility_range_end = float(spec["visible_to"])
		add_child(roots)
		# The grain of the bark does not show in a shadow: it starts from the second level.
		var ends: Array = spec["lod_ends"]
		var light := TreeLibrary.mesh(
			String(models[pick]), String(spec["atlas"]), ends.slice(1), 1, TreeLibrary.Use.SHADOW
		)
		_add_shadow(roots, light)


## The thin line of stones, walls and houses: a warm sepia that stays brown in full sun and
## thins out to nothing a few steps away. One material for every land.
static func ink_material() -> ShaderMaterial:
	if _ink == null:
		_ink = ShaderMaterial.new()
		_ink.shader = load(OUTLINE_SHADER)
	return _ink


## Sepia ink outline (design/art/art-direction.md, variante c): a second MultiMesh with the
## same transforms and a smoothed copy of the mesh, drawn by the inverted-hull shader.
func _add_outline(source: MultiMeshInstance3D, multi: MultiMesh, visible_to: float) -> void:
	var hull := MultiMesh.new()
	hull.transform_format = MultiMesh.TRANSFORM_3D
	hull.mesh = smoothed(multi.mesh)
	hull.instance_count = multi.instance_count
	for i in multi.instance_count:
		hull.set_instance_transform(i, multi.get_instance_transform(i))
	var instance := MultiMeshInstance3D.new()
	instance.name = "%s_outline" % source.name
	instance.position = source.position
	instance.multimesh = hull
	instance.material_override = ink_material()
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	instance.visibility_range_end = visible_to
	add_child(instance)


## Copy of a mesh whose normals are averaged over the vertices that share a position, so the
## inverted hull does not open at hard edges.
static func smoothed(mesh: Mesh) -> Mesh:
	var arrays := mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: Dictionary[Vector3i, Vector3] = {}
	for i in verts.size():
		var key := Vector3i((verts[i] * 100.0).round())
		var old: Vector3 = (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)[i]
		normals[key] = normals.get(key, Vector3.ZERO) + old
	var smooth := PackedVector3Array()
	for v in verts:
		smooth.append(normals[Vector3i((v * 100.0).round())].normalized())
	arrays[Mesh.ARRAY_NORMAL] = smooth
	arrays[Mesh.ARRAY_COLOR] = null
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return result


## First mesh found in a glb/scene (the modelled props of tools/blender/make_props.py), or
## null when `path` is empty or cannot be loaded. Its vertex colours are kept: the instance
## colour of the rule multiplies them, so rules with a mesh use near-white tints. A rule with
## `"textured": true` keeps the glb's own material (baked texture) instead.
static func mesh_from_scene(path: String) -> Mesh:
	if path == "" or not ResourceLoader.exists(path):
		return null
	var scene: PackedScene = load(path)
	if scene == null:
		return null
	var root := scene.instantiate()
	var found: Mesh = null
	for node in root.find_children("*", "MeshInstance3D", true, false):
		found = (node as MeshInstance3D).mesh
		break
	root.free()
	return found


## Low-poly shapes, all one colour (the instance colour tints them). Unit size.
func _mesh_for(shape: String) -> Mesh:
	if shape in ["reed", "tuft", "plume", "shrub", "flowers"]:
		return _grass_mesh(shape)
	match shape:
		"tree":
			return _tree_mesh(3, 0.45, 9.0, 3.2)
		"cedar":
			return _tree_mesh(1, 1.3, 40.0, 5.0)
		"stump":
			var stump := CylinderMesh.new()
			stump.top_radius = 0.7
			stump.bottom_radius = 0.9
			stump.height = 0.8
			stump.radial_segments = 8
			return _lifted(stump, 0.4)
		"rock":
			var rock := SphereMesh.new()
			rock.radius = 1.0
			rock.height = 1.2
			rock.radial_segments = 8
			rock.rings = 4
			return _lifted(rock, 0.3)
	push_error("LandDressing: unknown shape %s" % shape)
	return BoxMesh.new()


## Two crossed bent blades of reed, 1.6 m tall.
func _reed_mesh() -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for angle in [0.0, PI * 0.5, PI * 0.25]:
		var side := Vector3(cos(angle), 0.0, sin(angle)) * 0.12
		var lean := Vector3(sin(angle), 0.0, -cos(angle)) * 0.3
		surface.add_vertex(-side)
		surface.add_vertex(side)
		surface.add_vertex(lean + Vector3(0.0, 1.6, 0.0))
	return surface.commit()


func _grass_mesh(shape: String) -> Mesh:
	if shape == "reed":
		return _reed_mesh()
	if shape == "shrub":
		return PlantMeshes.shrub()
	if shape == "flowers":
		return PlantMeshes.flowers()
	if shape == "plume":
		return tuft_mesh(7, 1.6, 0.022, 0.42)
	return tuft_mesh(14, 0.8, 0.02, 0.42)


## A clump of `blades` leaning outwards from one root, `height` tall and `lean` wide.
static func tuft_mesh(blades: int, height: float, width: float, lean: float) -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in blades:
		var angle := TAU * i / blades + 0.7 * (i % 3)
		var out := Vector3(cos(angle), 0.0, sin(angle))
		var side := Vector3(-out.z, 0.0, out.x) * width
		var tall := height * (0.65 + 0.35 * float((i * 5) % blades) / blades)
		var root := out * lean * 0.25
		var bend := root + out * lean * 0.35 + Vector3(0.0, tall * 0.6, 0.0)
		var tip := root + out * lean + Vector3(0.0, tall, 0.0)
		surface.set_normal((Vector3.UP + out * 0.5).normalized())
		for point: Vector3 in [
			root - side,
			root + side,
			bend + side * 0.8,
			root - side,
			bend + side * 0.8,
			bend - side * 0.8,
			bend - side * 0.8,
			bend + side * 0.8,
			tip
		]:
			surface.add_vertex(point)
	return surface.commit()


## A trunk (cylinder) plus `crowns` stacked cones (conifer, 1 crown) or domes (3 crowns).
func _tree_mesh(crowns: int, trunk_r: float, height: float, crown_r: float) -> Mesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_add_cone(surface, Vector3.ZERO, trunk_r, height * 0.45, 6)
	for i in crowns:
		var level := height * (0.3 + 0.25 * i)
		var radius := crown_r * (1.0 - 0.25 * i)
		_add_cone(
			surface, Vector3(0.0, level, 0.0), radius, height * 0.55 / maxf(crowns, 1.0) * 1.6, 8
		)
	return surface.commit()


func _add_cone(
	surface: SurfaceTool, base: Vector3, radius: float, height: float, sides: int
) -> void:
	var tip := base + Vector3(0.0, height, 0.0)
	for i in sides:
		var a := TAU * i / sides
		var b := TAU * (i + 1) / sides
		surface.add_vertex(base + Vector3(cos(a), 0.0, sin(a)) * radius)
		surface.add_vertex(base + Vector3(cos(b), 0.0, sin(b)) * radius)
		surface.add_vertex(tip)


func _lifted(mesh: PrimitiveMesh, up: float) -> Mesh:
	var arrays := mesh.get_mesh_arrays()
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in verts.size():
		verts[i] += Vector3(0.0, up, 0.0)
	arrays[Mesh.ARRAY_VERTEX] = verts
	var lifted := ArrayMesh.new()
	lifted.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return lifted
