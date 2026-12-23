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
	# The raise into guard, then held: fists and blade up in front.
	&"guard": &"Punch_Enter",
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
	&"blade_attack": &"combat/Blade_Cut1",
	# Serpent blade and reed sickle: backhand, two-step cleave and full turn.
	&"blade_backhand": &"combat/Blade_Cut2",
	&"blade_cleave": &"combat/Blade_Cut3",
	&"blade_spin": &"Blade_Spin",
	&"twin_attack": &"Twin_Attack",
	&"maul_attack": &"Maul_Attack",
	&"flail_attack": &"Flail_Attack",
	&"hook_attack": &"Hook_Attack",
	&"crossbow_attack": &"Crossbow_Shoot",
	# Quick-tool gesture stand-in (PR F).
	&"use": &"Interact",
	# Gathering: down on one knee, then up. Lifting from a table: a reach.
	&"pickup": &"Fixing_Kneeling",
	&"reach": &"Interact",
	&"bow": &"Crouch_Idle",
	# Archery (the &"bow" above is the bow of greeting).
	&"archer_aim": &"combat/Bow_100",
	&"archer_release": &"combat/Bow_Release",
}
## The poses of the draw: clip -> how far the string is pulled. The aim blends
## between them with PlayerShooter.draw_amount(), so the hand stays on it.
const DRAW_POINTS := {
	&"combat/Bow_00": 0.0,
	&"combat/Bow_25": 0.25,
	&"combat/Bow_50": 0.5,
	&"combat/Bow_75": 0.75,
	&"combat/Bow_100": 1.0,
}
## Bones an archer on the move takes from the walk.
## Share of the right arm held still in the gaits while a long haft is in hand:
## a free swing makes the pole whip across the legs.
const CARRY_STILL := {&"pole": 0.6}
const LEG_BONES: Array[String] = ["thigh", "shin", "foot", "toe"]
## Seconds of Bow_Release after an arrow leaves.
## The archery poses sink the hips into the stance; walking legs need them back
## up by this much, or the feet go under the ground.
const AIM_WALK_LIFT := 0.1
## Seconds the right hand takes to reach the string as Wren takes aim.
const STRING_GRAB := 0.14
const RELEASE_TIME := 0.5
## Directional side steps (piano animazioni e controlli, PR 4). Added to the
## tree only when Wren's .glb has the clip; until then the step shows a quick
## low dip instead of a roll squeezed into a quarter second.
const STEP_CLIPS := {
	&"step_fwd": &"Dodge_Fwd",
	&"step_back": &"Dodge_Back",
	&"step_left": &"Dodge_Left",
	&"step_right": &"Dodge_Right",
}
## Clips from the Wren session that replace a stand-in when the .glb has them:
## state -> clip. The sprint brake replaces the landing used for the skid.
const UPGRADES := {
	&"skid": &"combat/Move_Stop",
	# Motion capture (design/art/wren-animazioni.md): tumble and jump.
	&"roll": &"combat/Move_Roll",
	&"jump": &"combat/Move_Jump_Start",
	&"fall": &"combat/Move_Jump",
	&"land": &"combat/Move_Land",
	# Third wave (design/art/wren-animazioni.md): traversal and interactions.
	&"vault": &"Vault",
	&"ledge": &"Ledge_Climb",
	&"slide": &"Slide",
	&"climb": &"Climb",
	&"bow": &"Bow",
	&"use": &"Use_Tool",
	&"hit": &"Hit_Front",
	&"death": &"Knock_Down",
}
## Combat clips authored for Wren apart from the body's file
## (assets/art/3d/characters/wren/scripts/wren_blade_combat.py): the armature
## and its animations only, added to the AnimationPlayer as "combat/<clip>".
const COMBAT_PACK := preload("res://assets/art/3d/characters/wren/char_wren_blade_combat.glb")
const COMBAT_LIBRARY := &"combat"
## Clips a family swaps in for the body's while its weapon is in hand, when the
## combat pack has them: family -> state -> clip.
const FAMILY_CLIPS := {
	&"pole":
	{
		&"thrust": &"combat/Pole_Thrust",
		&"spin": &"combat/Pole_Spin",
		&"slam": &"combat/Pole_Slam",
		&"guard": &"combat/Pole_Guard",
		&"hit": &"combat/Pole_Hit",
		&"step_left": &"combat/Pole_Dodge_Left",
		&"step_right": &"combat/Pole_Dodge_Right",
		&"step_back": &"combat/Pole_Dodge_Back",
	},
}
## Relaxed stance with a long weapon, in place of the family's grip idle.
const ARMED_STAND := &"combat/Stand_Armed"
const ARMED_STAND_FAMILIES: Array[StringName] = [&"pole", &"maul", &"flail", &"hook"]
## Take-off, flight and landing on the run: state -> clip.
const RUN_JUMP_CLIPS := {
	&"jump": &"combat/Move_Jump_Run_Start",
	&"fall": &"combat/Move_Jump_Run",
	&"land": &"combat/Move_Land_Run",
}
## Ground speed (m/s) from which a jump is a running one.
const RUN_JUMP_SPEED := 3.0
## The take-off lasts until the apex, within these seconds.
const RISE_TIME_MIN := 0.2
const RISE_TIME_MAX := 0.55
## Fall speed (m/s) from which the knees give on touchdown.
const DIP_MIN_SPEED := 2.0
## Off the floor for less than this and not falling fast (steps going down) is
## still walking: no flight pose.
const AIR_GRACE := 0.12
const AIR_GRACE_SPEED := 3.5
## Gameplay states in which the feet are put on the ground.
const PLANTED_STATES: Array[Player.State] = [
	Player.State.MOVE, Player.State.BLOCK, Player.State.AIM, Player.State.HURT,
	Player.State.FORMULA, Player.State.BOW, Player.State.TOOL, Player.State.SKID,
	Player.State.LAND_HARD,
]
## Back step of a family with its own, instead of the body's Dodge_Back.
const FAMILY_BACK_STEPS := {&"blade": &"combat/Dodge_Back"}
## Clips cut to the part that reads in a short hit: clip -> start and end in
## seconds. Blade_Spin waits 0.3 s before the turn starts.
const TRIMS := {&"Blade_Spin": Vector2(0.3, 1.65)}
## Long clips joined from the parts that read: clip -> spans in seconds. The
## kneel keeps the way down, a moment of work and the way up.
const SPLICES := {&"Fixing_Kneeling": [Vector2(0.0, 1.2), Vector2(4.3, 5.16)]}
const TRIM_LIBRARY := &"trimmed"
## Aiming while walking: the arms of Sling_Aim on the legs of the walk.
const AIM_WALK_CLIP := &"Sling_Aim_Walk"
## Shown for a side step without its own clip.
const STEP_FALLBACK := &"skid"
## Clips that loop while their state lasts.
const LOOPING := [&"Sword_Idle", &"Crouch_Fwd", &"Push", &"Sling_Aim"]
## Grip idle of each weapon family: shown standing still and on guard.
const FAMILY_IDLES := {
	&"pole": &"Pole_Idle",
	&"blade": &"combat/Blade_Guard",
	&"twin": &"Twin_Idle",
	&"maul": &"Maul_Idle",
	&"flail": &"Flail_Idle",
	&"hook": &"Hook_Idle",
	&"sling": &"Sling_Idle",
	&"crossbow": &"Crossbow_Idle",
}
## Blend points of the "move" state: clip -> ground speed in m/s. The three
## gaits match the player's speeds: slow walk (C), normal pace, sprint.
const MOVE_POINTS := {
	&"Idle": 0.0, &"combat/Gait_Walk": 1.8, &"combat/Gait_Jog": 4.5, &"combat/Gait_Sprint": 6.0
}
## The .glb names these clips Walk_Loop, Jog_Fwd_Loop and Sprint_Loop: Godot
## strips the _Loop suffix on import and loops them. New cycles from the Wren
## session replace them under the same names (piano animazioni, PR 3).
## Ground speed in m/s at which each gait clip plays at 1x, measured on the
## new cycles (design/art/wren-animazioni.md). The move state scales playback
## by speed / natural speed so the feet keep their grip at the player's speeds.
const NATURAL_SPEEDS := {
	&"combat/Gait_Walk": 1.6, &"combat/Gait_Jog": 3.0, &"combat/Gait_Sprint": 3.9
}
## Playback scale of the gaits is kept within this range.
## The run made for a known road (D-062), once the Wren session's clip is in the combat pack.
## Without it the road is no faster than the sprint.
const ROAD_CLIP := &"combat/Road_Run"
## Blend point and natural speed of the road run (m/s).
const ROAD_POINT := 9.0
const ROAD_NATURAL := 9.0
const GAIT_SCALE_MIN := 0.5
const GAIT_SCALE_MAX := 2.0
## Second of Sling_Throw where the stone leaves the pouch. The stone is
## already flying when the clip starts, so it starts from here.
const THROW_RELEASE := 0.17
## Seconds each one-shot lasts when not tied to a gameplay timer.
## Starts and stops: the body pitches into its acceleration. A captured start
## clip would slide, since Wren reaches full speed in a few ticks.
const PUSH_PITCH_DEGREES := 9.0
## Change of speed (m/s per second) that gives the whole pitch.
const PUSH_FULL_ACCEL := 25.0
## How fast the pitch follows, per second.
const PUSH_RATE := 10.0
const DEFAULT_TIMES := {&"jump": 0.4, &"land": 0.45, &"skid": 0.2, &"hit": 0.33}
const XFADE := 0.12
## How fast the gait blend follows the ground speed, per second. A sudden
## change of speed would otherwise jump between gait poses.
const GAIT_FOLLOW_RATE := 10.0
## Seconds of the blend into a state, when XFADE is not right: blows and
## reactions snap in faster, the return to standing eases out.
const XFADE_INTO := {
	&"archer_release": 0.05,
	&"archer_aim": 0.16,
	&"move": 0.18,
	&"guard": 0.1,
	&"hit": 0.06,
	&"roll": 0.14,
	&"blade_attack": 0.09,
	&"blade_backhand": 0.09,
	&"blade_spin": 0.1,
	&"thrust": 0.09,
	&"spin": 0.1,
	&"slam": 0.1,
}
## Upper body bones an emphasised clip pushes further; hips and legs stay as
## animated, so the feet stay planted.
const EMPHASIS_BONES: Array[String] = [
	"DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-neck", "DEF-head"
]
const SKID_EMPHASIS_BONES: Array[String] = [
	"DEF-spine.001", "DEF-spine.002", "DEF-upper_arm.L", "DEF-upper_arm.R"
]
const EMPHASIS_LIBRARY := &"emphasis"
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
var _aim_walk := false
var _aim_lift := 0.0
var _carry := 0.0
var _last_speed := 0.0
var _string_hand: StringHand
var _draw := 0.0
var _gait_speed := 0.0
var _blend: InertialBlend
var _planter: FootPlanter
var _family: StringName = &""
var _running_jump := false
var _air_time := 0.0


func _ready() -> void:
	if player == null or animation_player == null:
		return
	add_combat_clips(animation_player)
	_build_tree()
	_add_string_hand()
	_add_modifiers()
	player.state_changed.connect(_on_state_changed)
	player.landed.connect(_on_landed)
	player.attack_started.connect(_on_attack_started)
	player.stone_thrown.connect(_on_stone_thrown)
	player.weapon_changed.connect(_on_weapon_changed)
	_on_weapon_changed(player.current_weapon())


func _physics_process(delta: float) -> void:
	if tree == null:
		return
	var flat := Vector3(player.velocity.x, 0.0, player.velocity.z)
	var follow := 1.0 - exp(-GAIT_FOLLOW_RATE * delta)
	# A dodge or a lunge is not a run: its speed must not reach the gait blend,
	# or Wren swings into a sprint pose as she comes out of it.
	var stepping := player.state in [Player.State.DODGE, Player.State.ATTACK]
	_gait_speed = lerpf(_gait_speed, 0.0 if stepping else flat.length(), follow)
	tree.set(&"parameters/move/gait/blend_position", _gait_speed)
	tree.set(&"parameters/move/carry/blend_amount", _carry)
	var gait_scale := gait_time_scale(_gait_speed)
	if has_road_run():
		gait_scale = road_time_scale(_gait_speed, gait_scale)
	tree.set(&"parameters/move/scale/scale", gait_scale)
	if _aim_walk:
		var aim_speed := player.stats.walk_speed * player.shooter.profile.aim_walk
		tree.set(&"parameters/aim/gait/blend_position", clampf(flat.length() / aim_speed, 0.0, 1.0))
		tree.set(&"parameters/aim/scale/scale", gait_time_scale(minf(flat.length(), aim_speed)))
	if current == &"archer_aim":
		_follow_draw(flat.length(), delta)
	elif _aim_lift > 0.0:
		_lift_model(move_toward(_aim_lift, 0.0, delta))
	_hold_string(delta)
	_push_pitch(delta)
	_air_time = 0.0 if player.is_on_floor() else _air_time + delta
	var grounded := is_grounded(_air_time, player.velocity.y)
	if _planter != null:
		var planted := grounded and player.state in PLANTED_STATES
		if player.state in [Player.State.DODGE, Player.State.ROLL]:
			_planter.drop()
		else:
			_planter.active_weight = 1.0 if planted else 0.0
	var wanted := pick(player.state, grounded, player.velocity.y)
	# A landing gives way as soon as Wren sets off again, so the legs never slide.
	if current == &"land" and player.state == Player.State.MOVE and not _running_jump:
		if flat.length() > player.stats.stroll_speed:
			_go(&"move")
	# One-shots that end on their own (land, skid) return to "move" by timer.
	if current in [&"land", &"skid", &"pickup", &"reach"] and wanted == &"move":
		return
	# A jump leaves the state as it was, so the take-off is picked up here.
	if wanted == &"jump" and current == &"move":
		_take_off()
	elif wanted != current and wanted in [&"move", &"fall", &"guard"]:
		_go(wanted)
	_was_on_floor = player.is_on_floor()


## Draws with the string: at once when pulled, eased when let down (as
## BowVisual does), and walks the legs when Wren does.
func _follow_draw(speed: float, delta: float) -> void:
	var wanted := player.shooter.draw_amount()
	_draw = wanted if wanted >= _draw else move_toward(_draw, wanted, BowVisual.EASE_BACK * delta)
	var aim_speed := player.stats.walk_speed * player.shooter.profile.aim_walk
	tree.set(&"parameters/archer_aim/draw/blend_position", _draw)
	var walking := clampf(speed / aim_speed, 0.0, 1.0)
	tree.set(&"parameters/archer_aim/legs/blend_amount", walking)
	_lift_model(walking * AIM_WALK_LIFT)
	tree.set(&"parameters/archer_aim/scale/scale", gait_time_scale(minf(speed, aim_speed)))


## The inertial blend comes first, the foot planter right after it, both before
## everything that follows the pose (string hand, coat, springs).
func _add_modifiers() -> void:
	var model := animation_player.get_node(animation_player.root_node)
	var skeletons := model.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return
	var skeleton := skeletons[0] as Skeleton3D
	skeleton.modifier_callback_mode_process = (Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS)
	_blend = InertialBlend.new()
	_blend.name = "InertialBlend"
	_blend.mixer = tree
	skeleton.add_child(_blend)
	skeleton.move_child(_blend, 0)
	_planter = FootPlanter.new()
	_planter.name = "FootPlanter"
	_planter.body = player
	skeleton.add_child(_planter)
	skeleton.move_child(_planter, 1)


## Carries the pose over a change of clip, over `XFADE_INTO` seconds.
func _smooth_into(id: StringName) -> void:
	if _blend != null:
		_blend.request(float(XFADE_INTO.get(id, XFADE)))


func _add_string_hand() -> void:
	var model := animation_player.get_node(animation_player.root_node)
	var skeletons := model.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty():
		return
	_string_hand = StringHand.new()
	_string_hand.name = "StringHand"
	_string_hand.influence = 0.0
	_string_hand.active = false
	var skeleton := skeletons[0] as Skeleton3D
	skeleton.modifier_callback_mode_process = (Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS)
	skeleton.add_child(_string_hand)


## Puts the right hand on the string while Wren aims a bow; lets go at once when
## the arrow is loosed, and eases off when the draw is cancelled.
func _hold_string(delta: float) -> void:
	if _string_hand == null:
		return
	var holding := current == &"archer_aim" and player.state == Player.State.AIM
	var loosed := current == &"archer_release" or player.shooter.fired
	var wanted := 1.0 if holding else 0.0
	var influence := move_toward(_string_hand.influence, wanted, delta / STRING_GRAB)
	if loosed:
		influence = 0.0
	if influence > 0.0 and not is_instance_valid(_string_hand.bow):
		var found := _string_hand.get_skeleton().find_children("*", "Node3D", true, false)
		for node in found:
			if node is BowVisual:
				_string_hand.bow = node
	_string_hand.influence = influence
	_string_hand.active = influence > 0.0


func _push_pitch(delta: float) -> void:
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	var accel := (speed - _last_speed) / delta
	_last_speed = speed
	var wanted := 0.0
	if current == &"move" and player.is_on_floor():
		wanted = push_pitch(accel)
	var model := animation_player.get_node(animation_player.root_node) as Node3D
	model.rotation.x = lerp_angle(model.rotation.x, wanted, 1.0 - exp(-PUSH_RATE * delta))


## Forward pitch (radians) for a change of speed of `accel` m/s per second. Pure.
static func push_pitch(accel: float) -> float:
	return deg_to_rad(PUSH_PITCH_DEGREES) * clampf(accel / PUSH_FULL_ACCEL, -1.0, 1.0)


func _lift_model(lift: float) -> void:
	var model := animation_player.get_node(animation_player.root_node) as Node3D
	model.position.y += lift - _aim_lift
	_aim_lift = lift


## True on the floor, and through the short hops of a flight of steps. Pure.
static func is_grounded(air_time: float, vertical_speed: float) -> bool:
	return air_time < AIR_GRACE and absf(vertical_speed) < AIR_GRACE_SPEED


## The animation state for a gameplay state. Pure, so tests can check it.
## Playback scale of the gait blend at ground speed `speed`: the speed over
## the natural speed of the clips blended there. Below the walk it eases from
## 1x at rest, so the idle never slows down. Pure, so tests can check it.
static func gait_time_scale(speed: float) -> float:
	var walk: float = MOVE_POINTS[&"combat/Gait_Walk"]
	if speed <= walk:
		var walk_scale: float = walk / NATURAL_SPEEDS[&"combat/Gait_Walk"]
		return lerpf(1.0, walk_scale, clampf(speed / walk, 0.0, 1.0))
	var gaits: Array[StringName] = [&"combat/Gait_Walk", &"combat/Gait_Jog", &"combat/Gait_Sprint"]
	var natural: float = NATURAL_SPEEDS[&"combat/Gait_Sprint"]
	for i in gaits.size() - 1:
		var a: float = MOVE_POINTS[gaits[i]]
		var b: float = MOVE_POINTS[gaits[i + 1]]
		if speed <= b:
			var t := (speed - a) / (b - a)
			natural = lerpf(NATURAL_SPEEDS[gaits[i]], NATURAL_SPEEDS[gaits[i + 1]], t)
			break
	return clampf(speed / natural, GAIT_SCALE_MIN, GAIT_SCALE_MAX)


## Past the sprint the scale eases from the sprint's one to the road run's. Pure.
static func road_time_scale(speed: float, scale: float) -> float:
	var sprint: float = MOVE_POINTS[&"combat/Gait_Sprint"]
	if speed <= sprint:
		return scale
	var at_sprint := gait_time_scale(sprint)
	var t := clampf((speed - sprint) / (ROAD_POINT - sprint), 0.0, 1.0)
	return lerpf(at_sprint, speed / ROAD_NATURAL, t)


## True when the clip of the road run is there.
func has_road_run() -> bool:
	return animation_player != null and animation_player.has_animation(ROAD_CLIP)


## Clip of state `id`: the Wren session's own clip when the .glb has it, else
## the stand-in in CLIPS. Pure, so tests can check it.
static func clip_for(id: StringName, has_clip: Callable) -> StringName:
	if UPGRADES.has(id) and has_clip.call(UPGRADES[id]):
		return UPGRADES[id]
	return CLIPS[id]


static func pick(state: Player.State, on_floor: bool, vertical_speed: float) -> StringName:
	if STATE_CLIPS.has(state):
		return STATE_CLIPS[state]
	if on_floor:
		return &"move"
	return &"jump" if vertical_speed > 0.5 else &"fall"


## With the weapon put aside Wren stands and walks empty-handed.
func set_hands_free(free: bool) -> void:
	if tree == null:
		return
	if free:
		_smooth_into(&"move")
		_idle_node.animation = &"Idle"
	else:
		_on_weapon_changed(player.current_weapon())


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
	_smooth_into(id)
	_enter(id)
	current = id
	if id in [&"land", &"skid", &"pickup", &"reach"]:
		get_tree().create_timer(length).timeout.connect(_end_one_shot.bind(id))


## A one-off gesture of the hand while standing: &"pickup" or &"reach".
func gesture(id: StringName, seconds: float) -> void:
	play_one_shot(id, seconds)


## The stone already flies when this fires: the throw clip starts at its
## release frame and plays the follow-through at its own pace.
func _on_stone_thrown(_stone: SlingStone) -> void:
	if tree == null:
		return
	if player.shooter.has_bow():
		# The release is a standing pose: on the move the legs keep walking.
		if Vector2(player.velocity.x, player.velocity.z).length() > 0.5:
			return
		play_one_shot(&"archer_release", RELEASE_TIME)
		get_tree().create_timer(RELEASE_TIME).timeout.connect(_end_release)
		return
	var node := _machine.get_node(&"throw") as AnimationNodeAnimation
	var anim := animation_player.get_animation(CLIPS[&"throw"])
	if node != null and anim != null:
		var offset := minf(THROW_RELEASE, anim.length * 0.5)
		node.use_custom_timeline = true
		node.start_offset = offset
		node.timeline_length = anim.length - offset
		node.stretch_time_scale = false
		get_tree().create_timer(node.timeline_length).timeout.connect(_end_throw)
	_smooth_into(&"throw")
	_enter(&"throw")
	current = &"throw"


## Back to drawing the next arrow when Wren is still aiming.
func _end_release() -> void:
	if current == &"archer_release" and player.state == Player.State.AIM:
		_draw = 0.0
		_go(&"archer_aim")


## Back to whirling the sling when Wren threw and is still aiming.
func _end_throw() -> void:
	if player.is_aiming():
		_end_one_shot(&"throw")


## Plays state `id` from its start. travel() crossfades; start() cuts, so it
## is left for restarting the state already playing.
func _enter(id: StringName) -> void:
	if _playback.get_current_node() == id:
		_playback.start(id, true)
	else:
		_playback.travel(id)


func _go(id: StringName) -> void:
	_smooth_into(id)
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
			if is_nan(player.water_surface_y):
				SkidDust.spawn(player.get_parent(), player.global_position, player.velocity)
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
			_draw = 0.0
			_go(&"archer_aim" if player.shooter.has_bow() else &"aim")
		Player.State.BOW:
			play_one_shot(&"bow", player.stats.bow_time)
		Player.State.TOOL:
			var used := player.tools.current()
			play_one_shot(&"use", used.gesture_time if used != null else 1.0)
		Player.State.MOVE:
			if player.is_on_floor():
				_go(&"move")
			elif player.velocity.y > 0.5:
				_take_off()


## Picks the standing or running jump and lasts it as long as the rise does.
func _take_off() -> void:
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	_running_jump = speed > RUN_JUMP_SPEED
	for id: StringName in RUN_JUMP_CLIPS:
		var clip := clip_for(id, animation_player.has_animation)
		if _running_jump and animation_player.has_animation(RUN_JUMP_CLIPS[id]):
			clip = RUN_JUMP_CLIPS[id]
		(_machine.get_node(id) as AnimationNodeAnimation).animation = clip
	var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
	play_one_shot(&"jump", rise_time(player.velocity.y, gravity))


## Seconds from take-off at `vertical_speed` to the apex, within limits. Pure.
static func rise_time(vertical_speed: float, gravity: float) -> float:
	return clampf(vertical_speed / gravity, RISE_TIME_MIN, RISE_TIME_MAX)


## The knees take the fall. A clip of the landing plays only where it does not
## slide: standing, or on the run when there is a running landing.
func _on_landed(fall_speed: float) -> void:
	if player.state != Player.State.MOVE:
		return
	if _planter != null and fall_speed >= DIP_MIN_SPEED:
		_planter.impact(fall_speed)
	if fall_speed < player.stats.heavy_landing_speed and not current in [&"jump", &"fall"]:
		return
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	var on_the_run := _running_jump and animation_player.has_animation(RUN_JUMP_CLIPS[&"land"])
	if speed < 1.0 or (on_the_run and speed >= RUN_JUMP_SPEED):
		play_one_shot(&"land", 0.3 if on_the_run else -1.0)
	else:
		_go(&"move")
	_running_jump = false


func _on_attack_started(attack: AttackData) -> void:
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	play_one_shot(attack_state(attack.anim, family), attack.total_time())


## The clip that will show `attack`, or null before the tree is built.
func attack_clip(attack: AttackData) -> Animation:
	if tree == null:
		return null
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var node := _machine.get_node(attack_state(attack.anim, family)) as AnimationNodeAnimation
	if node == null or not animation_player.has_animation(node.animation):
		return null
	return animation_player.get_animation(node.animation)


## Adds the clips of COMBAT_PACK to `target` as the COMBAT_LIBRARY library.
static func add_combat_clips(target: AnimationPlayer) -> void:
	if target.has_animation_library(COMBAT_LIBRARY):
		return
	var pack := COMBAT_PACK.instantiate()
	var source := pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	target.add_animation_library(COMBAT_LIBRARY, source.get_animation_library(&""))
	pack.free()
	_prefer_cleaned(target)


## A clip of the pack named like one of the body's replaces it under the body's
## name (cleaned captures, pole and sling), keeping the body's loop.
static func _prefer_cleaned(target: AnimationPlayer) -> void:
	if not target.has_animation_library(&""):
		return
	var pack := target.get_animation_library(COMBAT_LIBRARY)
	var own := AnimationLibrary.new()
	var body := target.get_animation_library(&"")
	for name in body.get_animation_list():
		var clip := body.get_animation(name)
		if pack.has_animation(name):
			var cleaned := pack.get_animation(name).duplicate() as Animation
			cleaned.loop_mode = clip.loop_mode
			clip = cleaned
		own.add_animation(name, clip)
	target.remove_animation_library(&"")
	target.add_animation_library(&"", own)


## The part of `source` between `from` and `to` seconds, resampled at 30
## keys per second. Pure, so tests can check it.
static func trimmed(source: Animation, from: float, to: float) -> Animation:
	return spliced(source, [Vector2(from, to)])


## The `spans` of `source` (start and end in seconds) one after the other,
## resampled at 30 keys per second. Pure, so tests can check it.
static func spliced(source: Animation, spans: Array) -> Animation:
	var result := Animation.new()
	var length := 0.0
	for span: Vector2 in spans:
		length += span.y - span.x
	result.length = length
	var steps := maxi(1, ceili(result.length * 30.0))
	for track in source.get_track_count():
		var type := source.track_get_type(track)
		var types := [
			Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D
		]
		if not type in types:
			continue
		var added := result.add_track(type)
		result.track_set_path(added, source.track_get_path(track))
		for step in steps + 1:
			var time := result.length * step / steps
			var at := _span_time(spans, time)
			match type:
				Animation.TYPE_POSITION_3D:
					var position := source.position_track_interpolate(track, at)
					result.position_track_insert_key(added, time, position)
				Animation.TYPE_ROTATION_3D:
					var rotation := source.rotation_track_interpolate(track, at)
					result.rotation_track_insert_key(added, time, rotation)
				Animation.TYPE_SCALE_3D:
					var scale := source.scale_track_interpolate(track, at)
					result.scale_track_insert_key(added, time, scale)
	return result


## Second of the source clip shown at `time` of the joined spans.
static func _span_time(spans: Array, time: float) -> float:
	var left := time
	for span: Vector2 in spans:
		if left <= span.y - span.x:
			return span.x + left
		left -= span.y - span.x
	return (spans.back() as Vector2).y


## A copy of `source` where the rotation of `bones` goes `factor` times as far
## from the first key. Pure, so tests can check it.
static func amplified(source: Animation, bones: Array[String], factor: float) -> Animation:
	var result := source.duplicate(true) as Animation
	for track in result.get_track_count():
		if result.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var path := result.track_get_path(track)
		if path.get_subname_count() == 0 or not String(path.get_subname(0)) in bones:
			continue
		var start: Quaternion = result.track_get_key_value(track, 0)
		for key in result.track_get_key_count(track):
			var delta: Quaternion = start.inverse() * result.track_get_key_value(track, key)
			if delta.w < 0.0:
				delta = -delta
			var angle := delta.get_angle()
			if angle < 0.001:
				continue
			var pushed := Quaternion(delta.get_axis().normalized(), angle * factor)
			result.track_set_key_value(track, key, (start * pushed).normalized())
	return result


## Points state `id` at an emphasised copy of its clip. Only Wren's own clips
## (the upgrades) are pushed; stand-ins play as they are.
## The name of `clip` cut as TRIMS says, or `clip`.
func _trim(clip: StringName) -> StringName:
	var changed := TRIMS.has(clip) or SPLICES.has(clip)
	if not changed or not animation_player.has_animation(clip):
		return clip
	if not animation_player.has_animation_library(TRIM_LIBRARY):
		animation_player.add_animation_library(TRIM_LIBRARY, AnimationLibrary.new())
	var library := animation_player.get_animation_library(TRIM_LIBRARY)
	if not library.has_animation(clip):
		var anim := animation_player.get_animation(clip)
		if TRIMS.has(clip):
			var cut: Vector2 = TRIMS[clip]
			anim = trimmed(anim, cut.x, cut.y)
		if SPLICES.has(clip):
			anim = spliced(anim, SPLICES[clip])
		library.add_animation(clip, anim)
	return StringName("%s/%s" % [TRIM_LIBRARY, clip])


func _emphasise(id: StringName, factor: float, bones: Array[String]) -> void:
	var node := _machine.get_node(id) as AnimationNodeAnimation
	if node == null or is_equal_approx(factor, 1.0) or node.animation != UPGRADES.get(id):
		return
	var library: AnimationLibrary
	if animation_player.has_animation_library(EMPHASIS_LIBRARY):
		library = animation_player.get_animation_library(EMPHASIS_LIBRARY)
	else:
		library = AnimationLibrary.new()
		animation_player.add_animation_library(EMPHASIS_LIBRARY, library)
	var clip := StringName(String(node.animation).replace("/", "_"))
	if not library.has_animation(clip):
		var source := animation_player.get_animation(node.animation)
		library.add_animation(clip, amplified(source, bones, factor))
	node.animation = StringName("%s/%s" % [EMPHASIS_LIBRARY, clip])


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


## Swaps the standing clip to the new weapon's grip.
func _on_weapon_changed(weapon: Weapon) -> void:
	if tree == null:
		return
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var idle := idle_clip(family, &"Idle")
	if family in ARMED_STAND_FAMILIES and animation_player.has_animation(ARMED_STAND):
		idle = ARMED_STAND
	if not animation_player.has_animation(idle):
		idle = &"Idle"
	_family = family
	_dress_states(family)
	_smooth_into(&"move")
	_idle_node.animation = idle
	_carry = CARRY_STILL.get(family, 0.0)


## Gives each state of FAMILY_CLIPS the family's clip, or back the default one.
func _dress_states(family: StringName) -> void:
	var swapped := {}
	for table: Dictionary in FAMILY_CLIPS.values():
		for id: StringName in table:
			swapped[id] = true
	for id: StringName in swapped:
		if not _machine.has_node(id):
			continue
		var clip: StringName = STEP_CLIPS[id] if STEP_CLIPS.has(id) else StringName()
		if clip.is_empty():
			clip = clip_for(id, animation_player.has_animation)
		var own: StringName = FAMILY_CLIPS.get(family, {}).get(id, &"")
		if not own.is_empty() and animation_player.has_animation(own):
			clip = own
		elif id == &"step_back":
			clip = FAMILY_BACK_STEPS.get(family, clip)
		if id == &"guard" and animation_player.has_animation(clip):
			if clip == own:
				animation_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		(_machine.get_node(id) as AnimationNodeAnimation).animation = _trim(clip)


## The draw poses blended by the pull, with the legs of the walk over them.
func _archer_blend() -> AnimationNodeBlendTree:
	var draw := AnimationNodeBlendSpace1D.new()
	draw.min_space = 0.0
	draw.max_space = 1.0
	draw.sync = true
	for clip: StringName in DRAW_POINTS:
		animation_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		draw.add_blend_point(anim, DRAW_POINTS[clip])
	var walk := AnimationNodeAnimation.new()
	walk.animation = &"Walk"
	var legs := AnimationNodeBlend2.new()
	legs.filter_enabled = true
	var gait := animation_player.get_animation(&"Walk")
	for track in gait.get_track_count():
		var path := gait.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		if LEG_BONES.any(func(part: String) -> bool: return bone.contains(part)):
			legs.set_filter_path(path, true)
	var blend := AnimationNodeBlendTree.new()
	blend.add_node(&"draw", draw)
	blend.add_node(&"walk", walk)
	blend.add_node(&"scale", AnimationNodeTimeScale.new())
	blend.add_node(&"legs", legs)
	blend.connect_node(&"scale", 0, &"walk")
	blend.connect_node(&"legs", 0, &"draw")
	blend.connect_node(&"legs", 1, &"scale")
	blend.connect_node(&"output", 0, &"legs")
	return blend


## A synced 1D blend (clip -> position) behind a time scale, as a blend tree
## with "gait" and "scale" nodes.
func _gait_blend(points: Dictionary) -> AnimationNodeBlendTree:
	var blend := AnimationNodeBlendSpace1D.new()
	blend.min_space = 0.0
	blend.max_space = 1.0
	blend.sync = true
	for clip: StringName in points:
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		blend.add_blend_point(anim, points[clip])
	var tree_node := AnimationNodeBlendTree.new()
	tree_node.add_node(&"gait", blend)
	tree_node.add_node(&"scale", AnimationNodeTimeScale.new())
	tree_node.connect_node(&"scale", 0, &"gait")
	tree_node.connect_node(&"output", 0, &"scale")
	return tree_node


## Holds the arm that carries a long weapon near its idle pose over the gaits.
func _add_carry_arm(move_tree: AnimationNodeBlendTree) -> void:
	var rest := AnimationNodeAnimation.new()
	rest.animation = &"Idle"
	var carry := AnimationNodeBlend2.new()
	carry.filter_enabled = true
	var idle := animation_player.get_animation(&"Idle")
	for track in idle.get_track_count():
		var path := idle.track_get_path(track)
		var bone := String(path.get_concatenated_subnames())
		var leg := LEG_BONES.any(func(part: String) -> bool: return bone.contains(part))
		if bone.ends_with(".R") and not leg:
			carry.set_filter_path(path, true)
	move_tree.add_node(&"rest", rest)
	move_tree.add_node(&"carry", carry)
	move_tree.connect_node(&"carry", 0, &"scale")
	move_tree.connect_node(&"carry", 1, &"rest")
	move_tree.connect_node(&"output", 0, &"carry")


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
		if MOVE_POINTS[clip] > 0.0:
			animation_player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		var anim := AnimationNodeAnimation.new()
		anim.animation = clip
		move.add_blend_point(anim, MOVE_POINTS[clip])
		if MOVE_POINTS[clip] == 0.0:
			_idle_node = anim
	if has_road_run():
		animation_player.get_animation(ROAD_CLIP).loop_mode = Animation.LOOP_LINEAR
		var road := AnimationNodeAnimation.new()
		road.animation = ROAD_CLIP
		move.max_space = ROAD_POINT
		move.add_blend_point(road, ROAD_POINT)
	# The gait blend runs through a time scale set from the ground speed.
	var move_tree := AnimationNodeBlendTree.new()
	move_tree.add_node(&"gait", move)
	move_tree.add_node(&"scale", AnimationNodeTimeScale.new())
	move_tree.connect_node(&"scale", 0, &"gait")
	_add_carry_arm(move_tree)
	_machine.add_node(&"move", move_tree)
	_aim_walk = animation_player.has_animation(AIM_WALK_CLIP)
	for id: StringName in CLIPS:
		if id == &"aim" and _aim_walk:
			_machine.add_node(id, _gait_blend({CLIPS[id]: 0.0, AIM_WALK_CLIP: 1.0}))
			continue
		if id == &"archer_aim":
			_machine.add_node(id, _archer_blend())
			continue
		var anim := AnimationNodeAnimation.new()
		anim.animation = _trim(clip_for(id, animation_player.has_animation))
		_machine.add_node(id, anim)
	_emphasise(&"bow", player.stats.bow_emphasis, EMPHASIS_BONES)
	_emphasise(&"skid", player.stats.skid_emphasis, SKID_EMPHASIS_BONES)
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
				# The inertial blend carries the change, so the tree cuts.
				t.xfade_time = 0.0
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
