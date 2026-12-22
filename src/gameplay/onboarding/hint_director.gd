## Decides when each onboarding hint appears and goes away
## (design/levels/stillmere/onboarding-15-minuti.md, section 5). It only
## watches the player, the creatures and Events; the lines and their saved
## state live in `HintBook` (GameSession.hints by default).
class_name HintDirector
extends Node

## Seconds standing still on the first path before "move" shows.
@export var idle_time: float = 10.0
@export var player: Player
## Seconds of walking before the sling is explained.
@export var sling_after: float = 20.0
## Injected in tests; GameSession.hints when left empty.
var book: HintBook

var _idle := 0.0
var _walked := 0.0
var _shown_for := 0.0
var _panel: BestiaryPanel


func _ready() -> void:
	if book == null:
		book = GameSession.hints
	Events.page_line_unlocked.connect(_on_page_line)
	Events.hit_landed.connect(_on_hit_landed)
	Events.creature_catalogued.connect(_on_catalogued)
	Events.creature_fled.connect(_on_creature_fled)
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature != null:
			creature.attack_started.connect(_on_creature_attack.bind(creature))


## Lets a level ask for a hint at a place (the first low obstacle: "jump").
func trigger(id: StringName) -> void:
	book.request(id)


func _physics_process(delta: float) -> void:
	if player == null:
		return
	_watch_moving(delta)
	_watch_extra_moves(delta)
	_watch_page()
	if player.velocity.y > 0.1 and not player.is_on_floor():
		book.complete(&"jump")
	if _creature_hunting_player():
		book.request(&"lock_on")
	if player.lock_on.is_locked():
		book.complete(&"lock_on")
	if player.state == Player.State.DODGE:
		book.complete(&"dodge")
	if player.formula_candidate() != null:
		book.request(&"formula")


func _watch_moving(delta: float) -> void:
	if book.was_shown(&"move") and book.current == null:
		return
	var flat := Vector2(player.velocity.x, player.velocity.z)
	if flat.length() > 0.5:
		_idle = 0.0
		book.complete(&"move")
		return
	_idle += delta
	if _idle >= idle_time:
		book.request(&"move")


## The moves nothing on screen explains: sling, its ammunition and the Passage.
func _watch_extra_moves(delta: float) -> void:
	if player.velocity.length() > 0.5:
		_walked += delta
	if _walked >= sling_after:
		book.request(&"sling")
	if player.is_aiming():
		book.complete(&"sling")
		book.request(&"sling_ammo")
		if Input.is_action_just_pressed("sling_ammo"):
			book.complete(&"sling_ammo")
	var caster := player.passage_caster
	if caster != null and caster.technique != null:
		book.request(&"passage")
		if Input.is_action_just_pressed("passage"):
			book.complete(&"passage")
	_expire(delta)


## A line with a time limit leaves, so it does not hold back the others.
func _expire(delta: float) -> void:
	var current := book.current
	if current == null or current.seconds <= 0.0:
		_shown_for = 0.0
		return
	_shown_for += delta
	if _shown_for >= current.seconds:
		_shown_for = 0.0
		book.complete(current.id)


func _watch_page() -> void:
	if _panel == null:
		var found := get_tree().root.find_children("*", "BestiaryPanel", true, false)
		if found.is_empty():
			return
		_panel = found[0]
	if _panel.is_open():
		book.complete(&"open_page")


func _creature_hunting_player() -> bool:
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature != null and creature.target() == player:
			return true
	return false


func _on_creature_fled(_creature_id: StringName) -> void:
	book.request(&"comfort")


func _on_catalogued(_creature_id: StringName) -> void:
	book.complete(&"formula")


func _on_page_line(_creature_id: StringName, _line_id: StringName) -> void:
	book.request(&"open_page")


func _on_creature_attack(_attack: AttackData, creature: Creature) -> void:
	if creature.target() == player:
		book.request(&"guard")


func _on_hit_landed(info: DamageInfo) -> void:
	if info.target != player:
		return
	if info.parried or info.blocked:
		book.complete(&"guard")
	if info.parried:
		book.request(&"dodge")
