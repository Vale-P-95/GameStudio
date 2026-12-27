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
const SHADER := preload("res://assets/art/shaders/storybook_grass.gdshader")
## A plant on its own is lit from the sides too: this share of its blades stands in the way.
const LONE_PLANT := 0.6
const LITTER_SHADER := preload("res://assets/art/shaders/storybook_litter.gdshader")
## The blades while LightInMatter is on. By path: a land with the light off must not load it.
const MEADOW_SHADER := "res://assets/art/shaders/meadow_grass.gdshader"
## Cells refilled in one frame while the viewer walks.
const CELLS_PER_FRAME := 2
## Time all the rings of a land share in one frame to fill cells while the viewer walks
## (microseconds). A cell that does not fit waits half filled, out of sight, for the next frame.
## A longer queue means a start or a jump, and is filled at full pace.
const FRAME_BUDGET_USEC := 3000
## Patches laid between two looks at the clock.
const PATCHES_PER_LOOK := 4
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
## The cell being filled, null when there is none.
var _filling: Filling
var _center := Vector2i(1 << 20, 0)
var _zones: LandZones
var _patches := FastNoiseLite.new()
## Height of the grass by clump, handed to the patches while LightInMatter is on; null when off.
var _meadow: MeadowMap


## A cell on its way: what is needed to go on laying its patches from where they stopped.
class Filling:
	var cell: Vector2i
	var holder: Node3D
	var origin: Vector3
	var rng := RandomNumberGenerator.new()
	## The next patch to lay, out of `per_cell`.
	var next := 0
	## For each kind of patch: where it is drawn, and how many are laid.
	var parts: Dictionary[String, MultiMesh] = {}
	var counts: Dictionary[String, int] = {}


## `spec`: cell (m), reach (cells on each side), per_cell (patches), kinds (names of
## GrassMeshes, from the shortest grass to the tallest), scale [min, max], colours (root, body,
## tip, fresh, ear), freshness, sway, fade_in, fade_out,
## thin_share and thin_over (see the shader). With `litter` the kinds are those of
## LitterMeshes, mixed at random (a repeated name comes up more often), and the colours are
## stone, wood, straw and leaf. `patches` is the block of GroundPatches.
## `height_at` is a Callable(x, z) -> float; `allowed` a Callable(x, z) -> float: 0 no grass
## (roads, fields), 1 full grass. `zones`, when given, colours it like the ground. `meadow` is
## the grass of the whole land for the light (LightInMatter), null when it is off.
func setup(
	spec: Dictionary,
	patches: Dictionary,
	height_at: Callable,
	allowed: Callable,
	zones: LandZones = null,
	meadow: MeadowMap = null
) -> void:
	_zones = zones
	_meadow = meadow
	_spec = spec
	_height_source = height_at
	_allowed = allowed
	_cell = float(spec["cell"])
	_reach = int(spec["reach"])
	_kinds = PackedStringArray(spec["kinds"])
	_patches.seed = int(spec.get("seed", 1))
	_patches.frequency = 1.0 / float(spec.get("clump_metres", 14.0))
	var litter: bool = spec.get("litter", false)
	var paint := litter_material(spec, patches) if litter else make_material(spec, patches)
	_fade_inside_the_square(paint)
	var blades := paint
	if meadow != null:
		blades = meadow_material(spec, patches)
		_fade_inside_the_square(blades)
		meadow.dress(blades)
	for kind in _kinds:
		if _meshes.has(kind):
			continue
		var mesh := LitterMeshes.patch(kind) if litter else GrassMeshes.patch_with_levels(kind)
		mesh.surface_set_material(0, blades if GrassMeshes.is_blades(kind) else paint)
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
	paint.shader = SHADER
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


## The same material with the light of a meadow that has depth, for blades only.
static func meadow_material(spec: Dictionary, patches: Dictionary) -> ShaderMaterial:
	var paint := make_material(spec, patches)
	paint.shader = load(MEADOW_SHADER)
	return paint


## Material of plants scattered one by one: blades take the light of a meadow while LightInMatter
## is on, flowers, ferns and moss never do.
static func plant_material(spec: Dictionary, patches: Dictionary, kind: String) -> ShaderMaterial:
	if plant_top(kind) == 0.0:
		return make_material(spec, patches)
	var paint := meadow_material(spec, patches)
	var blades := GrassMeshes.stand(kind).y / GrassMeshes.PATCH_GROUND
	paint.set_shader_parameter("leaf_area", minf(blades * LONE_PLANT, MeadowMap.MOST_AREA))
	return paint


## Height (m) of a scattered patch at size 1, 0 for what keeps the light of always.
static func plant_top(kind: String) -> float:
	return GrassMeshes.stand(kind).x if LightInMatter.is_on() else 0.0


## Custom data of a scattered patch: its colour and, while LightInMatter is on, how tall it stands.
static func plant_data(tint: Color, at: Transform3D, kind: String) -> Color:
	var data := tint.srgb_to_linear()
	if plant_top(kind) > 0.0:
		data.a = plant_top(kind) * at.basis.y.length()
	return data


## Material of the small things on the ground, with the colours and distances of `spec`.
static func litter_material(spec: Dictionary, patches: Dictionary) -> ShaderMaterial:
	var paint := ShaderMaterial.new()
	paint.shader = LITTER_SHADER
	for key: String in spec.get("colours", {}):
		paint.set_shader_parameter("%s_color" % key, Color(spec["colours"][key]))
	if spec.has("fade_out"):
		var fade: Array = spec["fade_out"]
		paint.set_shader_parameter("fade_out", Vector2(float(fade[0]), float(fade[1])))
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
		var left := FRAME_BUDGET_USEC - _budget_spent
		if walking and left <= 0:
			return
		var start := Time.get_ticks_usec()
		var goes_on := _fill_next(start + left if walking else 0)
		_budget_spent += Time.get_ticks_usec() - start
		if not goes_on:
			return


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
	if _filling != null and not _in_reach(_filling.cell):
		_spare.append(_filling.holder)
		_filling = null
	_waiting.clear()
	for dx in range(-_reach, _reach + 1):
		for dz in range(-_reach, _reach + 1):
			var cell := center + Vector2i(dx, dz)
			var is_begun := _filling != null and _filling.cell == cell
			if _in_reach(cell) and not _cells.has(cell) and not is_begun:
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


## The noise that picks tall or short patches, over a square land of `side` metres centred on the
## origin: a texel per metre, 0 the shortest grass and 1 the tallest.
func clump_image(side: int) -> Image:
	var noise := _patches.duplicate() as FastNoiseLite
	noise.offset = Vector3(-side * 0.5, -side * 0.5, 0.0)
	return noise.get_image(side, side, false, false, false)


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


## Fills the next cell, or goes on with the one begun, until the clock says `stop` (microseconds;
## 0: to its end). False when there is nothing left to do now.
func _fill_next(stop := 0) -> bool:
	if _filling == null:
		if _waiting.is_empty():
			return false
		_filling = _begin(_waiting.pop_back())
	if not _lay_patches(_filling, stop):
		return false
	var done := _filling
	_filling = null
	for part: MultiMeshInstance3D in done.holder.get_children():
		var used: int = done.counts.get(String(part.name), 0)
		part.multimesh.visible_instance_count = used
		part.visible = used > 0
	done.holder.show()
	_cells[done.cell] = done.holder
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
	holder.hide()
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
	part.set_meta(DrawDistance.DONE, true)


func _begin(cell: Vector2i) -> Filling:
	var filling := Filling.new()
	filling.cell = cell
	filling.holder = _spare.pop_back() if _spare else _new_holder()
	filling.rng.seed = hash(cell) + int(_spec.get("seed", 1))
	var corner := Vector2(cell) * _cell
	var height := float(_height_source.call(corner.x, corner.y))
	# The corner of a cell on the rim of the land has no ground: its height is not a number.
	filling.origin = Vector3(corner.x, height if is_finite(height) else 0.0, corner.y)
	filling.holder.position = filling.origin
	for part: MultiMeshInstance3D in filling.holder.get_children():
		filling.parts[String(part.name)] = part.multimesh
	return filling


## Lays the patches of a cell until its end (true) or until the clock says `stop` (false).
func _lay_patches(filling: Filling, stop: int) -> bool:
	var rng := filling.rng
	var corner := Vector2(filling.cell) * _cell
	var limits: Array = _spec["scale"]
	var total := int(_spec["per_cell"])
	var is_litter: bool = _spec.get("litter", false)
	var side := int(ceil(sqrt(float(total))))
	var step := _cell / side
	while filling.next < total:
		var i := filling.next
		if stop > 0 and i % PATCHES_PER_LOOK == 0 and Time.get_ticks_usec() >= stop:
			return false
		filling.next += 1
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
		if is_litter:
			pick = rng.randi() % _kinds.size()
		else:
			size *= (0.75 + 0.5 * clump) * (0.45 + 0.55 * share)
		var key := _kinds[pick]
		var count: int = filling.counts.get(key, 0)
		filling.parts[key].set_instance_transform(count, _lay(x, z, turn, size, filling.origin))
		var tint := _zones.tint_at(x, z) if _zones != null else Color.WHITE
		var custom := tint.srgb_to_linear()
		if _meadow != null:
			custom.a = _meadow.top(clump, share)
		filling.parts[key].set_instance_custom_data(count, custom)
		filling.counts[key] = count + 1
	return true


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
