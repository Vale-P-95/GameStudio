## The leshy's ring and what happens in it (design/mechanics/incontro-leshy.md; script of act 2,
## 5.2). Whoever walks into it lost walks out where they walked in: the mist closes, and opens on
## the same bend of the road, turned towards the clue they have not read yet.
##
## Every 90 seconds a clue comes out. In between an old broken trunk among the others turns out to
## be him, never nearer than 13 m, and points away from what Wren should look for. The trunk is put
## there, and taken away, only where Wren cannot see it. Bread and salt on the stump, or the
## coat inside out, give the path back; whoever strikes him, or a living tree, waits longer.
##
## Child of a CedarDeepWorld, beside the NpcTalk of the woodcutter's wife.
class_name LeshyScenes
extends Node

signal carried_back(laps: int)
signal path_opened(offered: bool)

const SCENE := "res://src/gameplay/creatures/leshy/leshy.tscn"
const SCRIPT_PATH := "res://src/data/dialogue/act2_cedar_deep.dialogue"
const PEOPLE_PATH := "res://src/levels/cedar_deep/data/leshy_woodcutters.json"
const BREAD := "res://assets/art/3d/environments/cedar_deep/leshy_clues/leshy_bread_and_salt.glb"
const PATH_TURN := "res://audio/sfx/sfx_leshy_path_turn_01.wav"
## Something far off that Wren hears each time the path turns, never the same twice in a row: it
## comes from the clue still to be found. How far (m), and how long after the mist opens (s).
const LAP_SOUNDS: Array[String] = [
	"res://audio/sfx/sfx_leshy_woodpecker_01.wav",
	"res://audio/sfx/sfx_leshy_brook_01.wav",
	"res://audio/sfx/sfx_leshy_voices_01.wav",
]
const LAP_SOUND_FROM := 24.0
const LAP_SOUND_AFTER := 2.2
const CREATURE := &"leshy"
const MEETING := "c5_leshy"
const WIFE_TALK := "c5_leshy_wife"
## Paths of the layout: the road Wren comes from, and the way out.
const ENTRY_PATH := "yard_to_loop"
## What Wren wrote or heard that tells them what to do.
const LINE_BREAD := &"offering"
const LINE_COAT := &"inside_out"
const SEEN_MAN := &"shadowless_man"

## Seconds between two clues, and what an offence adds, up to a limit.
const CLUE_EVERY := 90.0
const OFFENCE := 90.0
const LONGEST_WAIT := 180.0
## He is on the ring's side of this distance from the edge when Wren is lost (m).
const INSIDE := 16.0
## The mist starts this far from the edge (m), and takes this long to open again (s). Only the last
## steps: at 14 m it lay on the Storm Road, and whoever walked along the edge saw nothing but grey.
const MIST_DEPTH := 6.0
const MIST_OPENS := 2.6
## A step longer than this is not a step: Wren rested or travelled (m).
const TRAVELLED := 8.0
## He shows himself this far from Wren (m), and goes when they come closer than NEVER_NEARER.
const APPEARS := Vector2(17.0, 26.0)
const NEVER_NEARER := 13.0
## Wren looks at the trunk this long before it moves (s).
const TRUNK_TIME := 0.9
## Farther than this the mist of the ring hides a trunk (m).
const MIST_HIDES := 90.0
## Places tried each second for the next trunk, and how far from where Wren looks (radians): first
## those behind something, that come into view as they walk.
const TRIES := 14
const AHEAD := 0.6
const ASIDE := 1.7
## Closer than this to the stump, or to the coat once it is out, he waits for Wren there (m).
const HOME_REACH := 60.0
const COAT_REACH := 45.0
## A trunk this close to Wren is the one that laughs (m).
const LAUGHS_WITHIN := 9.0
## Seconds between two of his visits, and how long one lasts at most.
const AWAY := Vector2(10.0, 18.0)
const STAYS := 26.0
## Wren has seen him after this long with him before their eyes (s).
const SEEN_TIME := 1.2
## Where the arm of the clip "Mislead" points, from the way he looks (radians, to his left).
const POINTS := 1.19
## He is turned from Wren at most this much when he points (radians).
const TURNED := 0.8

## When Wren turns the coat he laughs this far from them (m), on the first of these sides (radians
## from where they look) that has this much room (m).
const LAUGHS_FROM := 4.5
const LAUGHS_AT: Array[float] = [0.7, -0.7, 1.05, -1.05, 1.5, -1.5, 1.9, -1.9, 2.4, -2.4, PI]
const ROOM := 1.5
## Reach of the roots of his trunk, and the most the ground may drop across them (m).
const ROOTS := 0.8
const ROOTS_DROP := 0.3
## Points of his trunk that must all be out of sight for it to come or go: aside, up (m).
const TRUNK_POINTS: Array[Vector3] = [
	Vector3(0.0, 0.2, 0.0),
	Vector3(0.0, 1.3, 0.0),
	Vector3(0.0, 2.6, 0.0),
	Vector3(-1.0, 2.1, 0.0),
	Vector3(1.0, 2.1, 0.0),
]

## The stump of the layout (`forest_offering_stump`) is turned so that the clear side of its top is
## his, across from the road.
const STUMP_YAW := 38.0
## Where he stands at the stump, and where Wren's bread lies (from the stump, at its yaw).
const HIS_SIDE := Vector2(-0.27, -1.17)
const BREAD_AT := Vector3(-0.13, 1.0, -0.50)
const TALK_RADIUS := 3.2
const COAT_RADIUS := 3.4
## A swing that reaches a trunk this close is a blow to the tree (m), this long after it starts.
const TREE_REACH := 1.9
const TREE_HIT_AFTER := 0.25
const TREE_TALL := 3.4
## His gestures at the stump: how a line of the script begins, and what he does.
const GESTURES: Array[Array] = [
	["He looks at the bread", [&"Regard", &"StepAside"]],
	["He laughs", [&"Laugh"]],
]
const BREAD_LINE := "He looks at the bread"
const LAUGH_LINE := "He laughs"
const CUTTERS_LINE := "Three woodcutters"

var man: Leshy
var clues: LeshyClues
var stump: Node3D
var station: Station
var coat_station: Station
var page_station: Station
## True while the ring holds Wren.
var lost := false
var laps := 0
## Seconds until the next clue.
var wait := CLUE_EVERY
var center := Vector2.ZERO
var radius := 0.0
## Where the mist lets Wren out.
var start := Vector2.ZERO

var _world: CedarDeepWorld
var _talk: NpcTalk
var _mist := LeshyMist.new()
var _bread: Node3D
var _last := Vector2.INF
var _away := 4.0
var _try := 0.0
var _coat_spot := Vector2.INF
var _stays := 0.0
var _seen := 0.0
var _pointing := false
var _swing := -1.0
var _wren: Node3D
var _turn_sound: AudioStreamPlayer
var _far_sound: AudioStreamPlayer3D
var _lap_sounds: Array[AudioStream] = []
var _cutters: VillageLife
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_world = get_parent() as CedarDeepWorld
	if _world == null:
		return
	if not _world.is_node_ready():
		await _world.ready
	if _world.layout == null:
		return
	_talk = _world.get_node_or_null("NpcTalk") as NpcTalk
	var arena := _world.layout.arena("leshy")
	center = Vector2(arena["center"][0], arena["center"][1])
	radius = float(arena["r"])
	start = way_in(_world.layout.paths()[ENTRY_PATH]["pts"], center, radius - INSIDE)
	_build(arena)
	Events.game_loaded.connect(func(_slot: int) -> void: restore())
	_world.rested.connect(func(_poi: String, _preset: String) -> void: _let_go())
	if _talk != null:
		_talk.talk_finished.connect(_on_talk_finished)
	restore()


func _process(delta: float) -> void:
	if man == null or _world.player == null:
		return
	_find_wren()
	var at := Vector2(_wren.global_position.x, _wren.global_position.z)
	_update_ring(delta, at)
	_mist.apply(_world.environment)
	_update_stations()
	if not lost:
		if man.is_tree and _is_hidden(_flat(man.position)):
			man.leave()
		return
	wait -= delta
	if wait <= 0.0:
		_next_clue()
	clues.watch(delta, _wren.global_position, _looks())
	_visit(delta)
	if _swing >= 0.0:
		_swing -= delta
		if _swing < 0.0 and _hits_living_tree():
			offend()


## Puts the ring back as the story left it.
func restore() -> void:
	var story := GameSession.story
	_let_go()
	clues.show_up_to(story.leshy_clues, true)
	_bread.visible = story.leshy_offered
	if story.leshy_path_open and story.leshy_offered:
		_bring_back_cutters(true)
	if is_instance_valid(_talk) and _talk.station != null:
		_quiet_wife()


## The first point where the road `points` ([x, z], ...) comes within `reach` of `middle`.
static func way_in(points: Array, middle: Vector2, reach: float) -> Vector2:
	for i in points.size() - 1:
		var a := Vector2(points[i][0], points[i][1])
		var b := Vector2(points[i + 1][0], points[i + 1][1])
		if a.distance_to(middle) <= reach:
			return a
		var t := Geometry2D.segment_intersects_circle(a, b, middle, reach)
		if t >= 0.0:
			return a.lerp(b, t)
	return Vector2(points[-1][0], points[-1][1])


## True once Wren knows about the bread, or about the coat.
static func knows(line: StringName, book: Bestiary) -> bool:
	return book.has_line(CREATURE, line) or line in book.heard_of(CREATURE)


## Wren struck him or a living tree: the next clue is farther away. The found ones stay.
func offend() -> void:
	if lost:
		wait = minf(wait + OFFENCE, LONGEST_WAIT)


## The conversation at the stump: the old trunk on the other side of it is him.
func meet() -> void:
	if _talk == null or is_instance_valid(_talk.balloon) or GameSession.story.leshy_path_open:
		return
	man.process_mode = PROCESS_MODE_ALWAYS
	if man.is_tree and _flat(man.position).distance_to(_stump_side()) < 0.1:
		man.wake()
	else:
		man.appear(_stump_side(), _flat(stump.position), &"Watch")
	_talk.talk(load(SCRIPT_PATH), MEETING)
	_talk.balloon.line_shown.connect(_on_line)


## The coat turned inside out, away from the stump: he laughs, and there is the path.
func turn_coat() -> void:
	if GameSession.story.leshy_path_open:
		return
	var from := _flat(_wren.global_position)
	if man.is_tree and _flat(man.position).distance_to(from) < LAUGHS_WITHIN:
		man.wake(&"Laugh")
	else:
		man.appear(_free_spot(from, _looks(), true), from, &"Laugh")
	man.gesture(&"Vanish")
	GameSession.story.leshy_offered = false
	_open_path()


## Wren writes him in the book, if they want to: nobody asks for it.
func write_page() -> void:
	GameSession.bestiary.catalogue(CREATURE)


## Which gestures go with a line of the script.
static func gestures_for(line: String) -> Array:
	for row in GESTURES:
		if line.begins_with(row[0]):
			return row[1]
	return []


func _build(arena: Dictionary) -> void:
	clues = LeshyClues.create(_world.height_at, center)
	add_child(clues)
	clues.follow_sun(_world.sun)
	stump = Node3D.new()
	stump.name = "Stump"
	stump.position = _ground(Vector2(arena["offering_stump"][0], arena["offering_stump"][1]))
	stump.rotation_degrees.y = STUMP_YAW
	add_child(stump)
	_bread = (load(BREAD) as PackedScene).instantiate() as Node3D
	_bread.position = BREAD_AT
	for node in _bread.find_children("*", "MeshInstance3D", true, false):
		LeshyClues.paint(node as MeshInstance3D)
	stump.add_child(_bread)
	man = (load(SCENE) as PackedScene).instantiate() as Leshy
	man.ground = _world.height_at
	add_child(man)
	man.struck.connect(offend)
	man.vanished.connect(_on_vanished)
	station = _add_station("UI.LESHY.STUMP", TALK_RADIUS, stump.position, meet)
	var coat: Vector2 = LeshyClues.CLUES[2]["at"]
	coat_station = _add_station("UI.LESHY.COAT", COAT_RADIUS, _ground(coat), turn_coat)
	page_station = _add_station("UI.LESHY.PAGE", TALK_RADIUS, stump.position, write_page)
	_turn_sound = AudioStreamPlayer.new()
	_turn_sound.bus = &"SFX"
	_turn_sound.stream = load(PATH_TURN) if ResourceLoader.exists(PATH_TURN) else null
	add_child(_turn_sound)
	_far_sound = AudioStreamPlayer3D.new()
	_far_sound.bus = &"SFX"
	_far_sound.unit_size = 14.0
	_far_sound.max_distance = 90.0
	add_child(_far_sound)
	for path in LAP_SOUNDS:
		if ResourceLoader.exists(path):
			_lap_sounds.append(load(path))
	_rng.seed = 52


func _add_station(text: String, reach: float, at: Vector3, action: Callable) -> Station:
	var made := Station.create(text, reach)
	made.position = at
	made.used.connect(func(_player: Node3D) -> void: action.call())
	add_child(made)
	return made


func _find_wren() -> void:
	if _wren == _world.player:
		return
	_wren = _world.player
	man.wren = _wren
	if _wren.has_signal(&"attack_started"):
		_wren.connect(&"attack_started", func(_attack: AttackData) -> void: _swing = TREE_HIT_AFTER)


## Where Wren is in the ring: free, lost, or walking out of it into the mist.
func _update_ring(delta: float, at: Vector2) -> void:
	var travelled := _last != Vector2.INF and at.distance_to(_last) > TRAVELLED
	_last = at
	var from_edge := radius - at.distance_to(center)
	if GameSession.story.leshy_path_open:
		lost = false
	elif travelled and lost:
		_let_go()
	elif not lost and from_edge > INSIDE:
		lost = true
	var thick := 0.0
	if lost:
		thick = smoothstep(MIST_DEPTH, 1.0, from_edge)
		if from_edge <= 0.0:
			_carry_back()
			thick = 1.0
	_mist.amount = maxf(thick, _mist.amount - delta / MIST_OPENS)


## Wren walks out where they walked in.
func _carry_back() -> void:
	laps += 1
	var goal := center
	var next := clues.pending()
	if next >= 0:
		goal = LeshyClues.CLUES[next]["at"]
	var ahead := (goal - start).normalized()
	_place_wren(_ground(start), Vector3(ahead.x, 0.0, ahead.y))
	_last = start
	_turn_sound.play()
	_sound_far_off(start + ahead * LAP_SOUND_FROM)
	# The mist is closed: nobody sees him go.
	man.leave()
	_away = 3.0
	carried_back.emit(laps)


func _sound_far_off(at: Vector2) -> void:
	if _lap_sounds.is_empty():
		return
	_far_sound.stream = _lap_sounds[(laps - 1) % _lap_sounds.size()]
	_far_sound.position = _ground(at) + Vector3.UP * 3.0
	var later := create_tween()
	later.tween_interval(LAP_SOUND_AFTER)
	later.tween_callback(_far_sound.play)


func _place_wren(at: Vector3, ahead: Vector3) -> void:
	_wren.global_position = at + Vector3.UP * 0.05
	_wren.reset_physics_interpolation()
	var traversal := _wren.get("traversal") as PlayerTraversal
	if traversal != null:
		traversal.forget_fall()
	var yaw := MovementMath.yaw_of(ahead)
	var visual := _wren.get("visual") as Node3D
	if visual != null:
		visual.rotation.y = yaw
	# They were walking, and go on walking: only the way changed.
	var speed: Vector3 = _wren.get("velocity") if _wren.get("velocity") != null else Vector3.ZERO
	_wren.set("velocity", ahead * Vector2(speed.x, speed.z).length())
	var rig := _wren.get("camera_rig") as PlayerCamera
	if rig != null:
		rig.yaw = yaw
		rig.snap()


func _let_go() -> void:
	lost = false
	_last = Vector2.INF
	wait = CLUE_EVERY if GameSession.story.leshy_clues == 0 else wait
	if man.here and not is_instance_valid(_balloon()):
		man.vanish()


func _next_clue() -> void:
	wait = CLUE_EVERY
	if GameSession.story.leshy_clues >= LeshyClues.CLUES.size():
		return
	GameSession.story.leshy_clues += 1
	clues.show_up_to(GameSession.story.leshy_clues)


## He comes and goes among the trunks, as one of them.
func _visit(delta: float) -> void:
	if man.here:
		_watch_wren(delta)
		return
	_away -= delta
	_try -= delta
	var at := _flat(man.position)
	var from := _flat(_wren.global_position)
	var home := _home(from)
	if man.is_tree:
		var stays := at.distance_to(home) < 0.1 if home != Vector2.INF else _in_reach(at, from)
		if not stays and _is_hidden(at):
			man.leave()
		elif home == Vector2.INF and _away <= 0.0 and at.distance_to(from) > NEVER_NEARER:
			_seen = _seen + delta if _sees_him() else 0.0
			if _seen >= TRUNK_TIME:
				_seen = 0.0
				_stays = STAYS
				man.wake()
	elif home != Vector2.INF:
		if _is_hidden(home):
			var toward := stump.position if home == _stump_side() else _ground(from)
			man.stand(home, _flat(toward))
	elif _away <= 1.0 and _try <= 0.0:
		_try = 1.0
		_plant()


## He is a man, and Wren may be looking.
func _watch_wren(delta: float) -> void:
	if man.is_leaving():
		return
	_stays -= delta
	var near := man.global_position.distance_to(_wren.global_position)
	if near < NEVER_NEARER or _stays <= 0.0:
		man.vanish()
		return
	_seen = _seen + delta if _sees_him() else 0.0
	if _seen < Leshy.WAKE_TIME + SEEN_TIME:
		return
	_seen = -INF
	BestiaryDiscovery.route_completed(
		GameSession.bestiary, clues._catalog, DiscoveryRoute.Kind.OBSERVE, SEEN_MAN
	)
	# Now that Wren looks: the wrong way, or a few steps behind the next trunk.
	if _pointing:
		man.gesture(&"Mislead")
	else:
		var side := man.global_basis.x * _rng.randf_range(3.0, 4.5) * signf(_rng.randf() - 0.5)
		var goal := _flat(man.global_position + side)
		if _has_room(goal):
			man.walk([goal] as Array[Vector2])


## Where he waits for Wren when they are near the stump or the coat, or INF.
func _home(from: Vector2) -> Vector2:
	if from.distance_to(_flat(stump.position)) < HOME_REACH:
		return _stump_side()
	var coat: Vector2 = LeshyClues.CLUES[2]["at"]
	if GameSession.story.leshy_clues > 2 and from.distance_to(coat) < COAT_REACH:
		if _coat_spot == Vector2.INF:
			# Wren will stand before the trunk, on the side of the stump: he is at their shoulder.
			var before := (_flat(stump.position) - coat).normalized() * COAT_RADIUS
			_coat_spot = _free_spot(coat + before, Vector3(before.x, 0.0, before.y))
		return _coat_spot
	return Vector2.INF


func _in_reach(at: Vector2, from: Vector2) -> bool:
	var far := at.distance_to(from)
	return far > NEVER_NEARER and far < APPEARS.y + 8.0


## Puts the next trunk where Wren cannot see it yet, but soon will.
func _plant() -> void:
	var from := _wren.global_position
	var looks := _looks()
	for i in TRIES:
		var most := AHEAD if i * 3 < TRIES * 2 else ASIDE
		var way := looks.rotated(Vector3.UP, _rng.randf_range(-most, most))
		var at := _flat(from + way * _rng.randf_range(APPEARS.x, APPEARS.y))
		if at.distance_to(center) > radius - 4.0 or not _has_room(at) or not _is_hidden(at):
			continue
		var next := clues.pending()
		var toward := _flat(from)
		_pointing = false
		if next >= 0:
			var yaw := lying_yaw(at, LeshyClues.CLUES[next]["at"])
			var to_wren := atan2(from.x - at.x, from.z - at.y)
			_pointing = absf(angle_difference(yaw, to_wren)) < TURNED
			if _pointing:
				toward = at + Vector2(sin(yaw), cos(yaw))
		man.stand(at, toward)
		_seen = 0.0
		return


## A place LAUGHS_FROM away from somebody at `from` who looks along `looks`, with no trunk in it or
## before it. `unseen`: only where Wren does not look, so that nothing springs up before them.
func _free_spot(from: Vector2, looks: Vector3, unseen := false) -> Vector2:
	var eyes := _ground(from) + Vector3.UP * 1.5
	for turn: float in LAUGHS_AT:
		var at := from + _flat(looks.rotated(Vector3.UP, turn)) * LAUGHS_FROM
		if unseen and not _is_hidden(at):
			continue
		if _has_room(at) and _is_clear(eyes, _ground(at) + Vector3.UP * (ROOM + 0.9)):
			return at
	return from - _flat(looks) * LAUGHS_FROM


## No trunk and no rock within ROOM, and ground on which his feet and roots do not hang in the air.
func _has_room(at: Vector2) -> bool:
	if not _is_level(at):
		return false
	var room := SphereShape3D.new()
	room.radius = ROOM
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = room
	query.collision_mask = StillmereWorld.LAYER_WORLD
	# Above the slope: only trunks and rocks reach this high.
	query.transform.origin = _ground(at) + Vector3.UP * (ROOM + 0.9)
	return _wren.get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty()


func _is_level(at: Vector2) -> bool:
	var low := INF
	var high := -INF
	for step in 8:
		var y := _ground(at + Vector2.from_angle(TAU * step / 8.0) * ROOTS).y
		low = minf(low, y)
		high = maxf(high, y)
	return high - low <= ROOTS_DROP


## True when a trunk can come or go at `at` and Wren would not notice.
func _is_hidden(at: Vector2) -> bool:
	if _mist.amount > 0.98:
		return true
	var foot := _ground(at)
	var camera := _wren.get_viewport().get_camera_3d()
	var eyes := _wren.global_position + Vector3.UP * 1.7
	if camera != null:
		eyes = camera.global_position
	if eyes.distance_to(foot) > MIST_HIDES:
		return true
	var side := (foot - eyes).cross(Vector3.UP).normalized()
	for point: Vector3 in TRUNK_POINTS:
		var spot := foot + side * point.x + Vector3.UP * point.y
		var framed := absf(_flat(spot - eyes).angle_to(_flat(_looks()))) < 1.0
		if camera != null:
			framed = camera.is_position_in_frustum(spot)
		if framed and _is_clear(eyes, spot):
			return false
	return true


func _stump_side() -> Vector2:
	return _flat(stump.to_global(Vector3(HIS_SIDE.x, 0.0, HIS_SIDE.y)))


static func _flat(at: Vector3) -> Vector2:
	return Vector2(at.x, at.z)


## How he must stand at `at` for his arm to point straight away from `clue`.
static func lying_yaw(at: Vector2, clue: Vector2) -> float:
	var away := at - clue
	return wrapf(atan2(away.x, away.y) - POINTS, -PI, PI)


func _sees_him() -> bool:
	var to := man.global_position - _wren.global_position
	if absf(Vector2(to.x, to.z).angle_to(Vector2(_looks().x, _looks().z))) > 0.6:
		return false
	return _is_clear(
		_wren.global_position + Vector3.UP * 1.5, man.global_position + Vector3.UP * 1.3
	)


func _is_clear(from: Vector3, to: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(from, to, StillmereWorld.LAYER_WORLD)
	return _wren.get_world_3d().direct_space_state.intersect_ray(ray).is_empty()


## A blade in the bark of a tree that stands: not of a stump, a boulder or one of his clues.
func _hits_living_tree() -> bool:
	if not _wren.has_method(&"facing"):
		return false
	var ahead: Vector3 = _wren.call(&"facing")
	var space := _wren.get_world_3d().direct_space_state
	for height: float in [1.1, TREE_TALL]:
		var from := _wren.global_position + Vector3.UP * height
		var ray := PhysicsRayQueryParameters3D.create(
			from, from + ahead * TREE_REACH, StillmereWorld.LAYER_WORLD
		)
		var hit := space.intersect_ray(ray)
		if hit.is_empty() or absf((hit["normal"] as Vector3).y) > 0.5:
			return false
		if (hit["collider"] as Node).is_in_group(&"leshy_clue_trunk"):
			return false
	return true


## The way the camera looks, flat.
func _looks() -> Vector3:
	var camera := _wren.get_viewport().get_camera_3d()
	var looks := -camera.global_basis.z if camera != null else Vector3.FORWARD
	looks.y = 0.0
	return looks.normalized() if looks.length() > 0.01 else Vector3.FORWARD


func _update_stations() -> void:
	var story := GameSession.story
	var talking := is_instance_valid(_balloon())
	var free := lost and not talking
	_open_station(station, free and knows(LINE_BREAD, GameSession.bestiary))
	var coat_out := story.leshy_clues > 2 and knows(LINE_COAT, GameSession.bestiary)
	_open_station(coat_station, free and coat_out)
	var unwritten := GameSession.bestiary.state_of(CREATURE) < Bestiary.State.CATALOGUED
	_open_station(page_station, story.leshy_path_open and unwritten and not talking)


## A station switched off takes no key press: hiding it would only hide the prompt.
static func _open_station(which: Station, open: bool) -> void:
	which.process_mode = PROCESS_MODE_INHERIT if open else PROCESS_MODE_DISABLED
	which.visible = open


func _on_line(_character: String) -> void:
	var line := _talk.balloon.line_key()
	if line.begins_with(BREAD_LINE):
		_bread.show()
	elif line.begins_with(CUTTERS_LINE):
		_bring_back_cutters(false)
	for clip: StringName in gestures_for(line):
		man.gesture(clip)
	if line.begins_with(LAUGH_LINE):
		man.gesture(&"Vanish")


func _on_talk_finished(cue: String) -> void:
	if cue == WIFE_TALK:
		BestiaryDiscovery.route_completed(
			GameSession.bestiary, clues._catalog, DiscoveryRoute.Kind.LISTEN, &"woodcutter_wife"
		)
	elif cue == MEETING:
		man.process_mode = PROCESS_MODE_INHERIT
		if _cutters != null:
			_cutters.process_mode = PROCESS_MODE_INHERIT
		if GameSession.story.leshy_offered:
			man.gesture(&"Bow")
			man.gesture(&"Vanish")
		_open_path()


func _open_path() -> void:
	GameSession.story.leshy_path_open = true
	GameSession.story.offer_catalogue(String(CREATURE))
	lost = false
	_quiet_wife()
	_turn_sound.play()
	path_opened.emit(GameSession.story.leshy_offered)


func _on_vanished() -> void:
	_away = _rng.randf_range(AWAY.x, AWAY.y)


## Her husband is back, or the path is: she has nothing left to ask.
func _quiet_wife() -> void:
	if _talk == null or _talk.station == null:
		return
	var open := not GameSession.story.leshy_path_open
	_open_station(_talk.station, open)


## The three woodcutters walk out from where he stood, or are already with the wife.
func _bring_back_cutters(at_home: bool) -> void:
	if _cutters != null:
		return
	_cutters = VillageLife.build(_world, PEOPLE_PATH, _world.height_at)
	if _cutters == null:
		return
	if at_home:
		for cutter in _cutters.routines:
			cutter.stand_at_step(1)
	else:
		_cutters.process_mode = PROCESS_MODE_ALWAYS


func _balloon() -> DialogueBalloon:
	return _talk.balloon if _talk != null else null


func _ground(at: Vector2) -> Vector3:
	return Vector3(at.x, _world.height_at(at.x, at.y), at.y)
