## The kappa of the ford (design/mechanics/incontri-e-bestiario.md, section 3):
## a pact, not a hunt. It waits in a wrestler's challenge pose; a bow from
## the right distance, face to face, empties its dish and ends the encounter.
## Stepping too close or striking it starts the wrestle.
class_name Kappa
extends Creature

## Emitted when the kappa bows back (the `kappa_bowed` fact).
signal bowed_back
## Emitted when Wren strikes it after it bowed (the `kappa_offended` fact).
signal offended
## A heavy blow spilled the dish while it staggered.
signal dish_tipped

## Closer than this the wrestle starts.
@export var wrestle_range: float = 2.5
## The bow counts from this far...
@export var bow_min_range: float = 3.0
## ...up to this far.
@export var bow_max_range: float = 6.0
## Half-angle in degrees for "face to face".
@export var bow_facing_degrees: float = 45.0
## A bow does nothing this long after Wren last struck the kappa.
@export var bow_grudge_time: float = 30.0
## Share of max Resolve restored when struck after the bow.
@export var offense_share: float = 0.5
## Share of max Resolve lost when a heavy blow tips the dish while it staggers.
@export var dish_share: float = 0.25

## True once the wrestle has started.
var wrestling := false
## True once the kappa bowed back.
var has_bowed := false
var _since_struck := INF
var _grudge_left := 0.0
var _dish_tipped_this_stun := false


func _ready() -> void:
	super._ready()
	resolve.damaged.connect(_on_struck)
	var hurtbox := get_node_or_null("Visual/Hurtbox") as Hurtbox
	if hurtbox != null:
		hurtbox.hit_refused.connect(_on_struck)
	resolve.stun_ended.connect(func() -> void: _dish_tipped_this_stun = false)
	bt_player.set_active(false)
	for node in get_tree().get_nodes_in_group(&"player"):
		if node.has_signal(&"bowed"):
			node.bowed.connect(_on_player_bowed.bind(node))


func _physics_process(delta: float) -> void:
	_since_struck += delta
	_grudge_left = maxf(_grudge_left - delta, 0.0)
	if not wrestling and not has_bowed:
		for node in get_tree().get_nodes_in_group(&"player"):
			if distance_to(node as Node3D) < wrestle_range:
				start_wrestle(node as Node3D)
	super._physics_process(delta)


## The challenge pose: waiting, unhit, and the bow can still work.
func is_challenging() -> bool:
	return not wrestling and not has_bowed and not resolve.has_yielded()


## Starts the wrestle against `foe`.
func start_wrestle(foe: Node3D) -> void:
	if wrestling:
		return
	wrestling = true
	bt_player.set_active(true)
	bt_player.blackboard.set_var(&"target", foe)


## The cucumber counts only while the kappa still waits to wrestle.
func accept_offering(offering: QuickToolData) -> bool:
	if wrestling:
		return false
	return super.accept_offering(offering)


## True if a bow by `bower` now would make the kappa bow back.
func would_bow_back(bower: Node3D) -> bool:
	if not is_challenging() or _grudge_left > 0.0 or _since_struck < bow_grudge_time:
		return false
	var d := distance_to(bower)
	if d < bow_min_range or d > bow_max_range:
		return false
	var to_bower := bower.global_position - global_position
	to_bower.y = 0.0
	var mine := rad_to_deg(facing().angle_to(to_bower.normalized()))
	var theirs := 0.0
	if bower.has_method(&"facing"):
		var bower_facing: Vector3 = bower.call(&"facing")
		theirs = rad_to_deg(bower_facing.angle_to(-to_bower.normalized()))
	return mine <= bow_facing_degrees and theirs <= bow_facing_degrees


func _on_player_bowed(bower: Node3D) -> void:
	if not would_bow_back(bower):
		return
	has_bowed = true
	resolve.apply_tale_action(resolve.max_resolve)
	bowed_back.emit()


func _on_struck(info: DamageInfo) -> void:
	if info.attacker == null or not info.attacker.is_in_group(&"player"):
		return
	_since_struck = 0.0
	if has_bowed and resolve.has_yielded():
		has_bowed = false
		_grudge_left = bow_grudge_time
		resolve.apply_offense(resolve.max_resolve * offense_share)
		visual.position.y = 0.0
		offended.emit()
		start_wrestle(info.attacker as Node3D)
		return
	if info.heavy and resolve.is_stunned() and not _dish_tipped_this_stun:
		_dish_tipped_this_stun = true
		dish_tipped.emit()
		resolve.apply_tale_action(resolve.max_resolve * dish_share)
	start_wrestle(info.attacker as Node3D)
