## The first scenes of Stillmere (vertical slice script, 1.1 to 1.4), tied to
## their places: the landing, the three traces of the hodag and the binding.
## Pim waits at the next trace and runs on to the one after.
##
## Scene 1.3 (the first wound, black blood) is left out: it depends on a part of
## the plot that is not decided yet.
##
## Child of a StillmereWorld, beside its NpcTalk.
class_name OpeningScenes
extends Node

const CREATURE := &"hodag"
## Layout point where the landing scene plays.
const LANDING_POI := "S04a"
## The traces, in the order of the walk: scene, page line, where Pim waits (x, z).
const TRACES: Array[Array] = [
	["s1_tracks_found", &"tracks", Vector2(-380.0, -108.5)],
	["s1_smell_found", &"smell", Vector2(-403.0, -146.0)],
	["s1_bellow_heard", &"bellow", Vector2(-358.5, -166.0)],
]
## Where Pim watches the fight from, at the edge of the clearing.
const EDGE := Vector2(-392.0, -170.0)
## The page stop on the road, where the page is first opened (onboarding, 1:30).
const PAGE_STOP := "S03b"
const PAGE_STOP_RADIUS := 8.0
## Ground speed of Pim's jog at normal playback, and how much faster he runs.
const JOG_SPEED := 1.07
const JOG_RATE := 2.0
## Pim only jumps to a new place when Wren is farther than this from both ends.
const UNSEEN := 45.0
## The hodag's cry, heard from the clearing at the third trace.
const BELLOW := "res://audio/sfx/sfx_hodag_bellow_01.wav"
const CLEARING := Vector2(-425.0, -178.0)
## Seconds the binding waits, so that the page is written on screen first.
const BINDING_DELAY := 2.5

var _world: StillmereWorld
var _talk: NpcTalk
var _queue: Array[String] = []
var _target := Vector2.ZERO
var _has_target := false
var _running := false
var _page_hinted := false


func _ready() -> void:
	_world = get_parent() as StillmereWorld
	if _world == null:
		return
	if not _world.is_node_ready():
		await _world.ready
	if _world.layout == null:
		return
	_talk = _world.get_node_or_null("NpcTalk") as NpcTalk
	if _talk == null:
		return
	_world.scene_triggered.connect(_on_scene)
	_talk.talk_finished.connect(_on_talk_finished)
	Events.creature_catalogued.connect(_on_catalogued)
	_forget_the_caught()
	if GameSession.story.landing_seen:
		_point_pim()


func _process(delta: float) -> void:
	if _talk == null:
		return
	if not _queue.is_empty() and not is_instance_valid(_talk.balloon):
		_talk.talk(null, _queue.pop_front())
	_hint_the_page()
	_move_pim(delta)


## The scene triggers of the world, by dialogue title.
func _on_scene(scene_id: String) -> void:
	if scene_id == "s1_landing":
		if not GameSession.story.landing_seen:
			_queue.append(scene_id)
		return
	for trace: Array in TRACES:
		if trace[0] != scene_id:
			continue
		if GameSession.bestiary.state_of(CREATURE) >= Bestiary.State.CATALOGUED:
			return
		# A line already found in the fight needs no scene.
		if GameSession.bestiary.add_line(CREATURE, trace[1]):
			if trace[1] == &"bellow":
				_bellow()
			_queue.append(scene_id)


func _on_talk_finished(cue: String) -> void:
	if cue == "s1_landing":
		GameSession.story.landing_seen = true
	if cue == "s1_binding":
		GameSession.story.binding_seen = true
		_save()
		return
	_point_pim()


func _on_catalogued(creature_id: StringName) -> void:
	if creature_id != CREATURE or GameSession.story.binding_seen:
		return
	await get_tree().create_timer(BINDING_DELAY, false).timeout
	_queue.append("s1_binding")


func _bellow() -> void:
	var cry := AudioStreamPlayer3D.new()
	cry.stream = load(BELLOW)
	cry.unit_size = 30.0
	cry.process_mode = Node.PROCESS_MODE_ALWAYS
	cry.finished.connect(cry.queue_free)
	cry.position = Vector3(CLEARING.x, _world.height_at(CLEARING.x, CLEARING.y) + 2.0, CLEARING.y)
	add_child(cry)
	cry.play()


## Sends Pim to the next trace still missing, then to the edge of the clearing.
func _point_pim() -> void:
	_target = EDGE
	for trace: Array in TRACES:
		if not GameSession.bestiary.has_line(CREATURE, trace[1]):
			_target = trace[2]
			break
	_has_target = true


func _move_pim(delta: float) -> void:
	var pim: Villager = _talk.people.get("Pim")
	if pim == null or not _has_target or _world.player == null:
		return
	var here := Vector2(pim.position.x, pim.position.z)
	var wren := Vector2(_world.player.global_position.x, _world.player.global_position.z)
	var left := _target - here
	if left.length() < 0.2:
		_arrive(pim, wren)
		return
	if left.length() > 60.0:
		# A long way round the water: he goes unseen and is found waiting there.
		if wren.distance_to(here) > UNSEEN and wren.distance_to(_target) > UNSEEN:
			_place(pim, _target)
		return
	if not _running:
		_running = true
		pim.play(&"Jog_Fwd", JOG_RATE)
	var step := left.normalized() * minf(left.length(), JOG_SPEED * JOG_RATE * delta)
	_place(pim, here + step)
	pim.rotation.y = lerp_angle(pim.rotation.y, atan2(left.x, left.y), minf(1.0, delta * 8.0))


## Stops and turns to Wren.
func _arrive(pim: Villager, wren: Vector2) -> void:
	_has_target = false
	_running = false
	var toward := wren - Vector2(pim.position.x, pim.position.z)
	var turn := create_tween()
	var facing := atan2(toward.x, toward.y)
	turn.tween_property(
		pim, "rotation:y", pim.rotation.y + angle_difference(pim.rotation.y, facing), 0.3
	)
	pim.play(&"Idle")


func _place(pim: Villager, at: Vector2) -> void:
	var floor_y := maxf(_world.height_at(at.x, at.y), _world.layout.water_level())
	pim.position = Vector3(at.x, floor_y, at.y)


## The road stop: the hodag's page opens with one line, "Savage".
func _hint_the_page() -> void:
	if _page_hinted or _world.player == null:
		return
	var stop := _world.layout.poi_position(PAGE_STOP)
	if _world.player.global_position.distance_to(stop) > PAGE_STOP_RADIUS:
		return
	_page_hinted = true
	GameSession.bestiary.sight(CREATURE)
	var hints := _world.get_node_or_null("HintDirector") as HintDirector
	if hints != null:
		hints.trigger(&"open_page")


## A continued game: the hodag already on its page does not stand in the wood again.
func _forget_the_caught() -> void:
	for node in get_tree().get_nodes_in_group("creature_spawn"):
		var id := StringName(node.get_meta("creature_id", ""))
		if id != &"" and GameSession.bestiary.state_of(id) >= Bestiary.State.CATALOGUED:
			node.queue_free()


func _save() -> void:
	if _world.player == null:
		return
	GameSession.journey.note(_world.scene_file_path, _world.player.global_position)
	GameSession.save_game()
