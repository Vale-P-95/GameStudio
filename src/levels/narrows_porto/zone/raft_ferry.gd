## The raft as the water and Wren's arms move it, while the tide is on (D-152). She takes the rope
## and hauls, one armful after the other: the raft has its weight, gathers way, glides on when she
## lets go and is stopped by her hands on the rope at the landing. From the other shore she brings
## it over with a thinner line made fast to it. The waves heave and tilt it, push it on and hold it
## back.
##
## Holding the key she hauls steadily and always gets there. Pressed again, the next armful has her
## whole weight in it: worth more while the water goes her way, less against it.
##
## The sums are those of FloatingHull; here the rope keeps the raft on its line (z) and facing it.
class_name RaftFerry
extends Node3D

const ROPE := "res://assets/art/environments/narrows_porto/corda.tres"
## The six casks: where the two ends of their rows are buoyed from the middle, the area and the
## lowest point of each as an upright box that holds as much water (m, m²), and its height (m).
const CASK_ROWS := Vector2(1.04, 1.03)
const CASK_AREA := 0.56
const CASK_LOW := 0.133
const CASK_HIGH := 0.5
## The ends of the casks from the middle (m): what touches the bed.
const CASK_ENDS := Vector2(1.39, 1.03)
## The deck over the bottom of the casks, and over still water with nobody on it (m).
const DEEP := 0.98
const DECK := 0.615
## What the casks offer to the water going ahead (m²) and how badly they part it: two rows of round
## casks end to end, half under, blunt at the front. Estimated from long cylinders.
const FRONT := 0.385
const BLUNT := 0.8
## Where the middle of its weight is, from the bottom of the casks (m).
const WEIGHT := Vector3(0.0, 0.68, 0.0)
const GYRATION := Vector3(1.25, 1.2, 1.2)
## Farther than this from the camera nobody sees it move (m).
const SEEN := 110.0
## The sea that changes by more than this in one step has not risen: another hour was chosen (m).
const ANOTHER_HOUR := 0.1

## Where she stands to haul, from the middle of the deck, and the rope she hauls on (m).
const STAND := Vector3(0.0, 0.0, -1.2)
const ROPE_AT := Vector2(0.82, -1.66)
## Where she stands ashore, the head of the pile the line goes around, and where on the raft it is
## made fast: the near shore first (the reef), then the beach.
const SHORES: Array[Vector3] = [Vector3(-25.0, 0.95, 5.1), Vector3(-8.15, 0.95, 5.4)]
const PILES: Array[Vector3] = [Vector3(-24.16, 1.5, 4.56), Vector3(-9.0, 1.5, 4.86)]
const EYE := Vector3(1.05, 0.5, -1.42)
## How high over her feet she holds the line ashore, and how far in front of her (m).
const LINE_HELD := Vector2(0.98, 0.5)
const LINE_RADIUS := 0.013
## Rope left over in a line nobody hauls on, and in one that is hauled (share of it).
const LOOSE := 0.03
const TAUT := 0.0006
## Half the distance between her hands, and how far before and behind her they go (m).
const HANDS_APART := 0.13
const ARMFUL := 0.36
## How far she turns from the rope toward where she goes (degrees).
const TURNED := 35.0
## The movement of the crank twists her to the right by this much: she is turned back (degrees).
const TWISTED := 30.0
## It has her feet this high, for the step of the crane (m).
const STEP_OF_CRANK := 0.11
## Share of an armful in which she hauls; in the rest one hand holds and the other goes ahead.
const HAULS := 0.75
## With how much of a pull that one hand holds.
const ONE_HAND := 0.25
## The water that begins to be on her side, and that is so in full (share of the most it can).
const WITH := Vector2(-0.1, 0.35)
## The key up for less than this is a tap: she does not stop (s).
const TAP := 0.2

@export_group("Her pull")
## Mean pull over an armful (N), her feet braced, as a strong rower for ten seconds: steadily, and
## with her whole weight in it against the water and with it.
@export var steady := 470.0
@export var against := 320.0
@export var with_it := 680.0
## Seconds of an armful.
@export var armful_time := 0.9
## Seconds she takes to step up to the rope.
@export var step_time := 0.3
## With the key up this long she lets go (s).
@export var lets_go := 0.45
## Her hands stop it with at most this (N), to come in at this speed (m/s).
@export var brake := 700.0
@export var lands_at := 0.8
@export_group("Landing")
## Nearer than this to a stop and slower than this, the hook of the landing holds it (m, m/s).
@export var hook_reach := 0.3
@export var hook_speed := 0.6
@export var hook_stiff := 2500.0
@export_group("")

var raft: FloatingHull
## She has the rope, or the line, in her hands.
var is_hauled := false
## She hauls from the shore.
var from_shore := false
## The way it is hauled: 1 toward the beach, -1 toward the reef.
var heading := 1.0
## Whether the armful she is in has her whole weight in it, and how much the water went her way when
## she began it (-1 to 1).
var is_heave := false
var with_water := 0.0
## Mean pull of the armful she is in (N).
var pull := 0.0

var _level: NarrowsPorto
var _sea: HarbourSea
var _carrier: ZoneCarrier
var _works: RaftWorks
var _bed := -INF
var _level_before := INF
var _rests := false
var _under: Array[Color] = []
var _way := Vector2.ZERO
var _wind := Vector2.ZERO
var _reads := 0
var _armful := 0.0
var _grip := 0.0
var _round := 0.0
var _held_for := 0.0
var _let_for := 0.0
var _was_held := false
var _pressed := false
var _spent := false
var _came_from := Vector3.ZERO
var _came_facing := 0.0
var _fell := 0.0
var _lines: Array[ArrayMesh] = []
var _taut: Array[float] = [0.0, 0.0]
var _drawn_at: Array[Vector3] = [Vector3.INF, Vector3.INF]
var _prompts: Array[Station] = []


## Takes over the raft of `level`. Call once; then `start` and `sail` while the tide is on.
func serve(level: NarrowsPorto, carrier: ZoneCarrier, works: RaftWorks) -> void:
	_level = level
	_sea = level.get_node("Sea")
	_carrier = carrier
	_works = works
	raft = make_hull()
	raft.surface = _water_over
	raft.stream = _water_goes
	_build_lines()
	for i in 3:
		var prompt := Station.create("UI.NARROWS.RAFT", 1.3)
		add_child(prompt)
		_prompts.append(prompt)
		if i < 2:
			prompt.position = SHORES[i] + Vector3.UP * 0.9


## Six casks and a deck, without the sea.
static func make_hull() -> FloatingHull:
	var hull := FloatingHull.new()
	for z: float in [-CASK_ROWS.y, CASK_ROWS.y]:
		for x: float in [-CASK_ROWS.x, 0.0, CASK_ROWS.x]:
			hull.columns.append(Vector3(x, CASK_LOW, z))
			hull.areas.append(CASK_AREA)
			hull.heights.append(CASK_HIGH)
	hull.weight_at = WEIGHT
	hull.gyration = GYRATION
	hull.turning_damped = Vector3(0.35, 0.35, 0.35)
	hull.side = Vector2(FRONT * BLUNT / FloatingHull.AHEAD, 1.0)
	hull.float_at(DEEP - DECK)
	return hull


## Lays it at the nearer stop on the still sea of now.
func start() -> void:
	_rests = false
	_look_under(true)
	_lie_still()


## Puts it at the beach, or at the reef.
func moor(at_beach: bool) -> void:
	raft.place.origin.x = _carrier.far.x if at_beach else _carrier.near.x
	_carrier._along = 1.0 if at_beach else 0.0
	start()
	_carrier.jumped()


func middle() -> float:
	return raft.place.origin.x


## Goes on by a tick: her, the water, the hook, and everything that goes with the raft.
func sail(delta: float) -> void:
	if absf(_sea.level - _level_before) > ANOTHER_HOUR:
		start()
	_carrier.aground = _sea.level < TideWorks.RAFT_SAILS
	_read_her(delta)
	var camera := get_viewport().get_camera_3d()
	var far := camera != null and camera.global_position.distance_to(raft.place.origin) > SEEN
	if _carrier.aground or (far and not is_hauled):
		# On the bed, or too far to be seen moving.
		if not _rests or _level_before != _sea.level:
			_look_under(true)
			_lie_still()
			_rests = true
		_level_before = _sea.level
		return
	_rests = false
	_level_before = _sea.level
	_look_under(false)
	_weigh_her()
	raft.haul = Vector3.RIGHT * (_hauled(delta) + _hooked())
	raft.haul_at = raft.place * Vector3(0.0, DEEP + ROPE_AT.x, 0.0)
	raft.step(delta)
	_keep_on_the_rope()
	_sea.pushers.append(
		Vector4(
			middle(),
			raft.place.origin.z,
			1.2,
			HarbourSwell.push_of(maxf(absf(raft.slap), absf(raft.speed.x) * 0.3))
		)
	)
	_lay()
	if is_hauled:
		_hold_her(delta)


## Which shore she may haul it from, standing at `at`: 0 the reef, 1 the beach, -1 none. It must be
## somewhere else, afloat, and have been untied once.
func shore_of(at: Vector3) -> int:
	if _carrier.aground or not _carrier.freed:
		return -1
	for i in 2:
		var off := at - SHORES[i]
		if Vector2(off.x, off.z).length() < 1.5 and absf(off.y) < 1.2:
			return i if absf(middle() - _stop(i)) > hook_reach else -1
	return -1


## She leaves the rope: the raft goes on by itself.
func let_go() -> void:
	if not is_hauled:
		return
	is_hauled = false
	pull = 0.0
	_level.player.work.stop()


func _stop(i: int) -> float:
	return _carrier.near.x if i == 0 else _carrier.far.x


func _goal() -> float:
	return _carrier.far.x if heading > 0.0 else _carrier.near.x


## Her hands: the key takes the rope, held it hauls, pressed again it puts her weight in.
func _read_her(delta: float) -> void:
	var wren := _level.player
	if wren == null:
		return
	var held := wren.input.interact_held
	var fresh := held and not _was_held
	_was_held = held
	if not held:
		_spent = false
	_pressed = _pressed or fresh
	_let_for = 0.0 if held else _let_for + delta
	var aboard := _carrier.carries(wren.global_position)
	var shore := -1 if aboard else shore_of(wren.global_position)
	var free := wren.state == Player.State.MOVE and not is_hauled and not _carrier.aground
	_prompts[2].global_position = _carrier.global_transform * (_deck() * (STAND + Vector3.UP * 0.9))
	_prompts[2].visible = free and aboard
	for i in 2:
		_prompts[i].visible = free and shore == i
	if is_hauled:
		if wren.state != Player.State.WORK:
			is_hauled = false  # a jump, or a blow
			pull = 0.0
		elif _let_for > lets_go or absf(_goal() - middle()) < 0.05:
			# After it has come in, the key must go up before it takes the rope again.
			_spent = held
			let_go()
		return
	if not held or _spent or not free or not (aboard or shore >= 0) or not wren.work.start():
		return
	is_hauled = true
	wren.work.step_down = STEP_OF_CRANK
	from_shore = not aboard
	_carrier.freed = true
	_held_for = 0.0
	_armful = armful_time
	_pressed = true
	_came_from = wren.global_position
	if aboard:
		_came_from = _deck().affine_inverse() * _carrier.to_local(wren.global_position)
	_came_facing = wren.visual.rotation.y
	heading = _way_to_go(shore)


## From a shore, toward her. Aboard, to the other side; in the middle, where she points, or on.
func _way_to_go(shore: int) -> float:
	if shore >= 0:
		return 1.0 if shore == 1 else -1.0
	if absf(middle() - _carrier.near.x) < 1.0:
		return 1.0
	if absf(middle() - _carrier.far.x) < 1.0:
		return -1.0
	var wren := _level.player
	var points := MovementMath.camera_relative(wren.input.move, wren.camera_yaw).x
	return signf(points) if absf(points) > 0.3 else heading


## What her arms do to the raft in this tick (N, along x).
func _hauled(delta: float) -> float:
	if not is_hauled:
		return 0.0
	_held_for += delta
	if _held_for < step_time:
		return 0.0
	_armful += delta
	# With the wave her hands go ahead at once; otherwise the armful she is in comes to its end.
	if _pressed and _armful > armful_time * 0.5 and water_with(heading) > WITH.x:
		_armful = armful_time
	if _armful >= armful_time:
		_armful = fmod(_armful, armful_time) if _held_for > step_time + delta else 0.0
		_begin_armful()
	var left := (_goal() - middle()) * heading
	var goes := raft.speed.x * heading
	# As fast as her hands can still stop it: she holds the rope back.
	var may := sqrt(lands_at * lands_at + 2.0 * brake * 0.8 / raft.mass * maxf(left, 0.0))
	if goes > may:
		return -heading * minf((goes - may) * raft.mass * 12.0, brake)
	return heading * pull * effort(_armful / armful_time)


func _begin_armful() -> void:
	is_heave = _pressed
	_pressed = false
	with_water = water_with(heading)
	pull = steady
	if is_heave:
		pull = lerpf(against, with_it, smoothstep(WITH.x, WITH.y, with_water))
	if _let_for > TAP:
		pull = 0.0


## How much the water goes her way now, from -1 to 1: 1 at the crest of a wave that runs there.
func water_with(way: float) -> float:
	var here := _under[-1]
	var deep := maxf(_sea.level - here.a, 0.3)
	var most := here.g * _sea.swell * sqrt(FloatingHull.GRAVITY / deep)
	var goes := _water_goes(Vector2(middle(), raft.place.origin.z)).x
	return clampf(goes * way / maxf(most, 0.02), -1.0, 1.0)


## How hard she pulls at each moment of an armful, over its mean: 1 on the whole. Pure.
static func effort(part: float) -> float:
	var full := (1.0 - ONE_HAND * (1.0 - HAULS)) / (HAULS * 0.8)
	if part >= HAULS:
		return ONE_HAND
	var through := part / HAULS
	return full * minf(1.0, minf(through, 1.0 - through) / 0.2)


## The hook of a landing takes the raft when it comes in slowly, and gives way to her pull.
func _hooked() -> float:
	if is_hauled:
		return 0.0
	for i in 2:
		var off := _stop(i) - middle()
		if absf(off) < hook_reach and absf(raft.speed.x) < hook_speed:
			return off * hook_stiff - raft.speed.x * 1.6 * sqrt(hook_stiff * raft.mass)
	return 0.0


## The rope through the two rings keeps it on its line and facing it; the landings stop it.
func _keep_on_the_rope() -> void:
	var leans := raft.place.basis.get_euler()
	leans.y = 0.0
	raft.place.basis = Basis.from_euler(leans)
	raft.turning.y = 0.0
	raft.speed.z = 0.0
	raft.place.origin.z = _carrier.near.z
	var from := minf(_carrier.near.x, _carrier.far.x)
	var to := maxf(_carrier.near.x, _carrier.far.x)
	var at := clampf(middle(), from, to)
	if at != middle():
		raft.place.origin.x = at
		raft.speed.x *= -0.12


## The middle of where she stands, and how it leans.
func _deck() -> Transform3D:
	return raft.place * Transform3D(Basis.IDENTITY, Vector3.UP * DEEP)


func _lay() -> void:
	_carrier.near.y = _still_deck()
	_carrier.far.y = _carrier.near.y
	_carrier.lie_at(_deck(), is_hauled or absf(raft.speed.x) > 0.15)
	_works.guard_at(_deck().origin.y)


func _still_deck() -> float:
	return maxf(_sea.level + DECK, _bed + DEEP)


func _lie_still() -> void:
	_level_before = _sea.level
	raft.speed = Vector3.ZERO
	raft.turning = Vector3.ZERO
	var x := lerpf(_carrier.near.x, _carrier.far.x, _carrier._along)
	raft.place = Transform3D(Basis.IDENTITY, Vector3(x, _still_deck() - DEEP, _carrier.near.z))
	_lay()


## Her weight where she stands, and the blow when she jumps aboard.
func _weigh_her() -> void:
	var wren := _level.player
	raft.load_mass = 0.0
	if wren == null or not _carrier.carries(wren.global_position):
		_fell = 0.0
		return
	if not wren.is_on_floor() and wren.state != Player.State.WORK:
		_fell = minf(wren.velocity.y, 0.0)
		return
	raft.load_at = wren.global_position
	raft.load_mass = TideWorks.WREN
	if _fell < -0.5:
		raft.strike(wren.global_position, Vector3.UP * TideWorks.WREN * _fell)
	_fell = 0.0


## She stands at the rope and her hands go along it. The movement of her body is a stand-in: the one
## of the crank, until there is a true one from a video (D-152).
func _hold_her(delta: float) -> void:
	var wren := _level.player
	var share := smoothstep(0.0, 1.0, _held_for / step_time)
	var goes := -heading if from_shore else heading
	wren.velocity = Vector3.ZERO
	var middle_of := Vector3.ZERO
	if from_shore:
		var shore := 1 if heading > 0.0 else 0
		wren.global_position = _came_from.lerp(SHORES[shore], share)
		middle_of = SHORES[shore] + Vector3(0.0, LINE_HELD.x, -LINE_HELD.y)
	else:
		var deck := _carrier.global_transform * _deck()
		wren.global_position = deck * _came_from.lerp(STAND, share)
		middle_of = deck * Vector3(STAND.x, ROPE_AT.x, ROPE_AT.y)
	# What she grips stands still on the rope while the raft goes; then the hands go ahead again.
	var part := _armful / armful_time
	if part < HAULS:
		_grip = maxf(_grip - absf(raft.speed.x) * delta, -ARMFUL)
	else:
		_grip = move_toward(_grip, ARMFUL, ARMFUL * 2.0 / (armful_time * (1.0 - HAULS)) * delta)
	_round += delta / armful_time * TAU
	var faces := Vector3.FORWARD.rotated(Vector3.UP, deg_to_rad(TWISTED - goes * TURNED))
	var ahead := MovementMath.yaw_of(faces)
	wren.visual.rotation.y = lerp_angle(_came_facing, ahead, share)
	wren.work.hold(middle_of + Vector3.RIGHT * goes * _grip, Vector3.LEFT, HANDS_APART, _round)


## Reads the map of the sea again: under one cask a tick, or under `all` of them.
func _look_under(all: bool) -> void:
	var count := raft.columns.size()
	if all:
		_under.resize(count + 1)
		raft.place.origin.z = _carrier.near.z
		raft.place.origin.x = lerpf(_carrier.near.x, _carrier.far.x, _carrier._along)
	_wind = _sea.blows()
	for i in count + 1 if all else 1:
		var which := i if all else _reads
		var at := raft.place * (raft.columns[which] if which < count else Vector3.ZERO)
		_under[which] = _sea.sea_at(Vector2(at.x, at.z))
		if which == count:
			_way = TideWorks.way_of_swell(_sea, Vector2(at.x, at.z))
	_reads = (_reads + 1) % (count + 1)
	if not all:
		return
	_bed = -INF
	for x: float in [-1.0, 1.0]:
		for z: float in [-1.0, 1.0]:
			var end := Vector2(middle(), _carrier.near.z) + Vector2(x, z) * CASK_ENDS
			_bed = maxf(_bed, _sea.sea_at(end).a)


func _water_over(column: int, at: Vector2) -> float:
	return _sea.level + _sea.waves_over(at, _under[column], _sea.time, _wind)


func _water_goes(at: Vector2) -> Vector3:
	return TideWorks.water_goes(_sea, at, _under[-1], _way)


func _build_lines() -> void:
	var worn: StandardMaterial3D = load(ROPE).duplicate()
	worn.albedo_color = RaftWorks.HEMP
	for i in 2:
		var drawn := MeshInstance3D.new()
		drawn.name = "Line%d" % i
		_lines.append(ArrayMesh.new())
		drawn.mesh = _lines[i]
		drawn.material_override = worn
		drawn.visibility_range_end = _works.rope_until
		drawn.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(drawn)


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	var lies := _carrier.lies()
	for i in 2:
		var hauls := is_hauled and from_shore and i == (1 if heading > 0.0 else 0)
		_taut[i] = move_toward(_taut[i], 1.0 if hauls else 0.0, delta * 3.0)
		var eye := lies * (EYE * Vector3(-1.0 if i == 0 else 1.0, 1.0, 1.0))
		if not hauls and _taut[i] == 0.0 and eye.distance_to(_drawn_at[i]) < RaftWorks.MOVED:
			continue
		_drawn_at[i] = eye
		var length := eye.distance_to(PILES[i]) * (1.0 + lerpf(LOOSE, TAUT, _taut[i]))
		var line := TideWorks.line_of(eye, PILES[i], length)
		if hauls:
			var hands := SHORES[i] + Vector3(0.0, LINE_HELD.x, -LINE_HELD.y)
			line.append(hands)
		RaftWorks.lay(_lines[i], line, LINE_RADIUS)
