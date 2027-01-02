## The final, realistic Wren (D-071, D-076) shown in place of the old body, with only the
## moves made for them: standing, walk, run, jumps, roll, the two sword blows, vault, climb
## and pull-up.
##
## Gameplay stays where it was: Player owns speed, states and timing, and this node picks
## the clip and the second of it to show. The old body, its animator and the weapon models are
## not even loaded (Player._choose_body). Turn it on with the project setting
## [code]game/wren/realistic[/code].
## Clips and roads come from `tools/blender/wren/anima/al_gioco_nuovo.py`.
class_name RealWren
extends Node

const SETTING := "game/wren/realistic"
const FOLDER := "res://assets/art/3d/characters/wren/definitivo"
const SWORD := preload("res://src/resources/weapons/wren_sword.tres")
const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_mosse.json")
## Drawing and sheathing: for every frame the sheath from its place on the hips (turn, metres)
## and how far the sword is out of it. From `tools/blender/wren/anima/estrae.py`.
const DRAW_DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_spada.json")
## Picking something up: for every clip when the fingers close, when the thing is put away at the
## belt and where the finger tips close, from her feet (`tools/blender/wren/anima/raccogli.py`).
const PICK_DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_presa.json")
## Keeping low: the step, the wait, going down and getting up (`furtivo.py`, `furtivo_fermo.py`).
const LOW_DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_furtivo.json")
## Which shape of cloth and flesh goes with which bend (`16_gioco.py`).
const CORRECTIVES := preload("res://assets/art/3d/characters/wren/definitivo/wren_correttive.json")
const LOW_STEP := &"Furtivo"
const LOW_STILL := &"Furtivo_Fermo"
const LOW_DOWN := &"Furtivo_Scende"
const LOW_UP := &"Furtivo_Sale"
## Metres of one cycle of the low step: her pace comes from it, so the feet do not slide.
const LOW_STRIDE := 1.2
## Top of her hair while low, with a hand of air (m).
const LOW_HEIGHT := 1.4
## Where the low step begins from standing still: left foot planted ahead, right one leaving.
const LOW_START := 0.62
## The walk begins on the left foot, the low step on the right.
const LOW_SHIFT := 0.5
## Both hands on the crank of a machine, a fixed number of turns to the clip (manovella.py).
const CRANK := &"Manovella"
const PICK_LOW := &"Raccogli"
const PICK_HIGH := &"Prendi"
## The same with the sword in hand: the left takes, the right keeps the blade clear.
const WITH_SWORD := "_Spada"
## Seconds in which the hand is led onto the thing, and let go again.
const LEAD_IN := 0.4
const LEAD_OUT := 0.4
## A thing in her hand is drawn no longer than this (m).
const HANDFUL := 0.2
## Part of a blow after which its whoosh is heard: the one tuned on the blows in use.
const STRIKE_AT := 0.3875
const DRAW := &"Estrae"
## The same draw when danger is near: it ends on guard.
const DRAW_ON_GUARD := &"Estrae_Allerta"
const SHEATHE := &"Rinfodera"
## Bones that draw and sheathe: the legs go on with what they were doing.
const UPPER := [
	"spine",
	"neck",
	"head",
	"shoulder",
	"upper_arm",
	"forearm",
	"hand",
	"f_",
	"thumb",
	"elbow",
	"deltoid"
]
## How much faster she draws when a blow is waiting for the sword.
const HURRY := 1.5
## The model is a little taller than the one the sword was made for.
const SWORD_SCALE := 1.0594
const EYES := preload("res://assets/art/3d/characters/wren/definitivo/fermo_volto.json")
## Moves of WrenMoves -> clip here.
const TRAVERSAL := {
	&"vault_low": &"Vault_Low",
	&"vault_mid": &"Vault_Mid",
	&"vault_high": &"Vault_High",
	&"wall_climb": &"Climb_Up",
	&"climb": &"Climb_Up",
	&"ledge_pull": &"Ledge_Pull",
	&"ledge": &"Ledge_Pull",
}
const GESTURES: Array[StringName] = [&"Guarda", &"Spalle"]
## Metres of one cycle of walk and run, and the speeds between which one turns into the other.
const WALK_STRIDE := 1.408
const RUN_STRIDE := 3.4
const WALK_FULL := 1.8
const RUN_FULL := 5.2
const STILL := 0.15
## From this speed a jump is the long one.
const LONG_JUMP_SPEED := 3.5
## Last second of the long jump that belongs to the landing; there the run cycle begins.
const LONG_JUMP_END := 1.6
const FALL_SPEED := 7.0
const AIR_GRACE := 0.12
const GESTURE_AFTER := 7.0
## Seconds in which her arms leave a stance to sheathe, and reach one after drawing.
const ARMS_IN := 0.4
const ARMS_OUT := 0.35
## The arms leave what they were doing within this, to be on the hilt in time (s).
const ARMS_BLEND := 0.16
const BLEND := 0.25
const BLENDS := {
	&"Colpo_Leggero": 0.1,
	&"Colpo_Pesante": 0.14,
	&"Salta": 0.12,
	&"Salto_Lungo": 0.12,
	&"Capriola": 0.14,
	&"Vault_Low": 0.16,
	&"Vault_Mid": 0.16,
	&"Vault_High": 0.16,
	&"Climb_Up": 0.25,
	&"Ledge_Pull": 0.25,
	&"Furtivo_Scende": 0.15,
	&"Furtivo_Sale": 0.15,
	&"Furtivo_Fermo": 0.35,
	&"Allerta": 0.4,
	&"Calma": 0.4,
}
## Where the two rings of the sheath hang from the belt, in the space of the model at rest:
## the mouth is forward, the point back and a little out, clear of the leg.
const SHEATH_RING := Vector3(0.192, 0.985, 0.046)
const SHEATH_POINT := Vector3(0.12, -0.85, -0.53)
## The points of the sheath and of the blade, in their own axes, and the air they keep from the
## ground (m). Higher than NEAR_GROUND over her feet nobody asks where the ground is.
const SHEATH_TIP := Vector3(0.0, 0.7, 0.0)
const BLADE_TIP := Vector3(0.0, 0.754, 0.0)
const OFF_GROUND := 0.03
const NEAR_GROUND := 0.5

var player: Player
var model: Node3D
var skeleton: Skeleton3D
var tree: AnimationTree
## Clip shown now; empty while walking or running.
var clip: StringName = &"Fermo"
## How she stands with the sword in hand; danger near turns its `alert` on.
var stance: SwordStance

var _look: WrenMateriali
var _blend: InertialBlend
var _planter: FootPlanter
var _shot: AnimationNodeAnimation
var _sword_clip: AnimationNodeAnimation
var _hand_sword: Node3D
var _sheathed_sword: Node3D
var _sheath: Node3D
var _sheath_rest: Transform3D
var _hips_rest: Transform3D
var _seat: Transform3D
## DRAW, SHEATHE or nothing, its second, and the blow that waits for the sword.
var _sword_move: StringName
var _sword_time := 0.0
## The numbers of the clip that shows it.
var _sword_data := {}
## 1, or -1 when she changes her mind with the blade half out: the same move goes back.
var _sword_way := 1.0
var _arm_limits: Dictionary[int, float] = {}
## The second of it the arms are showing: the pose asked on a tick is seen on the next one.
var _shown_time := 0.0
var _waiting: StringName
## Drawn with its own key and not used yet: it stays out until she asks again.
var _kept_out := false
## The clip of what she is picking up, or nothing, its second and where the thing is.
var _pick: StringName
var _pick_time := 0.0
var _pick_at := Vector3.ZERO
var _picked: Node3D
var _picked_scale := Vector3.ONE
var _hands: RealHands
var _grip: SwordGrip
var _sheath_hand: SheathHand
var _faces: Array[MeshInstance3D] = []
var _phase := 0.0
var _still_time := 0.0
var _gesture: StringName
var _next_gesture := 0
var _state_time := 0.0
var _calm := 0.0
## Where the wrist brings the point, as in SwordGrip.
var _lowered := 0.0
var _air_time := 0.0
var _jump: StringName
var _jump_speed := 5.0
var _fall_from := 0.0
var _landing: StringName
var _landing_time := 0.0
var _last_second := 0.0
## Low or not on the last tick, and the second of going down or getting up; negative when done.
var _was_low := false
var _low_time := -1.0


func _init(owner_player: Player) -> void:
	name = "RealWren"
	player = owner_player
	stance = SwordStance.new(player)


static func enabled() -> bool:
	return ProjectSettings.get_setting(SETTING, false)


## The numbers of the moves this Wren has: timings of the clips, one sword, no slide or skid.
static func fit_stats(from: PlayerStats) -> PlayerStats:
	var out := from.duplicate() as PlayerStats
	var roll := clip_data(&"Capriola")
	var weapons: Array[Weapon] = [SWORD]
	out.melee_weapons = weapons
	out.stroll_speed = WALK_STRIDE
	out.crouch_speed = LOW_STRIDE / float(clip_data(LOW_STEP)["dura"])
	out.crouch_height = LOW_HEIGHT
	out.roll_time = roll["tempo"]
	out.roll_distance = roll["strada"]
	out.roll_iframes = 0.45
	out.dodge_time = out.roll_time
	out.dodge_distance = out.roll_distance
	out.dodge_iframes = out.roll_iframes
	out.still_dodge = 1.0
	out.attack_lunge = 1.0
	out.slide_time = 0.0
	out.skid_min_speed = INF
	out.hard_landing_time = 0.9
	out.ledge_time = 1.0
	return out


static func clip_data(id: StringName) -> Dictionary:
	var all := DATA.data as Dictionary
	for other: JSON in [DRAW_DATA, PICK_DATA, LOW_DATA, SwordStance.DATA]:
		if not all.has(String(id)):
			all = other.data
	return all[String(id)]


## The clip that takes a thing `height` metres over her feet. Pure.
static func pick_clip(height: float, armed: bool) -> StringName:
	var out := PICK_HIGH if height > PickUp.TABLE else PICK_LOW
	return StringName(out + WITH_SWORD) if armed else out


## How much the hand is led onto the thing at `second` of a clip that closes at `closes`. Pure.
static func pick_lead(second: float, closes: float) -> float:
	var out := smoothstep(closes - LEAD_IN, closes - 0.03, second)
	return out * (1.0 - smoothstep(closes + 0.08, closes + 0.08 + LEAD_OUT, second))


## True while the blade is still, or again, in the sheath at [param second]. Pure.
static func is_sheathed_at(move: StringName, data: Dictionary, second: float) -> bool:
	var span: Array = data["dentro"]
	return second <= float(span[1]) if move == DRAW else second >= float(span[0])


## Silences the commands whose move this Wren does not have yet.
static func mute(input: PlayerInput) -> void:
	input.block_held = false
	input.block_pressed = false
	input.attack_heavy_held = false
	input.sling_pressed = false
	input.sling_held = false
	input.sling_ammo_pressed = false
	input.switch_weapon_pressed = false
	input.passage_pressed = false
	input.skill_slot = -1
	input.tool_pressed = -1
	input.bow_pressed = false


## Second of a jump clip for the vertical speed [param rise] (m/s, up). Pure.
static func air_second(data: Dictionary, rise: float, start_speed: float) -> float:
	var part := 0.5 * (1.0 - rise / start_speed)
	if rise < 0.0:
		part = 0.5 + 0.5 * minf(-rise / (start_speed * 1.265), 1.0)
	return lerpf(data["stacco"], data["arrivo"], clampf(part, 0.0, 1.0))


## How much of the run is in the step at [param speed] m/s, 0 to 1. Pure.
static func run_share(speed: float) -> float:
	return clampf((speed - WALK_FULL) / (RUN_FULL - WALK_FULL), 0.0, 1.0)


func _ready() -> void:
	model = (load(FOLDER + "/wren_intero.glb") as PackedScene).instantiate()
	model.name = "RealBody"
	model.transform = player.body.transform
	player.visual.add_child(model)
	skeleton = model.find_children("*", "Skeleton3D", true, false)[0]
	_look = WrenMateriali.new(FOLDER)
	_look.vesti(model)
	_build_tree()
	_add_modifiers()
	_mount_sword()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if mesh.get_blend_shape_count() > 0:
			_faces.append(mesh)
	player.state_changed.connect(_on_state_changed)
	player.weapon_drawn_changed.connect(_on_weapon_drawn_changed)
	var sounds := player.get_node_or_null("PlayerSounds") as PlayerSounds
	if sounds != null:
		sounds.follow_feet(skeleton)


func _physics_process(delta: float) -> void:
	_state_time += delta
	_run_sword(delta)
	_run_pick(delta)
	_hands.work(player.state == Player.State.WORK and player.work.is_held, delta)
	model.position = player.body.position
	model.rotation = player.body.rotation
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	_watch_air(speed, delta)
	_watch_low(speed, delta)
	_step(speed, delta)
	var wanted := _choose(speed, delta)
	var second: float = wanted[1]
	if wanted[0] != clip or second < _last_second - 0.05 and clip in [&"Colpo_Leggero"]:
		# A step ends where its stance begins: nothing to blend, and the arms may be drawing.
		if not SwordStance.follows(clip, wanted[0]):
			_blend.request(float(BLENDS.get(wanted[0], BLEND)))
		clip = wanted[0]
		if clip != &"":
			_shot.animation = StringName(_library_of(clip) + clip)
	_last_second = second
	tree.set(&"parameters/pick/blend_amount", 0.0 if clip == &"" else 1.0)
	tree.set(&"parameters/shot_at/seek_request", second)
	var in_hand := player.weapon_drawn and not clip in [&"Colpo_Leggero", &"Colpo_Pesante"]
	tree.set(&"parameters/hand/blend_amount", 1.0 if in_hand else 0.0)
	tree.set(&"parameters/arms/blend_amount", _arms_share())
	tree.set(&"parameters/sword_at/seek_request", _sword_time)
	_planter.active_weight = 1.0 if _planted() else 0.0
	_carry_sword(delta)


static func _library_of(id: StringName) -> String:
	if (PICK_DATA.data as Dictionary).has(String(id)):
		return "take/"
	if SwordStance.has_clip(id):
		return "stand/"
	return "low/" if (LOW_DATA.data as Dictionary).has(String(id)) else "real/"


func _planted() -> bool:
	if player.state in [Player.State.DODGE, Player.State.ROLL]:
		_planter.drop()
		return false
	return _air_time < AIR_GRACE and player.state in [Player.State.MOVE, Player.State.LAND_HARD]


## Going down and getting up: still, with their own move; walking, from step to step.
func _watch_low(speed: float, delta: float) -> void:
	var low := player.crouch.is_low
	if low != _was_low:
		_was_low = low
		_still_time = 0.0
		_gesture = &""
		_phase = fposmod(_phase + LOW_SHIFT, 1.0)
		_low_time = low_turn(_low_time, clip_data(LOW_DOWN if low else LOW_UP)["dura"])
		if speed > STILL:
			_blend.request(BLENDS[LOW_STILL])
	elif _low_time >= 0.0:
		_low_time += delta
	var ends := float(clip_data(LOW_DOWN if low else LOW_UP)["dura"])
	if speed > STILL or _low_time >= ends or player.state != Player.State.MOVE:
		_low_time = -1.0


## Second at which going down or getting up begins: halfway through the other one it starts
## from the same height. Pure.
static func low_turn(second: float, lasts: float) -> float:
	return 0.0 if second < 0.0 else clampf(lasts - second, 0.0, lasts)


## Turns the cycle of walk and run by the metres really walked, so the feet do not slide.
func _step(speed: float, delta: float) -> void:
	var share := run_share(speed)
	var stride := lerpf(WALK_STRIDE, RUN_STRIDE, share)
	if player.crouch.is_low:
		stride = LOW_STRIDE
	if speed < STILL:
		_phase = LOW_START if player.crouch.is_low else 0.0
	_phase = fposmod(_phase + speed * delta / stride, 1.0)
	tree.set(&"parameters/gait/blend_amount", share)
	tree.set(&"parameters/low/blend_amount", 1.0 if player.crouch.is_low else 0.0)
	tree.set(&"parameters/sneak_at/seek_request", _phase * float(clip_data(LOW_STEP)["dura"]))
	tree.set(&"parameters/walk_at/seek_request", _phase * 64.0 / 60.0)
	tree.set(&"parameters/run_at/seek_request", _phase * 34.0 / 60.0)


func _watch_air(speed: float, delta: float) -> void:
	if player.is_on_floor() or player.state != Player.State.MOVE:
		if _air_time >= AIR_GRACE or _jump != &"":
			_land(speed)
		_air_time = 0.0
		_jump = &""
		_fall_from = player.global_position.y
		return
	if _air_time == 0.0 and player.velocity.y > 1.0:
		_jump = &"Salto_Lungo" if speed > LONG_JUMP_SPEED else &"Salta"
		_jump_speed = player.velocity.y
	_air_time += delta
	_fall_from = maxf(_fall_from, player.global_position.y)


func _land(speed: float) -> void:
	_landing = &""
	if player.state != Player.State.MOVE:
		return
	if _jump == &"Salto_Lungo" and speed > LONG_JUMP_SPEED:
		_landing = &"Salto_Lungo"
	elif speed < 0.5:
		_landing = &"Discesa" if _fall_from - player.global_position.y > 1.5 else &"Salta"
	if _landing != &"":
		_landing_time = clip_data(_landing)["arrivo"]


## The clip and the second of it to show; an empty clip is the walk and run cycle.
func _choose(speed: float, delta: float) -> Array:
	var out: Array = []
	match player.state:
		Player.State.DODGE, Player.State.ROLL:
			out = [&"Capriola", _state_time]
		Player.State.ATTACK:
			var blow := &"Colpo_Pesante" if player._attack.heavy else &"Colpo_Leggero"
			out = [blow, player._state_time]
		Player.State.VAULT, Player.State.LEDGE, Player.State.CLIMB:
			out = _choose_traversal()
		Player.State.WORK:
			var data := clip_data(CRANK)
			var turns := float(data["giri"])
			var part := fposmod(player.work.angle / TAU, turns) / turns
			out = [CRANK, part * float(data["dura"])]
		Player.State.LAND_HARD:
			out = [&"Discesa", float(clip_data(&"Discesa")["arrivo"]) + _state_time]
		Player.State.HURT:
			out = [&"Salta", float(clip_data(&"Salta")["arrivo"]) + _state_time * 0.6]
		Player.State.DEAD:
			out = [&"Discesa", float(clip_data(&"Discesa")["arrivo"]) + minf(_state_time, 0.18)]
	return out if not out.is_empty() else _choose_free(speed, delta)


## In the air, landing, walking or standing.
func _choose_free(speed: float, delta: float) -> Array:
	if _pick != &"":
		return [_pick, _pick_time]
	if _jump != &"":
		return [_jump, air_second(clip_data(_jump), player.velocity.y, _jump_speed)]
	if _air_time >= AIR_GRACE:
		return [&"Discesa", air_second(clip_data(&"Discesa"), player.velocity.y, FALL_SPEED)]
	if _landing != &"":
		_landing_time += delta
		if _landing_goes_on(speed):
			return [_landing, _landing_time]
		_landing = &""
	if speed > STILL:
		_still_time = 0.0
		_gesture = &""
		stance.leave()
		return [&"", 0.0]
	return _stand(delta)


func _landing_goes_on(speed: float) -> bool:
	if _landing == &"Salto_Lungo":
		if _landing_time < LONG_JUMP_END:
			return speed > LONG_JUMP_SPEED
		_phase = 0.0
		return false
	return speed < 0.5 and _landing_time < float(clip_data(_landing)["dura"])


func _choose_traversal() -> Array:
	var move := player.traversal.clip_state()
	var second := player.traversal.clip_time()
	if move == &"ledge":  # off a ladder: only the last part, from hands on the edge to standing
		second = lerpf(1.7, 2.9, clampf(_state_time / player.stats.ledge_time, 0.0, 1.0))
	elif move == &"climb":
		second = fposmod(player.global_position.y / float(clip_data(&"Climb_Up")["passo"]), 1.0)
		second *= 1.4
	return [TRAVERSAL.get(move, &"Ledge_Pull"), second]


## Breath and weight; now and then a gesture, never twice the same in a row.
func _stand(delta: float) -> Array:
	_still_time += delta
	if _low_time >= 0.0 or player.crouch.is_low:
		stance.leave()
	if _low_time >= 0.0:
		return [LOW_DOWN if player.crouch.is_low else LOW_UP, _low_time]
	if player.crouch.is_low:
		return [LOW_STILL, fposmod(_still_time, float(clip_data(LOW_STILL)["dura"]))]
	var standing := stance.advance(delta)
	if not standing.is_empty():
		_still_time = 0.0
		_gesture = &""
		return standing
	if _gesture == &"" and _still_time > GESTURE_AFTER and not player.weapon_drawn:
		_gesture = GESTURES[_next_gesture]
		_next_gesture = (_next_gesture + 1) % GESTURES.size()
		_still_time = 0.0
	if _gesture != &"":
		if _still_time < float(clip_data(_gesture)["dura"]):
			return [_gesture, _still_time]
		_gesture = &""
	return [&"Fermo", fposmod(_still_time, 16.0)]


func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return
	var values: Array = EYES.data["valori"]
	var at := int(Time.get_ticks_msec() * 0.06) % values.size()
	for face in _faces:
		for shape: StringName in [&"eyeBlinkLeft", &"eyeBlinkRight"]:
			var index := face.find_blend_shape_by_name(shape)
			if index >= 0 and face.visible:
				face.set_blend_shape_value(index, values[at][0])
	_look.segui(camera.global_position.distance_to(player.global_position + Vector3.UP * 1.65))


func _on_state_changed(_state: Player.State) -> void:
	_state_time = 0.0
	if player.state != Player.State.MOVE:
		_end_pick()
		_waiting = &""
		_end_sword()
	_landing = &""
	_gesture = &""
	_still_time = 0.0
	stance.leave()
	if player.state == Player.State.DODGE:
		player.visual.rotation.y = MovementMath.yaw_of(player._dodge_dir)


func _build_tree() -> void:
	var pack := (load(FOLDER + "/wren_mosse.glb") as PackedScene).instantiate()
	var source := pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var clips := AnimationPlayer.new()
	clips.name = "Clips"
	model.add_child(clips)
	clips.root_node = clips.get_path_to(skeleton.get_parent().get_parent())
	clips.add_animation_library(&"real", source.get_animation_library(&""))
	pack.free()
	pack = (load(FOLDER + "/wren_spada.glb") as PackedScene).instantiate()
	source = pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	clips.add_animation_library(&"sword", source.get_animation_library(&""))
	pack.free()
	pack = (load(FOLDER + "/wren_presa.glb") as PackedScene).instantiate()
	source = pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	clips.add_animation_library(&"take", source.get_animation_library(&""))
	pack.free()
	pack = (load(FOLDER + "/wren_furtivo.glb") as PackedScene).instantiate()
	source = pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	clips.add_animation_library(&"low", source.get_animation_library(&""))
	pack.free()
	pack = (load(FOLDER + "/wren_attesa.glb") as PackedScene).instantiate()
	source = pack.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	clips.add_animation_library(&"stand", source.get_animation_library(&""))
	pack.free()
	var root := AnimationNodeBlendTree.new()
	_add_clip(root, &"walk", &"Cammina")
	_add_clip(root, &"run", &"Corre")
	_shot = _add_clip(root, &"shot", &"Fermo")
	_add_clip(root, &"grip", &"Colpo_Leggero")
	_join(root, &"gait", &"walk_at", &"run_at")
	_add_clip(root, &"sneak", &"Fermo").animation = StringName("low/" + LOW_STEP)
	_join(root, &"low", &"gait", &"sneak_at")
	_join(root, &"pick", &"low", &"shot_at")
	var hand := _join(root, &"hand", &"pick", &"grip_at")
	hand.filter_enabled = true
	var base := String(clips.get_node(clips.root_node).get_path_to(skeleton))
	for bone in skeleton.get_bone_count():
		var bone_name := skeleton.get_bone_name(bone)
		if bone_name.ends_with(".R") and (".0" in bone_name) and not "DEF-toe" in bone_name:
			hand.set_filter_path(NodePath(base + ":" + bone_name), true)
	_sword_clip = _add_clip(root, &"sword", &"Fermo")
	_sword_clip.animation = StringName("sword/" + DRAW)
	var arms := _join(root, &"arms", &"hand", &"sword_at")
	arms.filter_enabled = true
	for bone in skeleton.get_bone_count():
		var bone_name := skeleton.get_bone_name(bone)
		if UPPER.any(func(part: String) -> bool: return bone_name.begins_with("DEF-" + part)):
			arms.set_filter_path(NodePath(base + ":" + bone_name), true)
			_arm_limits[bone] = ARMS_BLEND
	root.connect_node(&"output", 0, &"arms")
	tree = AnimationTree.new()
	tree.name = "RealTree"
	tree.tree_root = root
	model.add_child(tree)
	tree.anim_player = tree.get_path_to(clips)
	tree.root_node = tree.get_path_to(clips.get_node(clips.root_node))
	tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_PHYSICS
	tree.active = true
	tree.set(&"parameters/grip_at/seek_request", 0.0)


func _add_clip(
	root: AnimationNodeBlendTree, id: StringName, what: StringName
) -> AnimationNodeAnimation:
	var node := AnimationNodeAnimation.new()
	node.animation = StringName("real/" + what)
	var at := StringName(id + "_at")
	root.add_node(id, node)
	root.add_node(at, AnimationNodeTimeSeek.new())
	root.connect_node(at, 0, id)
	return node


func _join(
	root: AnimationNodeBlendTree, id: StringName, first: StringName, second: StringName
) -> AnimationNodeBlend2:
	var node := AnimationNodeBlend2.new()
	root.add_node(id, node)
	root.connect_node(id, 0, first)
	root.connect_node(id, 1, second)
	return node


func _add_modifiers() -> void:
	skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_PHYSICS
	_blend = InertialBlend.new()
	_blend.name = "InertialBlend"
	_blend.mixer = tree
	skeleton.add_child(_blend)
	skeleton.add_child(stance.feet)
	_planter = FootPlanter.new()
	_planter.name = "FootPlanter"
	_planter.body = player
	skeleton.add_child(_planter)
	_hands = RealHands.new()
	_hands.name = "RealHands"
	_hands.player = player
	_hands.fit(clip_data(CRANK)["prese"])
	skeleton.add_child(_hands)
	_grip = SwordGrip.new()
	_grip.name = "SwordGrip"
	skeleton.add_child(_grip)
	_sheath_hand = SheathHand.new()
	_sheath_hand.name = "SheathHand"
	skeleton.add_child(_sheath_hand)
	# Last: they round the joints of whatever pose the others have left.
	LimbHelpers.attach(skeleton)
	LimbCorrectives.attach(skeleton, CORRECTIVES.data)
	var clips := model.get_node("Clips") as AnimationPlayer
	_hands.right_fist = _fist(clips.get_animation(&"real/Colpo_Leggero"), 0.0, ".R")
	_hands.left_fist = _fist(clips.get_animation(&"sword/Rinfodera"), 0.8, ".L")


## The finger rotations of one hand at `second` of `clip`.
static func _fist(
	clip: Animation, second: float, side: String
) -> Dictionary[StringName, Quaternion]:
	var out: Dictionary[StringName, Quaternion] = {}
	for track in clip.get_track_count():
		var bone := String(clip.track_get_path(track).get_concatenated_subnames())
		var finger := bone.begins_with("DEF-f_") or bone.begins_with("DEF-thumb")
		if (
			finger
			and bone.ends_with(side)
			and clip.track_get_type(track) == Animation.TYPE_ROTATION_3D
		):
			out[StringName(bone)] = clip.rotation_track_interpolate(track, second)
	return out


func _mount_sword() -> void:
	var hand := BoneAttachment3D.new()
	hand.bone_name = "DEF-hand.R"
	skeleton.add_child(hand)
	var sword: PackedScene = load(FOLDER + "/spada/wpn_wren_sword.glb")
	_hand_sword = sword.instantiate()
	_hand_sword.transform = _grip.sword
	hand.add_child(_hand_sword)
	# The trail and the effects follow the pivot, which points along -Z.
	player.weapon_pivot.visible = false
	player.weapon_pivot.reparent(_hand_sword, false)
	player.weapon_pivot.transform = Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3.ZERO)
	var hips := BoneAttachment3D.new()
	hips.bone_name = "DEF-hips"
	skeleton.add_child(hips)
	var sheath: Node3D = (
		(load(FOLDER + "/spada/wpn_wren_scabbard.glb") as PackedScene).instantiate()
	)
	var along := SHEATH_POINT.normalized()
	var out := Vector3.RIGHT.slide(along).normalized()
	var turn := Basis(along.cross(out), along, out).scaled(Vector3.ONE * SWORD_SCALE)
	var ring := sheath.find_child("RingSocket_0", true, false) as Node3D
	var mouth := SHEATH_RING - turn * ring.position
	var hips_rest := skeleton.get_bone_global_rest(skeleton.find_bone("DEF-hips"))
	_sheath = sheath
	_hips_rest = hips_rest.affine_inverse()
	_sheath_rest = _hips_rest * Transform3D(turn, mouth)
	sheath.transform = _sheath_rest
	hips.add_child(sheath)
	_sheathed_sword = sword.instantiate()
	# Two edges: it sits the way round in which the wrist can take it.
	_seat = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	_sheathed_sword.transform = _seat
	(sheath.find_child("SwordSocket", true, false) as Node3D).add_child(_sheathed_sword)


## How far from a thing at `at` she stands to take it (m).
func pick_distance(at: Vector3) -> float:
	var spot := _pick_spot(pick_clip(at.y - player.global_position.y, player.weapon_drawn))
	return Vector2(spot.x, spot.z).length()


## Turns to the thing at `at` and bends or reaches for it.
func start_pick(at: Vector3) -> void:
	_pick = pick_clip(at.y - player.global_position.y, player.weapon_drawn)
	_pick_time = 0.0
	_pick_at = at
	_gesture = &""
	_landing = &""
	_hands.goal = at
	_hands.with_left = clip_data(_pick)["mano"] == "L"


func is_picking() -> bool:
	return _pick != &""


func is_moving_sword() -> bool:
	return _sword_move != &""


## True once the fingers are closed on the thing.
func has_closed() -> bool:
	return _pick != &"" and _pick_time >= float(clip_data(_pick)["presa"])


## True once the thing is at her belt: from here on she may walk away.
func has_put_away() -> bool:
	return _pick != &"" and _pick_time >= float(clip_data(_pick)["riposto"])


## Shows a copy of `thing` in the hand that took it, until it is put away.
func hold_picked(thing: Node3D) -> void:
	_drop_picked()
	var side := "L" if _hands.with_left else "R"
	var hand := BoneAttachment3D.new()
	hand.bone_name = "DEF-hand." + side
	skeleton.add_child(hand)
	var copy := thing.duplicate(0) as Node3D
	var box := AABB()
	for mesh: MeshInstance3D in copy.find_children("*", "MeshInstance3D", true, false):
		if mesh.mesh != null:
			box = box.merge(mesh.mesh.get_aabb())
	if copy is MeshInstance3D:
		box = box.merge((copy as MeshInstance3D).mesh.get_aabb())
	var size := box.get_longest_axis_size() * thing.global_basis.get_scale().x
	var share := minf(1.0, HANDFUL / maxf(size, 0.01))
	copy.visible = true
	hand.add_child(copy)
	hand.force_update_transform()
	copy.global_basis = thing.global_basis.scaled(Vector3.ONE * share)
	copy.position = RealHands.finger_tips(skeleton, _hands.with_left) * 0.85
	hand.reset_physics_interpolation()
	_picked = hand
	_picked_scale = copy.scale


func _run_pick(delta: float) -> void:
	_hands.lead = 0.0
	if _pick == &"":
		return
	var data := clip_data(_pick)
	_pick_time += delta
	var walks_off := has_put_away() and player.input.move.length() > 0.1
	if _pick_time >= float(data["dura"]) or walks_off or not player.is_on_floor():
		_end_pick()
		return
	_hands.lead = pick_lead(_pick_time, data["presa"])
	# Her side of the taking hand comes in front of the thing.
	var spot := _pick_spot(_pick)
	var to := _pick_at - player.global_position
	if Vector2(to.x, to.z).length() > 0.1 and _pick_time < float(data["presa"]):
		var yaw := MovementMath.yaw_of(to) + atan2(spot.x, -spot.z)
		var share := 1.0 - exp(-14.0 * delta)
		player.visual.rotation.y = lerp_angle(player.visual.rotation.y, yaw, share)
	var stowing := float(data["riposto"]) - _pick_time
	if _picked != null and stowing < 0.12:
		if stowing <= 0.0:
			_drop_picked()
		else:
			(_picked.get_child(0) as Node3D).scale = _picked_scale * maxf(stowing / 0.12, 0.05)


## Where the finger tips close, in the space of the player: x right, -z ahead.
func _pick_spot(id: StringName) -> Vector3:
	var spot: Array = clip_data(id)["punto"]
	return player.body.basis * Vector3(spot[0], spot[1], spot[2])


func _end_pick() -> void:
	_drop_picked()
	_pick = &""
	_hands.lead = 0.0


func _drop_picked() -> void:
	if _picked != null:
		_picked.queue_free()
		_picked = null


## A blow asked with the sword in its sheath waits until the blade is out. Called by the
## player on every tick, after the buffered presses.
func hold_blow(input: PlayerInput) -> void:
	var ready_to_strike := player.weapon_drawn and _sword_move == &""
	if _sword_move == DRAW:
		ready_to_strike = _sword_way > 0.0 and _sword_time >= float(_sword_data["colpo"])
	elif _sword_move == SHEATHE:
		ready_to_strike = _sword_way < 0.0 and _sword_time <= float(_sword_data["colpo"])
	if _waiting != &"" and ready_to_strike and player.is_on_floor():
		input.attack_light_pressed = _waiting == &"light"
		input.attack_heavy_pressed = _waiting == &"heavy"
		_waiting = &""
		return
	if ready_to_strike or not (input.attack_light_pressed or input.attack_heavy_pressed):
		return
	if player.state == Player.State.MOVE:
		_waiting = &"light" if input.attack_light_pressed else &"heavy"
		player.weapon_drawn = true
		_kept_out = false
	if player.state in [Player.State.MOVE, Player.State.DODGE]:
		input.attack_light_pressed = false
		input.attack_heavy_pressed = false


## Starts the move that brings the sword where the player wants it, from where it is now.
func _on_weapon_drawn_changed(drawn: bool) -> void:
	_calm = 0.0
	_kept_out = drawn and _waiting == &""
	if player.state != Player.State.MOVE:
		_end_sword()
		return
	var wanted := DRAW if drawn else SHEATHE
	if _sword_move != &"":
		var span: Array = _sword_data["dentro"]
		if _sword_time < float(span[0]):  # not begun yet: the sword is already where she wants it
			_end_sword()
			return
		if _sword_time <= float(span[1]):
			_sword_way = 1.0 if wanted == _sword_move else -1.0
			return
	var shown := DRAW_ON_GUARD if drawn and stance.is_on_guard() else wanted
	_sword_move = wanted
	_sword_way = 1.0
	_sword_data = clip_data(shown)
	_sword_time = 0.0
	_shown_time = 0.0
	_sword_clip.animation = StringName("sword/" + shown)
	_blend.limits = _arm_limits
	_blend.request(ARMS_BLEND)


## Seconds until the blade rings on the sheath: halfway out, or home.
func sword_wait(drawn: bool) -> float:
	if player.state != Player.State.MOVE:
		return 0.0
	if _sword_way < 0.0 and _sword_move != &"":  # the blade goes back where it came from
		return maxf(_sword_time - float(_sword_data["dentro"][0]), 0.0)
	var data := clip_data(DRAW if drawn else SHEATHE)
	var span: Array = data["dentro"]
	if not drawn:
		return float(span[1])
	return lerpf(span[0], span[1], 0.6) / (HURRY if _waiting != &"" else 1.0)


func _end_sword() -> void:
	if _sword_move == &"":
		return
	_sword_move = &""
	_blend.limits = {}
	_blend.request(0.2)


func _run_sword(delta: float) -> void:
	if _sword_move == &"":
		return
	_shown_time = _sword_time
	_sword_time += delta * _sword_way * (HURRY if _waiting != &"" else 1.0)
	if _sword_time >= float(_sword_data["dura"]) or _sword_time <= 0.0:
		_end_sword()


## How much of her arms belongs to drawing and sheathing: they come out of a stance and end in
## one little by little.
func _arms_share() -> float:
	if _sword_move == &"":
		return 0.0
	if _sword_move == SHEATHE:
		return smoothstep(0.0, ARMS_IN, _sword_time)
	var left := float(_sword_data["dura"]) - _sword_time
	return 1.0 if _waiting != &"" else smoothstep(0.0, ARMS_OUT, left)


## The sword is in the hand from the draw until a while after the last blow.
func _carry_sword(delta: float) -> void:
	var busy := player.state == Player.State.ATTACK
	if busy:
		_kept_out = false
	stance.watch(busy, delta)
	# The wait for the sheath begins when she is at ease again.
	var waits := busy or _pick != &"" or _kept_out or stance.is_on_guard() or stance.step != &""
	_calm = 0.0 if waits else _calm + delta
	if (
		_calm > player.stats.sword_sheathe_time
		and player.state == Player.State.MOVE
		and player.is_on_floor()
	):
		player.weapon_drawn = false
	var in_hand := player.weapon_drawn and not clip in [&"Climb_Up", &"Ledge_Pull"]
	if _sword_move != &"":
		in_hand = not is_sheathed_at(_sword_move, _sword_data, _shown_time)
	_hand_sword.visible = in_hand
	_sheathed_sword.visible = not in_hand
	_place_sheath(delta)
	var near := _sword_move != &"" or _library_of(clip) == "stand/"
	_sheath_hand.sheath = _sheath.transform
	_sheath_hand.hold_share = move_toward(
		_sheath_hand.hold_share, 1.0 if near else 0.0, delta * 8.0
	)
	var blow := clip in [&"Colpo_Leggero", &"Colpo_Pesante"]
	# Low, the hand is at the knee: a lowered point would go into the ground.
	var raised := player.crouch.is_low
	raised = raised or _pick == StringName(PICK_LOW + WITH_SWORD) and not has_put_away()
	# These clips carry the arm that goes with the hold.
	var made := blow or _sword_move == SHEATHE or _library_of(clip) == "stand/"
	if _sword_move == DRAW and not made:
		made = _sword_time < float(_sword_data["dura"]) - 0.25
	var wanted := 0.0 if made else (-1.0 if raised else 1.0)
	_lowered = move_toward(_lowered, wanted, delta * (9.0 if blow else 4.0))
	_hand_sword.transform = _grip.sword
	_grip.lowered = _lowered
	_grip.held = 1.0 if in_hand or _sword_move != &"" else 0.0
	if in_hand and not blow:
		_keep_off_ground(_hand_sword, BLADE_TIP)


## Tilts `thing` up around where it is held, as the ground does to a sheath when she kneels.
func _keep_off_ground(thing: Node3D, tip: Vector3) -> void:
	var at := thing.global_position
	var end := thing.global_transform * tip
	var feet := player.global_position.y
	if end.y > feet + NEAR_GROUND or not player.is_on_floor():
		return
	var ground := player.traversal.ground_height(end, feet + NEAR_GROUND, feet)
	thing.global_basis = RealHands.lift(end - at, ground + OFF_GROUND - at.y) * thing.global_basis


## How the sheath hangs from the hips: on guard the thigh pushes it out.
func _sheath_hang() -> Transform3D:
	var hang := stance.sheath()
	if hang.is_empty():
		return _sheath_rest
	var turn := Basis(Quaternion(hang[0], hang[1], hang[2], hang[3]).normalized())
	var mouth := Vector3(hang[4], hang[5], hang[6])
	return _hips_rest * Transform3D(turn.scaled(Vector3.ONE * SWORD_SCALE), mouth)


## The left hand tilts the sheath, and the blade slides along it.
func _place_sheath(delta: float) -> void:
	if _sword_move == &"":
		_sheathed_sword.transform = _seat
		var share := 1.0 - exp(-12.0 * delta)
		_sheath.transform = _sheath.transform.interpolate_with(_sheath_hang(), share)
		_keep_off_ground(_sheath, SHEATH_TIP)
		return
	var frames: Array = _sword_data["fodero"]
	var at := clampf(_shown_time * 60.0, 0.0, frames.size() - 1.0)
	var a: Array = frames[floori(at)]
	var b: Array = frames[ceili(at)]
	var part := at - floorf(at)
	var turn := Quaternion(a[0], a[1], a[2], a[3]).slerp(Quaternion(b[0], b[1], b[2], b[3]), part)
	var mouth := Vector3(a[4], a[5], a[6]).lerp(Vector3(b[4], b[5], b[6]), part)
	var basis := Basis(turn).scaled(Vector3.ONE * SWORD_SCALE)
	# On guard it hangs further out: sheathing from there, it comes back little by little.
	var share := maxf(1.0 - exp(-12.0 * delta), smoothstep(0.3, 0.5, _sword_time))
	share = 1.0 if _sword_move == DRAW else share
	_sheath.transform = _sheath.transform.interpolate_with(
		_hips_rest * Transform3D(basis, mouth), share
	)
	var out := lerpf(a[7], b[7], part) / SWORD_SCALE
	_sheathed_sword.transform = Transform3D(_seat.basis, Vector3.DOWN * out)
