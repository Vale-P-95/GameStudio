## What goes up and down with the tide in the harbour: the sailing boat under the crane, the raft
## with its rope, and the two landings built high enough for full water (D-141, step 3 of
## design/levels/narrows/maree.md). They take the place of the boat on trestles and of the low
## landings only while the tide is on; without it everything stands as it always stood.
##
## The model comes from tools/blender/narrows_porto/zone/marea_pezzi.py.
class_name TideWorks
extends FinishedCorner

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
const HULL := "BarcaMarea"
## The mast of the boat on trestles: the same one, with the boat.
const MAST := "BarcaVelaAlbero"
const LANDINGS: Array[String] = ["Pontile", "Secca"]
const LOW_LANDINGS: Array[String] = ["pontile della", "palo del pontile"]
## The boat of the grey plan: its pieces, and where they are.
const GREY_BOAT: Array[String] = ["barca a vela", "albero", "puntello"]
const GREY_ROOM := AABB(Vector3(4.0, -1.0, 1.4), Vector3(8.0, 8.0, 3.6))

## The boat seen from above: its middle and its half sides (m).
const BOAT := Vector2(8.0, 3.2)
const BOAT_HALF := Vector2(3.4, 1.1)
## Under its keel in the plan, and the sand it settles on (m).
const KEEL := 0.357
const SAND := 0.02
## How deep it sits in the water (m), and how much more than that lifts it upright.
const DRAUGHT := 0.4
const UPRIGHT := 0.12
## Dry, it leans on the leg toward the sea (rad).
const LEAN := 0.105
## Boards of the hold and highest of the rim, from under the keel (m).
const BOARDS := 0.203
const RIM := 1.64
## Middle of the weight of the boat with its load, from under the keel: a hair toward the sea, so it
## always settles on the leg of that side (m).
const WEIGHT := Vector3(0.0, 0.62, 0.006)
## Half widths at the waterline, from bow to stern, over the half length (m).
const BEAMS := [0.42, 0.8, 0.93, 0.8, 0.42]
const BEAMS_HALF := 2.75
## How much higher the bottom lies at the side than at the keel (share of the half width).
const RISES := 0.5
## The ends of the keel and the feet of the two legs, which touch the sand (m).
const KEEL_ENDS := 2.3
const LEGS_OUT := 1.155
## Farther than this from the camera nobody sees it move (m).
const SEEN := 110.0
## Wren with what she carries (kg).
const WREN := 62.0
## Slower than this (m/s and rad/s) on dry sand it is still.
const STILL := 0.004
## The sea that changes by more than this in one step has not risen: another hour was chosen (m).
const ANOTHER_HOUR := 0.1
## Half the inside of the hull at the height of LID, every half metre from the bow (m): no water
## is drawn inside it.
const INSIDE := [0.14, 0.37, 0.58, 0.74, 0.84, 0.89, 0.89, 0.84, 0.74, 0.58, 0.37, 0.14]
const INSIDE_HALF := 2.75
const LID := 0.52
## Where its four lines leave it, two toward the quay and two toward the sea, and where they are
## made fast: the lowest ring in the wall of the quay and three stakes in the sand. Two alone would
## let the swell carry it against the wall.
const BITTS: Array[Vector3] = [
	Vector3(-1.98, 1.49, -0.69),
	Vector3(1.73, 1.45, -0.77),
	Vector3(-1.9, 1.42, 0.7),
	Vector3(1.8, 1.4, 0.78),
]
const FAST: Array[Vector3] = [
	Vector3(2.86, 1.2, 0.17),
	Vector3(13.28, 0.92, 2.05),
	Vector3(3.0, 0.3, 6.6),
	Vector3(13.0, 0.3, 6.6),
]
const STAKE := Vector3(13.2, 0.0, 2.0)
## The stakes toward the sea are driven in deeper (m).
const SEA_STAKES := -0.62
## Rope left over in them when they are stretched the most (share of it), and its half thickness.
const SLACK := 0.02
const LINE_RADIUS := 0.013
const LINE_PIECES := 14
## Rope left over at the highest tide for the boat to move in (m).
const PLAY := 0.12

## The deck of the raft over the water, and its casks under the deck (m).
const RAFT_DECK := 0.6
const RAFT_DEEP := 0.98
## The ends of its casks from its middle (m).
const RAFT_CASKS := Vector2(1.39, 1.03)
## It floats all the way across from here up (m): under it, the ford is open.
const RAFT_SAILS := -0.45
const RAFT_TAKES := 0.35
const WHEEL_HEIGHT := 1.4
## How far under the wheels the stones hang with the raft at its deck of today (m).
const STONES := 0.55

## The landings: deck and steps, as in marea_pezzi.py.
const DECK := 0.95
const DECK_THICK := 0.2
const TREAD := 0.28
const RISE := 0.2

## The boat as the water moves it.
var hull: FloatingHull

var _level: NarrowsPorto
var _sea: HarbourSea
var _crane: HarbourCrane
var _raft: ZoneCarrier
var _raft_works: RaftWorks
var _wheels: TideWheels
var _stones: Array[Node3D] = []
var _boat: AnimatableBody3D
## The map of the sea under each part of the bottom, and the next one to read again: it hardly
## changes where a moored boat goes.
var _under: Array[Color] = []
var _reads := 0
var _wind := Vector2.ZERO
var _way := Vector2.ZERO
var _fell := 0.0
var _resting_at := INF
var _level_before := INF
var _lines: Array[ArrayMesh] = []
var _lengths := PackedFloat32Array()
var _drawn_at := Transform3D(Basis.IDENTITY, Vector3.INF)
## Shapes that stop her with the tide, and those that do without.
var _with: Array[CollisionShape3D] = []
var _without: Array[CollisionShape3D] = []
var _hidden: Array[Node3D] = []
var _crane_before: Array = []
var _raft_before := Vector2.ZERO


## Takes its place in the finished `level`. Call once, after the crane and the raft are there.
func serve(level: NarrowsPorto) -> void:
	_level = level
	_sea = level.get_node("Sea")
	_crane = level.get_node("Gru")
	_raft = level.get_node("Zattera")
	_raft_works = level.get_node("ZatteraBotti")
	_crane_before = [_crane.boat, _crane.hold_floor, _crane.boat_rim]
	_raft_before = Vector2(_raft.near.y, _raft.far.y)
	_build_boat()
	_build_lines()
	_make_hull()
	_build_wheels()
	_build_landings()
	for title in LANDINGS:
		_hidden.append(level.get_node(title))
	for shape: CollisionShape3D in level.get_node("Collisions").get_children():
		if LOW_LANDINGS.any(func(title: String) -> bool: return shape.name.begins_with(title)):
			_without.append(shape)
	level.tide.switched.connect(_switch)
	_switch(level.tide.active)


func _switch(on: bool) -> void:
	visible = on
	for old in _hidden:
		old.visible = not on
	for shape in _with:
		shape.set_deferred(&"disabled", not on)
	for shape in _without:
		shape.set_deferred(&"disabled", on)
	_raft_works.run_over(_wheels if on else null)
	set_physics_process(on)
	# Without lamps a finished corner rests: the lines and the stones would never be drawn.
	set_process(on)
	_sea.pushers.clear()
	if on:
		_start()
		_settle()
		return
	_crane.boat_lies(_crane_before[0], _crane_before[1], _crane_before[2])
	_raft.aground = false
	_raft.float_at(_raft_before.x, _raft_before.y)
	_raft_works.guard_at(_raft_before.x)


func _physics_process(delta: float) -> void:
	_sail(delta)
	_settle()


func _process(delta: float) -> void:
	if sun != null:
		super(delta)
	if not visible or _boat == null:
		return
	_stones[0].position = _wheels.stone_near
	_stones[1].position = _wheels.stone_far
	var at := _boat.get_global_transform_interpolated()
	var moved := (at * BITTS[0]).distance_to(_drawn_at * BITTS[0])
	moved = maxf(moved, (at * BITTS[3]).distance_to(_drawn_at * BITTS[3]))
	if not is_finite(moved) or moved > RaftWorks.MOVED:
		_drawn_at = at
		for i in _lines.size():
			RaftWorks.lay(_lines[i], line_of(at * BITTS[i], FAST[i], _lengths[i]), LINE_RADIUS)


## Everything where the sea of this moment puts it.
func _settle() -> void:
	var at := hull.place
	var leans := absf(at.basis.z.y)
	var middle := Vector2(at.origin.x, at.origin.z)
	_crane.boat_lies(
		Rect2(middle - BOAT_HALF, BOAT_HALF * 2.0).grow(RIM * leans),
		at.origin.y + BOARDS + leans * HarbourCrane.BASKET,
		at.origin.y + RIM + leans * BOAT_HALF.y
	)
	_boat.transform = at
	_raft.aground = _sea.level < RAFT_SAILS
	var bob := _wave(Vector2(_raft.place().x, _raft.place().z)) * RAFT_TAKES
	_raft.float_at(_raft_deck(_raft.near, bob), _raft_deck(_raft.far, bob))
	_raft_works.guard_at(_raft.height())


## The boat where the still sea of now leaves it, before the waves begin to move it.
func _start() -> void:
	var pose := boat_pose(_sea.level)
	hull.place = _boat_at(pose, 0.0)
	hull.speed = Vector3.ZERO
	hull.turning = Vector3.ZERO
	_resting_at = INF
	_level_before = _sea.level
	_look_under(true)


## One step of the boat on the water.
func _sail(delta: float) -> void:
	if absf(_sea.level - _level_before) > ANOTHER_HOUR:
		_start()
	var camera := get_viewport().get_camera_3d()
	if camera != null and camera.global_position.distance_to(hull.place.origin) > SEEN:
		# Too far to be seen moving: where the still sea would have it.
		if _resting_at != _sea.level:
			_start()
			_resting_at = _sea.level
		_sea.pushers.clear()
		return
	_level_before = _sea.level
	var aboard := _weigh_wren()
	# Dry and still, with the sea where it was: nothing to work out.
	if _resting_at == _sea.level and not aboard:
		return
	_resting_at = INF
	_look_under(false)
	hull.step(delta)
	_sea.pushers.clear()
	if hull.wetted > 0.0:
		var push := HarbourSwell.push_of(hull.slap)
		for to: float in [-1.0, 1.0]:
			var end := hull.place * Vector3(to * 1.3, 0.0, 0.0)
			_sea.pushers.append(Vector4(end.x, end.z, 0.85, push * hull.wetted))
		_stir()
	elif hull.speed.length() < STILL and hull.turning.length() < STILL:
		_resting_at = _sea.level


## The waves the boat makes, and those it stops, where the sea works them out.
func _stir() -> void:
	if _sea.stirred == null:
		return
	var at := hull.place.origin
	var top := _water_over(0, Vector2(at.x, at.z))
	var yaw := atan2(-hull.place.basis.x.z, hull.place.basis.x.x)
	var half := Vector2(BEAMS_HALF, BOAT_HALF.y)
	_sea.stirred.press(1, at, yaw, half, clampf(top - at.y, 0.0, RIM), _water_goes(BOAT))


## Her weight where she stands, and the blow when she jumps in. True if she is aboard.
func _weigh_wren() -> bool:
	var wren := _level.player
	hull.load_mass = 0.0
	if wren == null:
		return false
	var at := hull.place.affine_inverse() * wren.global_position
	var aboard := absf(at.x) < BOAT_HALF.x and absf(at.z) < BOAT_HALF.y and at.y > 0.0
	aboard = aboard and at.y < RIM + 1.2
	if not aboard or not wren.is_on_floor():
		_fell = minf(wren.velocity.y, 0.0) if aboard else 0.0
		return aboard
	hull.load_at = wren.global_position
	hull.load_mass = WREN
	if _fell < -0.5:
		hull.strike(wren.global_position, Vector3.UP * WREN * _fell)
	_fell = 0.0
	return true


## Reads the map of the sea again: under one column a tick, or under `all` of them.
func _look_under(all: bool) -> void:
	var count := hull.columns.size()
	if all:
		_under.resize(count + 1)
	_wind = _sea.blows()
	for i in count + 1 if all else 1:
		var which := i if all else _reads
		if which < count:
			var at := hull.place * hull.columns[which]
			_under[which] = _sea.sea_at(Vector2(at.x, at.z))
		else:
			_look_along()
	_reads = (_reads + 1) % (count + 1)


## The middle of the boat, and the way the swell takes there: where it comes later.
func _look_along() -> void:
	var at := Vector2(hull.place.origin.x, hull.place.origin.z)
	_under[-1] = _sea.sea_at(at)
	var late := Vector2(
		_sea.sea_at(at + Vector2.RIGHT).r - _sea.sea_at(at + Vector2.LEFT).r,
		_sea.sea_at(at + Vector2.DOWN).r - _sea.sea_at(at + Vector2.UP).r
	)
	_way = late.normalized()


func _water_over(column: int, at: Vector2) -> float:
	return _sea.level + _sea.waves_over(at, _under[column], _sea.time, _wind)


## How the water moves with the swell where the boat is (m/s): in the shallows it all goes to and
## fro, as fast as the wave is high.
func _water_goes(at: Vector2) -> Vector3:
	var here := _under[-1]
	var now := HarbourSwell.height(at, here, _sea.time, _sea.level, _sea.swell)
	var then := HarbourSwell.height(at, here, _sea.time + 0.05, _sea.level, _sea.swell)
	var deep := maxf(_sea.level - here.a, 0.3)
	var goes := _way * clampf(now, -deep, deep) * sqrt(FloatingHull.GRAVITY / deep)
	return Vector3(goes.x, (then - now) / 0.05, goes.y)


func _make_hull() -> void:
	hull = FloatingHull.new()
	hull.shape(PackedFloat32Array(BEAMS), BEAMS_HALF, RISES, RIM)
	hull.weight_at = WEIGHT
	hull.gyration = Vector3(0.93, 1.9, 1.9)
	hull.side = Vector2(0.5, 2.0)
	for to: float in [-1.0, 1.0]:
		hull.feet.append(Vector3(to * KEEL_ENDS, 0.0, 0.0))
		hull.feet.append(Vector3(0.0, tan(LEAN) * LEGS_OUT, to * LEGS_OUT))
	hull.bitts = PackedVector3Array(BITTS)
	hull.moorings = PackedVector3Array(FAST)
	hull.lengths = _lengths
	hull.float_at(DRAUGHT)
	# The sand gives a little under its weight.
	hull.bed = SAND + hull.mass * FloatingHull.GRAVITY / (FloatingHull.SAND_STIFF * 3.0)
	hull.surface = _water_over
	hull.stream = _water_goes


func _wave(at: Vector2) -> float:
	return _sea.waves_at(at, _sea.time)


## How much of the boat the sea carries at `level`: 0 on the sand, 1 afloat.
static func afloat(level: float) -> float:
	return smoothstep(0.0, UPRIGHT, level - SAND - DRAUGHT)


## Where the keel is (m) and how much the boat leans (rad) with the still sea at `level`. The water
## takes its weight before it lifts it: it comes upright first.
static func boat_pose(level: float) -> Vector2:
	var lifts := SAND + DRAUGHT
	return Vector2(
		maxf(SAND, level - DRAUGHT), LEAN * (1.0 - smoothstep(lifts - UPRIGHT, lifts, level))
	)


## The line of a rope `length` (m) long from `from` to `to`: what is left over hangs in the middle.
static func line_of(from: Vector3, to: Vector3, length: float) -> PackedVector3Array:
	var far := from.distance_to(to)
	var low := sqrt(maxf(length - far, 0.0) * far * 0.375)
	var line := PackedVector3Array()
	for i in LINE_PIECES + 1:
		var part := float(i) / LINE_PIECES
		line.append(from.lerp(to, part) + Vector3.DOWN * 4.0 * low * part * (1.0 - part))
	return line


func _boat_at(pose: Vector2, bob: float) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, pose.y), Vector3(BOAT.x, pose.x + bob, BOAT.y))


## The deck of the raft at a stop: on the water, or on the bed under its casks.
func _raft_deck(stop: Vector3, bob: float) -> float:
	var bed := -INF
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var cask := Vector2(stop.x, stop.z) + Vector2(x, z) * RAFT_CASKS
			bed = maxf(bed, _sea.sea_at(cask).a)
	return maxf(_sea.level + RAFT_DECK + bob, bed + RAFT_DEEP)


func _build_boat() -> void:
	_boat = _body("Boat")
	for prefix: String in ["", FAR, SHADOW + "_"]:
		var hull := find_child(prefix + HULL, true, false) as Node3D
		hull.reparent(_boat, false)
		var standing := _level.get_node("Barche")
		_hidden.append(standing.find_child(prefix + HULL.replace("Marea", "Vela"), true, false))
		var mast := standing.find_child(prefix + MAST, true, false) as Node3D
		_hidden.append(mast)
		var sailing := mast.duplicate() as Node3D
		_boat.add_child(sailing)
		sailing.position = -Vector3(BOAT.x, KEEL, BOAT.y)
	for shape: CollisionShape3D in _level.get_node("Collisions").get_children():
		if not _is_of_the_boat(shape):
			continue
		_without.append(shape)
		if shape.name.begins_with(GREY_BOAT[2]):
			continue
		var carried := shape.duplicate() as CollisionShape3D
		carried.position -= Vector3(BOAT.x, KEEL, BOAT.y)
		_boat.add_child(carried)
		_with.append(carried)
	for to: float in [-1.0, 1.0]:
		_with.append(_box(_boat, Vector3(0.14, 1.3, 0.14), Vector3(0.0, 0.79, to * 1.155)))
	_boat.add_child(_lid())


func _is_of_the_boat(shape: CollisionShape3D) -> bool:
	if not GREY_BOAT.any(func(title: String) -> bool: return shape.name.begins_with(title)):
		return false
	var hull := shape.shape as ConvexPolygonShape3D
	return GREY_ROOM.has_point(hull.points[0] if hull != null else shape.position)


## Seen by nobody: it is drawn before the water and nearer than it, so none is seen in the hold.
func _lid() -> MeshInstance3D:
	var outline := PackedVector3Array()
	var step := INSIDE_HALF * 2.0 / (INSIDE.size() - 1)
	for i in INSIDE.size() - 1:
		var x := i * step - INSIDE_HALF
		var a: float = INSIDE[i]
		var b: float = INSIDE[i + 1]
		var corners: Array[Vector3] = [
			Vector3(x, LID, -a),
			Vector3(x + step, LID, -b),
			Vector3(x + step, LID, b),
			Vector3(x, LID, a),
		]
		for k: int in [0, 1, 2, 0, 2, 3]:
			outline.append(corners[k])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = outline
	var plane := ArrayMesh.new()
	plane.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
	var clear := StandardMaterial3D.new()
	clear.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	clear.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	clear.cull_mode = BaseMaterial3D.CULL_DISABLED
	clear.albedo_color = Color(0.0, 0.0, 0.0, 0.0)
	clear.render_priority = -2
	var drawn := MeshInstance3D.new()
	drawn.name = "Lid"
	drawn.mesh = plane
	drawn.material_override = clear
	drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return drawn


## Four lines hold the boat when it floats: each is as long as its farthest pose asks.
func _build_lines() -> void:
	var worn: StandardMaterial3D = load(ROPE).duplicate()
	worn.albedo_color = RaftWorks.HEMP
	for i in BITTS.size():
		var longest := 0.0
		for name_of: String in HarbourTide.levels:
			var at := _boat_at(boat_pose(HarbourTide.levels[name_of]), 0.0)
			longest = maxf(longest, (at * BITTS[i]).distance_to(FAST[i]))
		_lengths.append(longest * (1.0 + SLACK) + PLAY)
		var drawn := MeshInstance3D.new()
		drawn.name = "Line%d" % i
		_lines.append(ArrayMesh.new())
		drawn.mesh = _lines[i]
		drawn.material_override = worn
		drawn.visibility_range_end = _raft_works.rope_until
		drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(drawn)
	var stake := find_child("Piolo", true, false) as Node3D
	stake.position = STAKE
	for i: int in [2, 3]:
		var other := stake.duplicate() as Node3D
		stake.get_parent().add_child(other)
		other.position = Vector3(FAST[i].x, SEA_STAKES, FAST[i].z)


func _build_wheels() -> void:
	var near := _raft_works.fast_near
	var far := _raft_works.fast_far
	_wheels = TideWheels.new(
		Vector3(near.x, WHEEL_HEIGHT, near.z), Vector3(far.x, WHEEL_HEIGHT, far.z)
	)
	_wheels.cut(_raft_works.way(_raft.near), STONES)
	for title: String in ["PesoPonente", "PesoSpiaggia"]:
		_stones.append(find_child(title, true, false))


## Decks, stairs and posts: her body goes up a slope over the steps, her feet find the steps.
func _build_landings() -> void:
	var body := _body("Landings")
	var steps := _body("LandingSteps", NarrowsPorto.STEP_LAYER)
	for spec: Dictionary in [
		{
			"sea": -9.4,
			"land": -1.6,
			"from": 5.0,
			"to": 7.0,
			"piles": [-9.0, -5.5, -2.4],
			"down": 0.0
		},
		{
			"sea": -24.0,
			"land": -27.5,
			"from": 4.7,
			"to": 7.3,
			"piles": [-24.16, -26.3],
			"down": 0.5
		},
	]:
		var out := signf(spec["sea"] - spec["land"])
		var half: float = (spec["from"] + spec["to"]) * 0.5
		var cut: float = spec["sea"] - out * TREAD * 3.0
		_deck(body, spec["land"], cut, spec["from"], spec["to"])
		_deck(body, cut, spec["sea"], spec["from"], half)
		_stairs(body, steps, Vector3(cut, out, 3.0), Vector2(half, spec["to"]), RISE)
		var treads := 4.0 if spec["down"] == 0.0 else 2.0
		var rise: float = (DECK - spec["down"]) / (treads + 1.0)
		var sides := Vector2(spec["from"], spec["to"])
		_stairs(body, steps, Vector3(spec["land"], -out, treads), sides, rise, 1.0)
		for x: float in spec["piles"]:
			for z: float in [spec["from"], spec["to"]]:
				_with.append(_box(body, Vector3(0.24, 4.5, 0.24), Vector3(x, -0.68, z)))


func _deck(body: Node3D, a: float, b: float, from: float, to: float) -> void:
	var size := Vector3(absf(b - a), DECK_THICK, to - from)
	var at := Vector3((a + b) * 0.5, DECK - DECK_THICK * 0.5, (from + to) * 0.5)
	_with.append(_box(body, size, at))


## `run`: where the steps begin (x), which way they go down, how many. `more`: steps the slope goes
## on for after the last one, down to the ground.
func _stairs(
	body: Node3D, steps: Node3D, run: Vector3, sides: Vector2, rise: float, more := 0.0
) -> void:
	var goes := (run.z + more) * TREAD
	var falls := (run.z + more) * rise
	var slope := ConvexPolygonShape3D.new()
	var corners := PackedVector3Array()
	for z: float in [sides.x, sides.y]:
		for low: float in [0.0, DECK_THICK]:
			corners.append(Vector3(run.x, DECK - low, z))
			corners.append(Vector3(run.x + run.y * goes, DECK - falls - low, z))
	slope.points = corners
	var shape := CollisionShape3D.new()
	shape.shape = slope
	body.add_child(shape)
	_with.append(shape)
	for i in int(run.z):
		var size := Vector3(TREAD, DECK_THICK, sides.y - sides.x)
		var top := DECK - rise * (i + 1.0)
		var x := run.x + run.y * TREAD * (i + 0.5)
		var at := Vector3(x, top - DECK_THICK * 0.5, (sides.x + sides.y) * 0.5)
		_with.append(_box(steps, size, at))


func _body(title: String, layer := NarrowsPorto.WORLD_LAYER) -> AnimatableBody3D:
	var body := AnimatableBody3D.new()
	body.name = title
	body.sync_to_physics = false
	body.collision_layer = layer
	body.collision_mask = 0
	body.set_meta(&"floor", "wood")
	add_child(body)
	return body


func _box(body: Node3D, size: Vector3, at: Vector3) -> CollisionShape3D:
	var box := BoxShape3D.new()
	box.size = size
	var shape := CollisionShape3D.new()
	shape.shape = box
	shape.position = at
	body.add_child(shape)
	return shape
