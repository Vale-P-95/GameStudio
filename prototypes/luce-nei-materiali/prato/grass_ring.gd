# PROTOTYPE - NOT FOR PRODUCTION. Copy of src/levels/dressing/grass_ring.gd without the litter.
# Changes: `shader`, and the height of the grass around each patch in the free fourth number of
# its custom data (see _meadow_top).
## Thick grass around the viewer only: squares of cells that follow the camera, each cell a few
## MultiMesh refilled when it enters the square. A wide plain gets a dense meadow at a fixed
## cost, whatever its size. Every cell is seeded by its own coordinates, so the grass is the
## same each time the player comes back.
##
## A land uses a few rings, one inside the other: fine patches underfoot, coarser ones further
## out. The blades of a ring sink into the ground where those of the next rise, so nothing pops.
class_name GrassRing
extends Node3D

## Steepest slope a patch follows (rise per metre).
const MAX_SLOPE := 0.8
static var shader: Shader = preload("res://grass_today.gdshader")
## Height (m) of the top of a meadow of each quarter of the kinds, short to tall: measured on the
## meshes (misure/export_meadow.gd) at size 1.
const TOPS: Array[float] = [0.24, 0.39, 0.487, 0.682]
## Cells refilled in one frame while the viewer walks.
const CELLS_PER_FRAME := 2
## Time all the rings of a land share in one frame to fill cells while the viewer walks
## (microseconds). A longer queue means a start or a jump, and is filled at full pace.
const FRAME_BUDGET_USEC := 3000
## Farthest a blade can stand from the centre of its cell, against the side of the cell.
const CELL_RADIUS := 1.0
const COLOUR_KEYS := {
	"root": "root_color",
	"body": "body_color",
	"tip": "tip_color",
	"fresh": "fresh_color",
	"ear": "ear_color",
}

## Shared by every ring: the frame being filled and the time spent in it.
static var _budget_frame := -1
static var _budget_spent := 0

var _spec: Dictionary = {}
var _height_source: Callable
var _allowed: Callable
var _cell := 8.0
var _reach := 4
var _kinds: PackedStringArray = []
var _meshes: Dictionary[String, Mesh] = {}
var _cells: Dictionary[Vector2i, Node3D] = {}
var _spare: Array[Node3D] = []
var _waiting: Array[Vector2i] = []
var _center := Vector2i(1 << 20, 0)
var _zones: Variant
var _patches := FastNoiseLite.new()


## `spec`: cell (m), reach (cells on each side), per_cell (patches), kinds (names of
## GrassMeshes, from the shortest grass to the tallest), scale [min, max], colours (root, body,
## tip, fresh, ear), freshness, sway, fade_in, fade_out,
## thin_share and thin_over (see the shader). With `litter` the kinds are those of
## LitterMeshes, mixed at random (a repeated name comes up more often), and the colours are
## stone, wood, straw and leaf. `patches` is the block of GroundPatches.
## `height_at` is a Callable(x, z) -> float; `allowed` a Callable(x, z) -> float: 0 no grass
## (roads, fields), 1 full grass. `zones`, when given, colours it like the ground.
func setup(
	spec: Dictionary,
	patches: Dictionary,
	height_at: Callable,
	allowed: Callable,
	zones: Variant = null
) -> void:
	_zones = zones
	_spec = spec
	_height_source = height_at
	_allowed = allowed
	_cell = float(spec["cell"])
	_reach = int(spec["reach"])
	_kinds = PackedStringArray(spec["kinds"])
	_patches.seed = int(spec.get("seed", 1))
	_patches.frequency = 1.0 / float(spec.get("clump_metres", 14.0))
	var litter: bool = spec.get("litter", false)
	var paint := make_material(spec, patches)
	_fade_inside_the_square(paint)
	for kind in _kinds:
		if _meshes.has(kind):
			continue
		var mesh := GrassMeshes.patch_with_levels(kind)
		mesh.surface_set_material(0, paint)
		_meshes[kind] = mesh


## The blades must be gone where the cells end, or the last ones would come and go by squares.
func _fade_inside_the_square(paint: ShaderMaterial) -> void:
	if not _spec.has("fade_out"):
		return
	var from := float(_spec["fade_out"][0])
	var to := minf(float(_spec["fade_out"][1]), _reach * _cell)
	paint.set_shader_parameter("fade_out", Vector2(minf(from, to * 0.8), to))


## Material of the blades with the colours and the distances of `spec`.
static func make_material(spec: Dictionary, patches: Dictionary) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = shader
	var colours: Dictionary = spec.get("colours", {})
	for key: String in colours:
		paint.set_shader_parameter(COLOUR_KEYS[key], Color(colours[key]))
	paint.set_shader_parameter("freshness", float(spec.get("freshness", 0.25)))
	paint.set_shader_parameter("thins_out", float(spec.get("thins_out", 1.0)))
	paint.set_shader_parameter("sway", float(spec.get("sway", 0.16)))
	paint.set_shader_parameter("floats", float(spec.get("floats", 0.0)))
	paint.set_shader_parameter("thin_share", float(spec.get("thin_share", 0.0)))
	for key: String in ["fade_in", "fade_out", "thin_over"]:
		if spec.has(key):
			paint.set_shader_parameter(key, Vector2(float(spec[key][0]), float(spec[key][1])))
	GroundPatches.apply(paint, patches)
	return paint


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null or _spec.is_empty():
		return
	follow(camera.global_position)
	var walking := _waiting.size() <= 2 * (2 * _reach + 1)
	var frame := Engine.get_process_frames()
	if frame != _budget_frame:
		_budget_frame = frame
		_budget_spent = 0
	for i in CELLS_PER_FRAME:
		if walking and _budget_spent >= FRAME_BUDGET_USEC:
			return
		var start := Time.get_ticks_usec()
		if not _fill_next():
			return
		_budget_spent += Time.get_ticks_usec() - start


## Moves the square of cells so that it is centred on `viewer`; new cells wait their turn.
func follow(viewer: Vector3) -> void:
	var center := Vector2i(floori(viewer.x / _cell), floori(viewer.z / _cell))
	if center == _center:
		return
	_center = center
	for cell: Vector2i in _cells.keys():
		if not _in_reach(cell):
			_cells[cell].hide()
			_spare.append(_cells[cell])
			_cells.erase(cell)
	_waiting.clear()
	for dx in range(-_reach, _reach + 1):
		for dz in range(-_reach, _reach + 1):
			var cell := center + Vector2i(dx, dz)
			if _in_reach(cell) and not _cells.has(cell):
				_waiting.append(cell)
	# The nearest cells come last in the list and are taken first.
	_waiting.sort_custom(
		func(a: Vector2i, b: Vector2i) -> bool:
			return (a - center).length_squared() > (b - center).length_squared()
	)


## Fills at once every cell that waits (first frame of a level, screenshots, tests).
func finish() -> void:
	while _fill_next():
		pass


## The materials the blades of this ring wear.
func materials() -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	for mesh: Mesh in _meshes.values():
		var paint := mesh.surface_get_material(0) as ShaderMaterial
		if not out.has(paint):
			out.append(paint)
	return out


## Number of cells alive now.
func cell_count() -> int:
	return _cells.size()


## Patches drawn now, over all the cells.
func patch_count() -> int:
	var total := 0
	for holder: Node3D in _cells.values():
		for child: MultiMeshInstance3D in holder.get_children():
			total += child.multimesh.visible_instance_count
	return total


## The square loses its corners: they lie past the distance where the blades vanish.
func _in_reach(cell: Vector2i) -> bool:
	return (cell - _center).length() <= _reach + 0.7


func _fill_next() -> bool:
	if _waiting.is_empty():
		return false
	var cell: Vector2i = _waiting.pop_back()
	var holder: Node3D = _spare.pop_back() if _spare else _new_holder()
	_fill(holder, cell)
	holder.show()
	_cells[cell] = holder
	return true


func _new_holder() -> Node3D:
	var holder := Node3D.new()
	# A cell used again elsewhere must jump there, not glide through the sky for a tick.
	holder.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for key: String in _meshes:
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		multi.use_custom_data = true
		multi.mesh = _meshes[key]
		multi.instance_count = int(_spec["per_cell"])
		var part := MultiMeshInstance3D.new()
		part.name = key
		part.multimesh = multi
		# The patches never move: interpolating their transforms would be wasted work.
		part.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_limit_range(part)
		holder.add_child(part)
	add_child(holder)
	return holder


## A cell whose blades are all sunk is not drawn: seen from a height, that is most of a ring.
func _limit_range(part: MultiMeshInstance3D) -> void:
	# The distance is measured from the centre of the cell; a slope makes it taller.
	var radius := _cell * CELL_RADIUS
	# In the shader each blade fades up to half a band earlier or later than the others.
	if _spec.has("fade_out"):
		var out: Array = _spec["fade_out"]
		part.visibility_range_end = 1.5 * float(out[1]) - 0.5 * float(out[0]) + radius
	if _spec.has("fade_in"):
		var from: Array = _spec["fade_in"]
		part.visibility_range_begin = maxf(
			0.0, 1.5 * float(from[0]) - 0.5 * float(from[1]) - radius
		)
	# The blades already sink one by one.


func _fill(holder: Node3D, cell: Vector2i) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(cell) + int(_spec.get("seed", 1))
	var corner := Vector2(cell) * _cell
	var height := float(_height_source.call(corner.x, corner.y))
	# The corner of a cell on the rim of the land has no ground: its height is not a number.
	var origin := Vector3(corner.x, height if is_finite(height) else 0.0, corner.y)
	holder.position = origin
	var limits: Array = _spec["scale"]
	var counts: Dictionary[String, int] = {}
	var side := int(ceil(sqrt(float(_spec["per_cell"]))))
	var step := _cell / side
	for i in int(_spec["per_cell"]):
		# A jittered grid covers the ground evenly, without holes or heaps.
		var x := corner.x + (i % side + rng.randf()) * step
		var z := corner.y + (floorf(float(i) / side) + rng.randf()) * step
		var size := rng.randf_range(float(limits[0]), float(limits[1]))
		var turn := rng.randf() * TAU
		var spread := rng.randf()
		var share := float(_allowed.call(x, z))
		if share <= 0.02 or spread > share * 1.4:
			continue
		var clump := _patches.get_noise_2d(x, z) * 0.5 + 0.5
		var pick := clampi(
			int((clump + (spread - 0.5) * 0.25) * _kinds.size()), 0, _kinds.size() - 1
		)
		if _spec.get("litter", false):
			pick = rng.randi() % _kinds.size()
		else:
			size *= (0.75 + 0.5 * clump) * (0.45 + 0.55 * share)
		var key := _kinds[pick]
		var multi := (holder.get_node(key) as MultiMeshInstance3D).multimesh
		var count: int = counts.get(key, 0)
		multi.set_instance_transform(count, _lay(x, z, turn, size, origin))
		var tint: Color = _zones.tint_at(x, z) if _zones != null else Color.WHITE
		var data := tint.srgb_to_linear()
		data.a = clampf(_meadow_top(clump, share) * 0.5, 0.0, 1.0)
		multi.set_instance_custom_data(count, data)
		counts[key] = count + 1
	for part: MultiMeshInstance3D in holder.get_children():
		var used: int = counts.get(String(part.name), 0)
		part.multimesh.visible_instance_count = used
		part.visible = used > 0


## A patch lies on the slope of the ground: a metre of flat mesh would float on a hill. Next to
## a wall or a step the slope is capped, or the shear would stretch the blades like spears.
func _lay(x: float, z: float, turn: float, size: float, origin: Vector3) -> Transform3D:
	var height: float = _height_source.call(x, z)
	var rise_x: float = float(_height_source.call(x + 0.6, z)) - height
	var rise_z: float = float(_height_source.call(x, z + 0.6)) - height
	var across := Vector3(1.0, clampf(rise_x / 0.6, -MAX_SLOPE, MAX_SLOPE), 0.0)
	var along := Vector3(0.0, clampf(rise_z / 0.6, -MAX_SLOPE, MAX_SLOPE), 1.0)
	var tilt := Basis(across, Vector3.UP, along)
	var basis := tilt * Basis(Vector3.UP, turn).scaled(Vector3.ONE * size)
	return Transform3D(basis, Vector3(x, height, z) - origin)


## Height of the meadow around a patch (m), whatever kind the patch itself is.
static func _meadow_top(clump: float, share: float) -> float:
	var step := clampf(clump * TOPS.size() - 0.5, 0.0, TOPS.size() - 1.001)
	var top := lerpf(TOPS[int(step)], TOPS[int(step) + 1], fract_of(step))
	return top * 1.02 * (0.75 + 0.5 * clump) * (0.45 + 0.55 * share)


static func fract_of(value: float) -> float:
	return value - floorf(value)
