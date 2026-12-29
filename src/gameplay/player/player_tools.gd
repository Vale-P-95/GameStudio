## Quick-tool use for Wren (piano del moveset, mosse 28-31; I-51): the
## committed gesture, then bait, smoke, an offering, a bandage, a remedy, a
## snare or a chewed plant.
##
## Split out of `Player`; it drives the player through `p`.
class_name PlayerTools
extends RefCounted

var p: Player
## Slot of the gesture in progress, -1 when none.
var slot := -1
## The plant Wren has chewed, if any.
var tonic := Tonic.new()
## Passive skills that tune the tools; null leaves them as they are.
var skills: SkillTree
## Ink still coming back, by tool id: x = seconds left, y = per second.
var _heals: Dictionary[StringName, Vector2] = {}


func _init(player: Player) -> void:
	p = player


## The tool of the gesture in progress, as Wren uses it (null when none).
func current() -> QuickToolData:
	var tool := p.belt.tool_at(slot)
	return SkillEffects.tune_tool(tool, skills) if tool != null and skills != null else tool


## Starts the gesture for `index` if it has a charge. Returns true if so.
func start(index: int) -> bool:
	if not p.belt.spend(index):
		return false
	slot = index
	p._set_state(Player.State.TOOL)
	return true


## Ink coming back from bandages and remedies, per physics tick.
func tick(delta: float) -> void:
	if tonic.tick(delta):
		_apply_tonic()
	for id: StringName in _heals.keys():
		var left := _heals[id]
		var step := minf(delta, left.x)
		p.health.heal(left.y * step)
		left.x -= step
		_heals[id] = left
		if left.x <= 0.0:
			_heals.erase(id)


## Chews a plant: its effect replaces the one before. False if it is no tonic.
func chew(plant: StringName) -> bool:
	if not tonic.take(plant):
		return false
	_apply_tonic()
	return true


## Stamina recovery is the one number held elsewhere; the rest is read live.
func _apply_tonic() -> void:
	p.stamina.regen_rate = p.stats.stamina_regen * tonic.factor("stamina_regen")


## True while a cure is still giving Ink back.
func is_healing() -> bool:
	return not _heals.is_empty()


## The committed tool gesture (I-51): slow walk, a dodge cancels it and
## refunds the charge, a hit interrupts it and the charge is lost.
func process(delta: float) -> void:
	var t := current()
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
			_start_heal(t, t.amount)
		QuickToolData.Kind.REMEDY:
			_start_heal(t, t.amount * p.health.max_health)
		QuickToolData.Kind.TONIC:
			chew(t.consumable_id)
		QuickToolData.Kind.SNARE:
			_place_in_world(Snare.create(t), t.throw_range)


## Spreads `ink` over the tool's heal time. A second bandage replaces the
## first; a remedy runs beside it.
func _start_heal(t: QuickToolData, ink: float) -> void:
	var seconds := maxf(t.heal_time, 0.01)
	_heals[t.id] = Vector2(seconds, ink / seconds)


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
			creature.accept_offering(t)
			Feedback.emit(Feedback.Tier.SMALL, creature.get_lock_on_point(), Feedback.GOLD, 0.0)
			return
