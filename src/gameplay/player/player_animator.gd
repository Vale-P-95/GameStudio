## Plays the body's clips from Wren's gameplay state (skill `godot-animation`).
##
## Builds an AnimationTree in code: a state machine whose "move" state is a
## 1D blend space over ground speed, plus one-shot states (jump, land, roll,
## attack, hit, guard, formula, death). One-shot clips are stretched to the
## gameplay timing (attack total, dodge time) so the pose never runs late.
## The player never waits on an animation: gameplay owns timing, this only
## shows it.
class_name PlayerAnimator
extends Node

## Clip used by each state. Names are the clips of Wren's body (retargeted
## from the UAL mannequin, same names).
const CLIPS := {
	&"jump": &"Jump_Start",
	&"fall": &"Jump",
	&"land": &"Jump_Land",
	&"roll": &"Roll",
	&"attack": &"Sword_Attack",
	&"hit": &"Hit_Chest",
	&"guard": &"Sword_Idle",
	&"formula": &"Interact",
	&"death": &"Death01",
	&"skid": &"Jump_Land",
	# Traversal stand-ins until Wren has her own clips (PR B del moveset).
	&"vault": &"Jump_Start",
	&"ledge": &"PickUp_Table",
	&"slide": &"Crouch_Fwd",
	&"climb": &"Push",
	# Pole moveset (PR C): thrusts, spins and overhead slams, Wren's own clips.
	&"thrust": &"Pole_Thrust",
	&"spin": &"Pole_Spin",
	&"slam": &"Pole_Slam",
	# Sling (PR E): aim pose and the throw.
	&"aim": &"Sling_Aim",
	&"throw": &"Sling_Throw",
	# Base attack of each family without its own moveset yet ("<family>_attack").
	&"blade_attack": &"Blade_Attack",
	&"twin_attack": &"Twin_Attack",
	&"maul_attack": &"Maul_Attack",
	&"flail_attack": &"Flail_Attack",
	&"hook_attack": &"Hook_Attack",
	&"crossbow_attack": &"Crossbow_Shoot",
	# Quick-tool gesture stand-in (PR F).
	&"use": &"Interact",
	&"bow": &"Crouch_Idle",
}
## Directional side steps (piano animazioni e controlli, PR 4). Added to the
## tree only when Wren's .glb has the clip; until then the step shows a quick
## low dip instead of a roll squeezed into a quarter second.
const STEP_CLIPS := {
	&"step_fwd": &"Dodge_Fwd",
	&"step_back": &"Dodge_Back",
	&"step_left": &"Dodge_Left",
	&"step_right": &"Dodge_Right",
}
## Shown for a side step without its own clip.
const STEP_FALLBACK := &"skid"
## Clips that loop while their state lasts.
const LOOPING := [&"Sword_Idle", &"Crouch_Fwd", &"Push", &"Sling_Aim"]
## Grip idle of each weapon family: shown standing still and on guard.
const FAMILY_IDLES := {
	&"pole": &"Pole_Idle",
	&"blade": &"Blade_Idle",
	&"twin": &"Twin_Idle",
	&"maul": &"Maul_Idle",
	&"flail": &"Flail_Idle",
	&"hook": &"Hook_Idle",
	&"sling": &"Sling_Idle",
	&"crossbow": &"Crossbow_Idle",
}
## Blend points of the "move" state: clip -> ground speed in m/s. The three
## gaits match the player's speeds: slow walk (C), normal pace, sprint.
const MOVE_POINTS := {&"Idle": 0.0, &"Walk": 1.8, &"Jog_Fwd": 4.5, &"Sprint": 7.5}
## The .glb names these clips Walk_Loop, Jog_Fwd_Loop and Sprint_Loop: Godot
## strips the _Loop suffix on import and loops them. New cycles from the Wren
## session replace them under the same names (piano animazioni, PR 3).
## Seconds each one-shot lasts when not tied to a gameplay timer.
const DEFAULT_TIMES := {&"jump": 0.25, &"land": 0.3, &"skid": 0.2, &"hit": 0.33}
const XFADE := 0.1
## Gameplay states that map to one animation state whatever the ground.
const STATE_CLIPS := {
	Player.State.DODGE: &"roll",
	Player.State.ATTACK: &"attack",
	Player.State.BLOCK: &"guard",
	Player.State.HURT: &"hit",
	Player.State.DEAD: &"death",
	Player.State.FORMULA: &"formula",
	Player.State.SKID: &"skid",
	Player.State.VAULT: &"vault",
	Player.State.LEDGE: &"ledge",
	Player.State.SLIDE: &"slide",
	Player.State.CLIMB: &"climb",
	Player.State.ROLL: &"roll",
	Player.State.LAND_HARD: &"land",
	Player.State.AIM: &"aim",
	Player.State.TOOL: &"use",
	Player.State.BOW: &"bow",
}

@export var player: Player
@export var animation_player: AnimationPlayer

var tree: AnimationTree
var current: StringName = &""
var _playback: AnimationNodeStateMachinePlayback
var _machine: AnimationNodeStateMachine
var _was_on_floor := true
var _idle_node: AnimationNodeAnimation
var _guard_node: AnimationNodeAnimation


func _ready() -> void:
	if player == null or animation_player == null:
		return
	_build_tree()
	player.state_changed.connect(_on_state_changed)
	player.landed.connect(_on_landed)
	player.attack_started.connect(_on_attack_started)
	player.stone_thrown.connect(func(_stone: SlingStone) -> void: play_one_shot(&"throw", 0.3))
	player.weapon_changed.connect(_on_weapon_changed)
	_on_weapon_changed(player.current_weapon())


func _physics_process(_delta: float) -> void:
	if tree == null:
		return
	var flat := Vector3(player.velocity.x, 0.0, player.velocity.z)
	tree.set(&"parameters/move/blend_position", flat.length())
	var wanted := pick(player.state, player.is_on_floor(), player.velocity.y)
	# One-shots that end on their own (land, skid) return to "move" by timer.
	if current in [&"land", &"skid"] and wanted == &"move":
		return
	if wanted != current and wanted in [&"move", &"fall", &"guard"]:
		_go(wanted)
	_was_on_floor = player.is_on_floor()


## The animation state for a gameplay state. Pure, so tests can check it.
static func pick(state: Player.State, on_floor: bool, vertical_speed: float) -> StringName:
	if STATE_CLIPS.has(state):
		return STATE_CLIPS[state]
	if on_floor:
		return &"move"
	return &"jump" if vertical_speed > 0.5 else &"fall"


## Restarts state `id`, stretched to `seconds` when given (> 0).
func play_one_shot(id: StringName, seconds: float = -1.0) -> void:
	if tree == null:
		return
	var node := _machine.get_node(id) as AnimationNodeAnimation
	var length := seconds if seconds > 0.0 else float(DEFAULT_TIMES.get(id, 0.0))
	if node != null and length > 0.0:
		node.use_custom_timeline = true
		node.timeline_length = length
		node.stretch_time_scale = true
	_playback.start(id, true)
	current = id
	if id in [&"land", &"skid"]:
		get_tree().create_timer(length).timeout.connect(_end_one_shot.bind(id))


func _go(id: StringName) -> void:
	_playback.travel(id)
	current = id


func _end_one_shot(id: StringName) -> void:
	if current == id:
		_go(pick(player.state, player.is_on_floor(), player.velocity.y))


func _on_state_changed(state: Player.State) -> void:
	match state:
		Player.State.DODGE:
			var id := &"roll"
			if player.dodge_is_step():
				id = step_state(player.dodge_local_direction(), _machine.has_node)
			play_one_shot(id, player.dodge_duration())
		Player.State.HURT:
			play_one_shot(&"hit", player.stats.hurt_time)
		Player.State.DEAD:
			play_one_shot(&"death", 2.0)
		Player.State.FORMULA:
			play_one_shot(&"formula", player.stats.formula_time)
		Player.State.SKID:
			play_one_shot(&"skid", player.stats.skid_time)
		Player.State.BLOCK:
			_go(&"guard")
		Player.State.VAULT:
			play_one_shot(&"vault", player.stats.vault_time)
		Player.State.LEDGE:
			play_one_shot(&"ledge", player.stats.ledge_time)
		Player.State.SLIDE:
			_go(&"slide")
		Player.State.CLIMB:
			_go(&"climb")
		Player.State.ROLL:
			play_one_shot(&"roll", player.stats.roll_time)
		Player.State.LAND_HARD:
			play_one_shot(&"land", player.stats.hard_landing_time)
		Player.State.AIM:
			_go(&"aim")
		Player.State.BOW:
			play_one_shot(&"bow", player.stats.bow_time)
		Player.State.TOOL:
			var used := player.belt.tool_at(player.tools.slot)
			play_one_shot(&"use", used.gesture_time if used != null else 1.0)
		Player.State.MOVE:
			if player.is_on_floor():
				_go(&"move")
			elif player.velocity.y > 0.5:
				play_one_shot(&"jump")


func _on_landed(fall_speed: float) -> void:
	if player.state == Player.State.MOVE and fall_speed >= player.stats.heavy_landing_speed:
		play_one_shot(&"land")


func _on_attack_started(attack: AttackData) -> void:
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	play_one_shot(attack_state(attack.anim, family), attack.total_time())


## The one-shot state for an attack: its own `anim` when known (other than the
## default "attack"), else the family's base attack, else the generic swing.
## Pure, so tests can check it.
static func attack_state(anim: StringName, family: StringName) -> StringName:
	if anim != &"attack" and CLIPS.has(anim):
		return anim
	var family_attack := StringName("%s_attack" % family)
	return family_attack if CLIPS.has(family_attack) else &"attack"


## The animation state for a side step toward `local` (x right, y forward):
## its directional clip when the tree has it, else the low-dip fallback.
static func step_state(local: Vector2, has_state: Callable) -> StringName:
	var id := &"step_fwd"
	if absf(local.x) > absf(local.y):
		id = &"step_right" if local.x > 0.0 else &"step_left"
	elif local.y < 0.0:
		id = &"step_back"
	return id if has_state.call(id) else STEP_FALLBACK


## The grip idle clip for a weapon family, or `fallback` for none.
static func idle_clip(family: StringName, fallback: StringName) -> StringName:
	return FAMILY_IDLES.get(family, fallback)


## Swaps the standing and guard clips to the new weapon's grip.
func _on_weapon_changed(weapon: Weapon) -> void:
	if tree == null:
		return
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var idle := idle_clip(family, &"Idle")
	if not animation_player.has_animation(idle):
		idle = &"Idle"
	_idle_node.animation = idle
	_guard_node.animation = idle if idle != &"Idle" else CLIPS[&"guard"]


func _build_tree() -> void:
	for clip: StringName in LOOPING:
		var anim := animation_player.get_animation(clip)
		if anim != null:
			anim.loop_mode = Animation.LOOP_LINEAR
	_machine = AnimationNodeStateMachine.new()
	var move := AnimationNodeBlendSpace1D.new()
	move.min_space = 0.0
	move.max_space = 8.0
	# Keeps the gait cycles in step while blending, so the feet do not stutter
	# when Wren speeds up from walk to jog to sprint.
	move.sync = true
	for clip: StringName in MOVE_POINTS:
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		move.add_blend_point(anim, MOVE_POINTS[clip])
		if MOVE_POINTS[clip] == 0.0:
			_idle_node = anim
	_machine.add_node(&"move", move)
	for id: StringName in CLIPS:
		var anim := AnimationNodeAnimation.new()
		anim.animation = CLIPS[id]
		_machine.add_node(id, anim)
		if id == &"guard":
			_guard_node = anim
	var ids: Array[StringName] = [&"move"]
	ids.append_array(CLIPS.keys())
	for id: StringName in STEP_CLIPS:
		if animation_player.has_animation(STEP_CLIPS[id]):
			var step := AnimationNodeAnimation.new()
			step.animation = STEP_CLIPS[id]
			_machine.add_node(id, step)
			ids.append(id)
	for from in ids:
		for to in ids:
			if from != to:
				var t := AnimationNodeStateMachineTransition.new()
				t.xfade_time = XFADE
				_machine.add_transition(from, to, t)
	tree = AnimationTree.new()
	tree.name = "AnimationTree"
	tree.tree_root = _machine
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	animation_player.get_parent().add_child(tree)
	tree.anim_player = tree.get_path_to(animation_player)
	tree.active = true
	_playback = tree.get(&"parameters/playback")
	_playback.start(&"move")
	current = &"move"
