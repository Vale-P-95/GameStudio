## Uses Wren's equipped Technique Passage (design section 5).
##
## Costs Flow; with too little Flow the rest is paid with Ink (health).
## Bellow (hodag, Catalogued form): a roar that staggers what is near.
class_name PassageCaster
extends Node

signal cast(passage: PassageData)
signal cooldown_changed(left: float, total: float)

@export var flow: FlowComponent
@export var health: HealthComponent
@export var origin_node: Node3D
## Passage in the Technique slot. Set when one is granted.
@export var technique: PassageData

var _cooldown_left := 0.0


func _ready() -> void:
	Events.passage_granted.connect(_on_passage_granted)
	Events.game_loaded.connect(_equip_from_bestiary)
	_equip_from_bestiary()


func _physics_process(delta: float) -> void:
	if _cooldown_left > 0.0:
		_cooldown_left = maxf(_cooldown_left - delta, 0.0)
		cooldown_changed.emit(_cooldown_left, technique.cooldown if technique else 0.0)


func can_cast() -> bool:
	return technique != null and _cooldown_left <= 0.0 and not health.is_dead()


## Ink paid if the Passage were used now (0 when Flow covers it).
func ink_cost() -> float:
	if technique == null:
		return 0.0
	return maxf(technique.flow_cost - flow.current, 0.0)


## Uses the Technique. Returns false if it is missing or cooling down.
func try_cast() -> bool:
	if not can_cast():
		return false
	var from_ink := ink_cost()
	flow.spend(minf(flow.current, technique.flow_cost))
	if from_ink > 0.0:
		health.spend(from_ink)
	_cooldown_left = technique.cooldown
	_apply(technique)
	cast.emit(technique)
	return true


func _apply(passage: PassageData) -> void:
	match passage.id:
		&"bellow":
			_bellow(passage)
	Feedback.emit(Feedback.Tier.LARGE, origin_node.global_position, Feedback.INK, 0.0)


func _bellow(passage: PassageData) -> void:
	var origin := origin_node.global_position
	for node in get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Node3D
		if creature == null or creature.global_position.distance_to(origin) > passage.radius:
			continue
		var resolve: ResolveComponent = creature.get("resolve")
		if resolve != null:
			resolve.damage_posture(passage.poise_damage)


## Passages fill the Technique slot as they are granted. Slot choice comes
## with the Bestiary menu; for now the newest Technique is equipped.
func _on_passage_granted(passage_id: StringName) -> void:
	var passage := GameSession.data.get_passage(passage_id)
	if passage != null and passage.kind == PassageData.Kind.TECHNIQUE:
		technique = passage


func _equip_from_bestiary(_slot: int = 0) -> void:
	for passage_id in GameSession.bestiary.passages():
		_on_passage_granted(passage_id)
