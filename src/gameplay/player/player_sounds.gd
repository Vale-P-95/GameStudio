## Wren's own sounds: steps, moves, combat, quick tools and the quill.
##
## Child of Player. It only reads the player's state, so the movement and
## combat code does not know about sound.
class_name PlayerSounds
extends Node

const DIR := "res://audio/wren/%s_%02d.wav"
const TAKES := {
	&"wren_step_grass": 5,
	&"wren_step_wood": 8,
	&"wren_step_stone": 6,
	&"wren_step_mud": 4,
	&"wren_step_water": 4,
	&"wren_swim_stroke": 3,
	&"wren_dodge": 4,
	&"wren_swing_light": 5,
	&"wren_swing_heavy": 5,
	&"wren_jump_land": 5,
	&"wren_sling_shot": 4,
	&"wren_hit_weak_spot": 2,
	&"wren_parry": 3,
	&"wren_guard_block": 4,
	&"wren_hurt": 2,
	&"wren_quill_write": 2,
	&"wren_bandage": 2,
	&"wren_smoke_pot": 2,
	&"wren_eat_cucumber": 1,
	&"wren_bait_drop": 2,
	&"wren_quill_line": 1,
	&"wren_catalogue_start": 1,
	&"wren_catalogue_break": 2,
	&"wren_catalogue_seal": 2,
	&"wren_page_tear": 1,
	&"wren_sling_stretch": 2,
	&"wren_climb_grab": 2,
	&"ui_error": 2,
	&"wren_step_gravel": 5,
	&"wren_step_leaves": 8,
	&"wren_step_snow": 5,
	&"wren_step_ice": 5,
	&"wren_step_sand": 6,
	&"wren_bow_draw": 2,
	&"wren_bow_release": 5,
	&"wren_blade_hit": 6,
	&"wren_coat": 1,
	&"wren_down": 1,
	&"wren_charge_ready": 1,
	&"wren_skill_lunge": 1,
	&"wren_skill_knockdown": 1,
	&"wren_skill_pagestrike": 2,
	&"wren_skill_sweep": 2,
	&"wren_sling_whirl": 2,
	&"wren_blade_heavy": 4,
	&"wren_perfect_dodge": 4,
	&"wren_ladder": 1,
}
## Recorded takes of the weapon families that have their own sound. A family
## or a moment without takes keeps Wren's usual sound.
const WEAPON_DIR := "res://audio/sfx/sfx_weapon_%s_%%02d.wav"
const WEAPON_SOUNDS: Dictionary[StringName, Dictionary] = {
	&"maul": {&"swing": &"maul_swing", &"hit": &"maul_hit"},
	&"flail": {&"swing": &"flail_swing", &"hit": &"flail_hit"},
	&"hook": {&"swing": &"hookline_throw"},
	&"twin": {&"swing": &"twin_swing", &"hit": &"twin_hit"},
	&"crossbow": {&"shot": &"crossbow_shot", &"load": &"crossbow_load"},
}
## Taking a weapon out and putting it back: the name of its takes and the
## seconds from the start of each to its loudest part, draw then stow.
const CARRY_SOUNDS: Dictionary[StringName, Array] = {
	&"blade": ["blade", 0.14, 0.04],
	&"twin": ["twin", 0.3, 0.28],
	&"maul": ["maul", 0.03, 0.05],
	&"flail": ["flail", 0.38, 0.6],
	&"shortbow": ["bow", 0.12, 0.11],
	&"crossbow": ["crossbow", 0.0, 0.0],
	&"pole": ["pole", 0.03, 0.17],
	&"hook": ["hookline", 0.01, 0.26],
	&"sling": ["sling", 0.15, 0.1],
}
## Seconds after a crossbow shot when the string is drawn back again.
const CROSSBOW_LOAD_AT := 0.6
## Metres climbed between two rungs of a ladder.
const RUNG := 0.4
## The sound of each carried skill, heard with its blow in place of the swing.
const SKILL_SOUNDS: Dictionary[StringName, StringName] = {
	&"charged_lunge": &"wren_skill_lunge",
	&"knockdown_blow": &"wren_skill_knockdown",
	&"page_strike": &"wren_skill_pagestrike",
	&"sweep": &"wren_skill_sweep",
}
## Water this deep over Wren's feet sounds like a swimming stroke.
const SWIM_DEPTH := 0.9
## Words in the name of a floor (or in its "floor" meta) that say what it is made
## of. Wood is read first, so "stairs_wood" is wood and "stairs_stone" is stone.
const WOOD_WORDS: Array[String] = [
	"plank",
	"log",
	"wood",
	"bridge",
	"pier",
	"walkway",
	"catwalk",
	"deck",
	"boardwalk",
	"platform",
	"stump",
	"house",
	"balcony",
	"barn",
	"gallery",
	"jetty",
	"ladder",
	# Pieces whose name does not say the boards they are walked on.
	"spiral",
	"herb_steps",
	"quay_300_steps",
	"lee_altana",
	"loft_ruin",
	"sawmill",
]
const STONE_WORDS: Array[String] = [
	"pillar",
	"rock",
	"stone",
	"stair",
	"retain",
	"wall",
	"portico",
	"arch",
	"paving",
	"boulder",
	"keep",
	"gate",
	"well",
	"threshing",
	"quay",
]
## Seconds from the start of each whoosh to its loudest part: it starts this
## much before the blow, so the two are heard and seen together.
const SWING_LEAD: Dictionary[StringName, float] = {
	&"wren_swing_light": 0.03,
	&"wren_swing_heavy": 0.14,
	&"wren_skill_lunge": 0.1,
	&"wren_skill_knockdown": 0.1,
	&"wren_skill_pagestrike": 0.1,
	&"wren_skill_sweep": 0.1,
}
## Hands of Wren's skeleton, to find the blow inside a swing clip.
const HANDS: Array[String] = ["DEF-hand.L", "DEF-hand.R"]
## Seconds after a landing when the feet settling make no step.
const LANDING_HOLD := 0.25
## Metres walked between two swimming strokes, or two footsteps of a body
## without a skeleton.
const STRIDE := 1.6
const SPRINT_STRIDE := 2.2
## Falls shorter than this make no landing sound.
const MIN_LANDING_SPEED := 4.0

var _streams: Dictionary[StringName, AudioStreamRandomizer] = {}
var _feet: AudioStreamPlayer
var _body: AudioStreamPlayer
var _page: AudioStreamPlayer
var _formula_target: Node3D
var _walked := 0.0
var _last_state := Player.State.MOVE
var _last_attack: AttackData
var _sling_fired := false
var _fall_speed := 0.0
var _contacts: FootContacts
var _step_hold := 0.0
var _swing: StringName = &""
var _swing_at := 0.0
var _strikes: Dictionary[Animation, float] = {}
var _counter_left := 0.0
var _skill: StringName = &""
var _rung_height := 0.0
var _carry: Dictionary[String, AudioStreamRandomizer] = {}
var _carry_serial := 0
var _sling_out := false

@onready var player := get_parent() as Player


func _ready() -> void:
	_feet = _make_player()
	_feet.bus = &"Steps"
	_body = _make_player()
	_page = _make_player()
	for sound: StringName in TAKES:
		var takes := AudioStreamRandomizer.new()
		takes.random_pitch = 1.04
		for i in TAKES[sound]:
			takes.add_stream(-1, load(DIR % [sound, i + 1]))
		_streams[sound] = takes
	for moments: Dictionary in WEAPON_SOUNDS.values():
		for sound: StringName in moments.values():
			var recorded := Sfx.takes(WEAPON_DIR % sound, 1.04)
			if recorded != null:
				_streams[sound] = recorded
	for family: StringName in CARRY_SOUNDS:
		for move: String in ["draw", "stow"]:
			var key := "%s_%s" % [CARRY_SOUNDS[family][0], move]
			var carried := Sfx.takes(WEAPON_DIR % key, 1.03)
			if carried != null:
				_carry[key] = carried
	# The parent fills its nodes only when it is ready, after its children.
	player.ready.connect(_listen, CONNECT_ONE_SHOT)


func _physics_process(delta: float) -> void:
	_watch_actions()
	_watch_feet(delta)


func _listen() -> void:
	player.health.damaged.connect(_on_damaged)
	player.hitbox.hit_confirmed.connect(_on_hit_confirmed)
	player.tool_used.connect(_on_tool_used)
	player.charge_level_changed.connect(_on_charge_level)
	player.skills.used.connect(_on_skill_used)
	player.perfect_dodge.connect(func() -> void: _play(_page, &"wren_perfect_dodge"))
	_contacts = FootContacts.find_under(player, player)
	if _contacts != null:
		add_child(_contacts)
		_contacts.planted.connect(_on_foot_planted)


## Reads the footfalls from [param skeleton] instead of the first one found.
func follow_feet(skeleton: Skeleton3D) -> void:
	if _contacts != null:
		_contacts.setup(skeleton, player)


## The melee weapon comes out or goes back and changes hands in `wait` seconds.
func weapon_moved(drawn: bool, wait: float) -> void:
	var weapon := player.current_weapon()
	if weapon != null and weapon.family != null:
		_carry_weapon(weapon.family.id, drawn, wait)


## The sling leaves the belt for an aim, or goes back to it after one.
func sling_moved(aiming: bool, wait: float) -> void:
	if aiming == _sling_out:
		return
	_sling_out = aiming
	_carry_weapon(&"sling", aiming, wait)


## Seconds to hold a draw or a stow back, so that its loudest part falls when the
## weapon changes hands.
static func carry_delay(family: StringName, drawn: bool, wait: float) -> float:
	var entry: Array = CARRY_SOUNDS.get(family, [])
	if entry.is_empty():
		return 0.0
	var peak: float = entry[1 if drawn else 2]
	return maxf(wait - peak, 0.0)


func _carry_weapon(family: StringName, drawn: bool, wait: float) -> void:
	if not CARRY_SOUNDS.has(family):
		return
	var key := "%s_%s" % [CARRY_SOUNDS[family][0], "draw" if drawn else "stow"]
	if not _carry.has(key):
		return
	_carry_serial += 1
	var delay := carry_delay(family, drawn, wait)
	if delay <= 0.0:
		_play_carry(key, _carry_serial)
		return
	get_tree().create_timer(delay, false, true).timeout.connect(
		_play_carry.bind(key, _carry_serial)
	)


func _play_carry(key: String, serial: int) -> void:
	if serial != _carry_serial:
		return
	_page.stream = _carry[key]
	_page.play()


## Which step sound a floor gives, from what is said of the body under Wren.
static func step_for(floor_name: String, wading: bool) -> StringName:
	if wading:
		return &"wren_step_water"
	var said := floor_name.to_lower()
	# The painted grounds of the lands name their material outright.
	if said in ["gravel", "leaves", "snow", "ice", "sand"]:
		return StringName("wren_step_" + said)
	for word in WOOD_WORDS:
		if said.contains(word):
			return &"wren_step_wood"
	for word in STONE_WORDS:
		if said.contains(word):
			return &"wren_step_stone"
	if said.contains("mud"):
		return &"wren_step_mud"
	return &"wren_step_grass"


func _watch_actions() -> void:
	var state := player.state
	var entered := state != _last_state
	var attack: AttackData = player.get(&"_attack")
	if entered and (state == Player.State.DODGE or state == Player.State.ROLL):
		_play(_body, &"wren_dodge")
		# The long roll also throws the coat.
		if state == Player.State.ROLL or not player.dodge_is_step():
			_play(_page, &"wren_coat")
	elif entered and state == Player.State.DEAD:
		_play(_body, &"wren_down")
	elif state == Player.State.ATTACK and (entered or attack != _last_attack):
		var heavy: bool = (
			attack == player.get(&"_heavy_attack") or attack == player.get(&"_heavy_followup")
		)
		var sound := &"wren_swing_heavy" if heavy else &"wren_swing_light"
		_start_swing(attack, _skill if _skill != &"" else _weapon_sound(&"swing", sound))
		_skill = &""
	_watch_swing(state)
	_watch_ladder(state)
	_watch_formula(state, entered)
	if entered and state == Player.State.AIM:
		var bow := player.shooter.has_bow()
		var draw := &"wren_bow_draw" if bow else &"wren_sling_stretch"
		if _weapon_sound(&"shot", &"") == &"":
			_play(_body, draw)
		if not bow:
			_play(_page, &"wren_sling_whirl")
	elif entered and (state == Player.State.CLIMB or state == Player.State.LEDGE):
		_play(_body, &"wren_climb_grab")
		_rung_height = player.global_position.y
	elif entered and state == Player.State.TOOL:
		if player.belt.tool_at(player.tools.slot).id == &"bandage":
			_play(_body, &"wren_bandage")
	var counter: float = player.get(&"_counter_left")
	if counter > _counter_left and state == Player.State.BLOCK:
		_play(_body, &"wren_parry")
	_counter_left = counter
	for i in 4:
		var action := "tool_%d" % (i + 1)
		if state == Player.State.MOVE and Input.is_action_just_pressed(action):
			if not player.belt.can_use(i):
				_play(_body, &"ui_error")
	var fired := player.shooter.fired
	if fired and not _sling_fired:
		var bow := player.shooter.has_bow()
		var release := &"wren_bow_release" if bow else &"wren_sling_shot"
		_play(_body, _weapon_sound(&"shot", release) if bow else release)
		if bow and _weapon_sound(&"load", &"") != &"":
			get_tree().create_timer(CROSSBOW_LOAD_AT).timeout.connect(
				_play.bind(_page, _weapon_sound(&"load", &""))
			)
	_sling_fired = fired
	_last_state = state
	_last_attack = attack


## A knock on each rung passed, up or down.
func _watch_ladder(state: Player.State) -> void:
	if state != Player.State.CLIMB or player.traversal.get(&"_ladder") == null:
		return
	if absf(player.global_position.y - _rung_height) >= RUNG:
		_rung_height = player.global_position.y
		_play(_feet, &"wren_ladder")


## Holds the whoosh back until the blow is about to be seen.
func _start_swing(attack: AttackData, sound: StringName) -> void:
	_swing = sound
	_swing_at = 0.0
	if attack == null:
		return
	_swing_at = maxf(strike_time(attack) - SWING_LEAD.get(sound, 0.1), 0.0)
	# A held blow waits at the end of its windup: swing when it lets go.
	if attack.charge_time > 0.0:
		_swing_at = maxf(_swing_at, attack.windup + 0.01)


## Seconds into `attack` when the blade is seen to strike: read from the clip
## that shows it, or the end of the windup without one.
func strike_time(attack: AttackData) -> float:
	if player.real_wren != null:
		return RealWren.STRIKE_AT * attack.total_time()
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	var clip := animator.attack_clip(attack) if animator != null else null
	var skeletons := player.find_children("*", "Skeleton3D", true, false)
	if clip == null or skeletons.is_empty():
		return attack.windup
	if not _strikes.has(clip):
		_strikes[clip] = StrikeTiming.strike_fraction(clip, skeletons[0] as Skeleton3D, HANDS)
	return _strikes[clip] * attack.total_time() if _strikes[clip] >= 0.0 else attack.windup


func _watch_swing(state: Player.State) -> void:
	if _swing == &"":
		return
	# A swing cut short by a dodge or a hit is never heard.
	if state != Player.State.ATTACK:
		_swing = &""
		return
	var elapsed: float = player.get(&"_state_time")
	if elapsed >= _swing_at:
		_play(_body, _swing)
		_swing = &""


## The quill starts with the formula; the page seals it or it breaks off.
func _watch_formula(state: Player.State, entered: bool) -> void:
	if state == Player.State.FORMULA:
		_formula_target = player.get(&"_formula_target")
		if entered:
			_play(_body, &"wren_quill_write")
			_play(_page, &"wren_catalogue_start")
	elif entered and _last_state == Player.State.FORMULA:
		var broken: bool = (
			is_instance_valid(_formula_target) and _formula_target.call("can_be_catalogued")
		)
		_play(_page, &"wren_catalogue_break" if broken else &"wren_catalogue_seal")


func _watch_feet(delta: float) -> void:
	_step_hold = maxf(_step_hold - delta, 0.0)
	if not player.is_on_floor():
		_fall_speed = maxf(_fall_speed, -player.velocity.y)
		return
	if _fall_speed >= MIN_LANDING_SPEED:
		_play(_feet, &"wren_jump_land")
		_walked = 0.0
		_step_hold = LANDING_HOLD
	_fall_speed = 0.0
	if player.state != Player.State.MOVE:
		return
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	if speed < 0.5:
		_walked = 0.0
		return
	# On foot the steps come from the feet themselves (_on_foot_planted).
	if _contacts != null and not _swimming():
		return
	_walked += speed * delta
	var stride := SPRINT_STRIDE if speed > player.stats.walk_speed + 0.5 else STRIDE
	if _walked >= stride:
		_walked -= stride
		if _swimming():
			_play(_feet, &"wren_swim_stroke")
		else:
			_play(_feet, _step(_wading()))


func _on_foot_planted() -> void:
	if player.state != Player.State.MOVE or not player.is_on_floor() or _step_hold > 0.0:
		return
	if Vector2(player.velocity.x, player.velocity.z).length() < 0.5 or _swimming():
		return
	_play(_feet, _step(_wading()))


func _wading() -> bool:
	return not is_nan(player.water_surface_y) or player.environment_speed_scale < 1.0


func _swimming() -> bool:
	return _wading() and player.water_surface_y - player.global_position.y > SWIM_DEPTH


func _on_damaged(info: DamageInfo) -> void:
	_play(_body, &"wren_guard_block" if info.blocked else &"wren_hurt")


func _on_hit_confirmed(info: DamageInfo) -> void:
	if info.weak_point:
		_play(_body, &"wren_hit_weak_spot")
	elif player.state == Player.State.ATTACK and _weapon_sound(&"hit", &"") != &"":
		_play(_body, _weapon_sound(&"hit", &""))
	elif _is_light_blade_blow():
		_play(_body, &"wren_blade_hit")
	elif player.state == Player.State.ATTACK:
		_play(_body, &"wren_blade_heavy")


## The recorded sound of the weapon in hand for `moment`, or `fallback`.
func _weapon_sound(moment: StringName, fallback: StringName) -> StringName:
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var sound: StringName = WEAPON_SOUNDS.get(family, {}).get(moment, &"")
	return sound if _streams.has(sound) else fallback


## A light blow of the melee weapon; the heavy one lands with its own sound.
func _is_light_blade_blow() -> bool:
	var attack: AttackData = player.get(&"_attack")
	return (
		player.state == Player.State.ATTACK
		and attack != null
		and attack != player.get(&"_heavy_attack")
		and attack != player.get(&"_heavy_followup")
	)


func _on_charge_level(level: int) -> void:
	if level > 0:
		_play(_page, &"wren_charge_ready")


func _on_skill_used(id: StringName) -> void:
	_skill = SKILL_SOUNDS.get(id, &"")


func _on_tool_used(_slot: int, tool_data: QuickToolData) -> void:
	if tool_data.id == &"bait":
		_play(_body, &"wren_bait_drop")
	elif tool_data.id == &"smoke":
		_play(_body, &"wren_smoke_pot")
	elif tool_data.id == &"cucumber":
		_play(_body, &"wren_eat_cucumber")


## The step under Wren: the body she stands on, or else the ground of the land.
func _step(wading: bool) -> StringName:
	var step := step_for(_floor_name(), wading)
	var land := player.get_parent()
	if step == &"wren_step_grass" and land != null and land.has_method(&"ground_floor"):
		step = step_for(land.call(&"ground_floor", player.global_position), false)
	return step


## What the body under Wren says it is: its "floor" meta, or that of a parent,
## or else its own name.
func _floor_name() -> String:
	for i in player.get_slide_collision_count():
		var hit := player.get_slide_collision(i)
		var body := hit.get_collider() as Node
		if hit.get_normal().y > 0.6 and body != null:
			return floor_of(body)
	return ""


static func floor_of(body: Node) -> String:
	var node := body
	for level in 3:
		if node == null:
			break
		if node.has_meta(&"floor"):
			return String(node.get_meta(&"floor"))
		node = node.get_parent()
	return String(body.name)


func _play(out: AudioStreamPlayer, sound: StringName) -> void:
	out.stream = _streams[sound]
	out.play()


func _make_player() -> AudioStreamPlayer:
	var out := AudioStreamPlayer.new()
	out.bus = &"SFX"
	add_child(out)
	return out
