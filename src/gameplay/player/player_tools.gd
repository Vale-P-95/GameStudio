## Quick-tool use for Wren (piano del moveset, mosse 28-31; I-51): the
## committed gesture, then bait, smoke, an offering or a bandage.
##
## Split out of `Player`; it drives the player through `p`.
class_name PlayerTools
extends RefCounted

var p: Player
## Slot of the gesture in progress, -1 when none.
var slot := -1
var _heal_left := 0.0
var _heal_rate := 0.0


func _init(player: Player) -> void:
	p = player


## Starts the gesture for `index` if it has a charge. Returns true if so.
func start(index: int) -> bool:
	if not p.belt.spend(index):
		return false
	slot = index
	p._set_state(Player.State.TOOL)
	return true


## Ink coming back from a bandage, per physics tick.
func tick(delta: float) -> void:
	if _heal_left > 0.0:
		var step := minf(delta, _heal_left)
		_heal_left -= step
		p.health.heal(_heal_rate * step)


## True while a bandage is still giving Ink back.
func is_healing() -> bool:
	return _heal_left > 0.0


## The committed tool gesture (I-51): slow walk, a dodge cancels it and
## refunds the charge, a hit interrupts it and the charge is lost.
func process(delta: float) -> void:
	var t := p.belt.tool_at(slot)
	var dir := MovementMath.camera_relative(p.input.move, p.camera_yaw)
	p.velocity = MovementMath.approach(
		p.velocity, dir * p.stats.walk_speed * t.gesture_walk, p.stats.acceleration, delta
	)
	p._update_facing(dir, false, delta, 0.5)
	if p.input.dodge_pressed and p._dodge_cooldown_left <= 0.0:
		p.belt.refund(slot)
		p._try_dodge(dir)
		if p.state == Player.State.TOOL:
			p.belt.spend(slot)
		return
	if p._state_time >= t.gesture_time:
		_apply_tool(t)
		p.tool_used.emit(slot, t)
		p._set_state(Player.State.MOVE)


func _apply_tool(t: QuickToolData) -> void:
	match t.kind:
		QuickToolData.Kind.BAIT:
			_place_in_world(Bait.create(t), t.throw_range)
		QuickToolData.Kind.SMOKE:
			_place_in_world(SmokeCloud.create(t), t.throw_range)
		QuickToolData.Kind.OFFERING:
			_offer(t)
		QuickToolData.Kind.BANDAGE:
			_heal_left = t.heal_time
			_heal_rate = t.amount / maxf(t.heal_time, 0.01)


## Lands a thrown tool ahead of Wren, or at a closer locked target.
func _place_in_world(node: Node3D, max_range: float) -> void:
	var ahead := p.facing()
	var distance := max_range
	if p.lock_on.is_locked():
		var to := p.lock_on.target_point() - p.global_position
		to.y = 0.0
		distance = minf(distance, to.length())
		ahead = to.normalized()
	var spot := p.global_position + ahead * distance
	spot.y = p.traversal.ground_height(spot, p.global_position.y + 2.0, p.global_position.y)
	p.get_parent().add_child(node)
	node.global_position = spot
	Feedback.emit(Feedback.Tier.SMALL, spot, Feedback.DUST, 0.0)


## Hands an offering to the nearest creature that accepts it (the kappa's
## cucumber lowers its Resolve, a tale action). Others ignore it.
func _offer(t: QuickToolData) -> void:
	for node in p.get_tree().get_nodes_in_group(LockOn.GROUP):
		var creature := node as Creature
		if creature == null or creature.data == null or not t.accepted_by.has(creature.data.id):
			continue
		if creature.global_position.distance_to(p.global_position) <= t.offer_range:
			creature.resolve.apply_tale_action(t.amount)
			Feedback.emit(Feedback.Tier.SMALL, creature.get_lock_on_point(), Feedback.GOLD, 0.0)
			return
