## The final, realistic Wren (D-071, D-076) shown in place of the old body, with only the
## moves made for them: standing, walk, run, jumps, roll, the two sword blows, vault, climb
## and pull-up.
##
## Gameplay stays where it was: Player owns speed, states and timing, and this node picks
## the clip and the second of it to show. The old body and its animator are hidden and
## stopped, never removed. Turn it on with the project setting [code]game/wren/realistic[/code].
## Clips and roads come from `tools/blender/wren/anima/al_gioco_nuovo.py`.
class_name RealWren
extends Node

const SETTING := "game/wren/realistic"
const FOLDER := "res://assets/art/3d/characters/wren/definitivo"
const SWORD := preload("res://src/resources/weapons/wren_sword.tres")
const DATA := preload("res://assets/art/3d/characters/wren/definitivo/wren_mosse.json")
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
const GESTURES: Array[StringName] = [&"Guarda", &"Giacca", &"Spalle"]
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
## Seconds without a blow before the sword goes back to its sheath.
const SHEATHE_AFTER := 3.0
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
}
## Degrees the point sinks in the loose fist when no blow is under way.
const LOWERED := 38.0
## Where the two rings of the sheath hang from the belt, in the space of the model at rest:
## the mouth is forward, the point back and a little out, clear of the leg.
const SHEATH_RING := Vector3(0.192, 0.985, 0.046)
const SHEATH_POINT := Vector3(0.12, -0.85, -0.53)

var player: Player
var model: Node3D
var skeleton: Skeleton3D
var tree: AnimationTree
## Clip shown now; empty while walking or running.
var clip: StringName = &"Fermo"

var _look: WrenMateriali
var _blend: InertialBlend
var _planter: FootPlanter
var _shot: AnimationNodeAnimation
var _hand_sword: Node3D
var _sheathed_sword: Node3D
var _faces: Array[MeshInstance3D] = []
var _phase := 0.0
var _still_time := 0.0
var _gesture: StringName
var _next_gesture := 0
var _state_time := 0.0
var _calm := 0.0
var _sword_grip: Transform3D
var _lowered := 0.0
var _air_time := 0.0
var _jump: StringName
var _jump_speed := 5.0
var _fall_from := 0.0
var _landing: StringName
var _landing_time := 0.0
var _last_second := 0.0


func _init(owner_player: Player) -> void:
	name = "RealWren"
	player = owner_player


static func enabled() -> bool:
	return ProjectSettings.get_setting(SETTING, false)


## The numbers of the moves this Wren has: timings of the clips, one sword, no slide or skid.
static func fit_stats(from: PlayerStats) -> PlayerStats:
	var out := from.duplicate() as PlayerStats
	var roll := clip_data(&"Capriola")
	var weapons: Array[Weapon] = [SWORD]
	out.melee_weapons = weapons
	out.stroll_speed = WALK_STRIDE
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
	return (DATA.data as Dictionary)[String(id)]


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
	var old := player.body
	model = (load(FOLDER + "/wren_intero.glb") as PackedScene).instantiate()
	model.name = "RealBody"
	model.transform = old.transform
	player.visual.add_child(model)
	old.visible = false
	var old_animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	if old_animator != null and old_animator.tree != null:
		old_animator.tree.active = false
		old_animator.process_mode = Node.PROCESS_MODE_DISABLED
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
	var sounds := player.get_node_or_null("PlayerSounds") as PlayerSounds
	if sounds != null:
		sounds.follow_feet(skeleton)


func _physics_process(delta: float) -> void:
	_state_time += delta
	model.position = player.body.position
	model.rotation = player.body.rotation
	var speed := Vector2(player.velocity.x, player.velocity.z).length()
	_watch_air(speed, delta)
	_step(speed, delta)
	var wanted := _choose(speed, delta)
	var second: float = wanted[1]
	if wanted[0] != clip or second < _last_second - 0.05 and clip in [&"Colpo_Leggero"]:
		clip = wanted[0]
		_blend.request(float(BLENDS.get(clip, BLEND)))
		if clip != &"":
			_shot.animation = StringName("real/" + clip)
	_last_second = second
	tree.set(&"parameters/pick/blend_amount", 0.0 if clip == &"" else 1.0)
	tree.set(&"parameters/shot_at/seek_request", second)
	var in_hand := player.weapon_drawn and not clip in [&"Colpo_Leggero", &"Colpo_Pesante"]
	tree.set(&"parameters/hand/blend_amount", 1.0 if in_hand else 0.0)
	_planter.active_weight = 1.0 if _planted() else 0.0
	_carry_sword(delta)


func _planted() -> bool:
	if player.state in [Player.State.DODGE, Player.State.ROLL]:
		_planter.drop()
		return false
	return _air_time < AIR_GRACE and player.state in [Player.State.MOVE, Player.State.LAND_HARD]


## Turns the cycle of walk and run by the metres really walked, so the feet do not slide.
func _step(speed: float, delta: float) -> void:
	var share := run_share(speed)
	var stride := lerpf(WALK_STRIDE, RUN_STRIDE, share)
	if speed < STILL:
		_phase = 0.0
	_phase = fposmod(_phase + speed * delta / stride, 1.0)
	tree.set(&"parameters/gait/blend_amount", share)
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
		Player.State.LAND_HARD:
			out = [&"Discesa", float(clip_data(&"Discesa")["arrivo"]) + _state_time]
		Player.State.HURT:
			out = [&"Salta", float(clip_data(&"Salta")["arrivo"]) + _state_time * 0.6]
		Player.State.DEAD:
			out = [&"Discesa", float(clip_data(&"Discesa")["arrivo"]) + minf(_state_time, 0.18)]
	return out if not out.is_empty() else _choose_free(speed, delta)


## In the air, landing, walking or standing.
func _choose_free(speed: float, delta: float) -> Array:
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
	_landing = &""
	_gesture = &""
	_still_time = 0.0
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
	var root := AnimationNodeBlendTree.new()
	_add_clip(root, &"walk", &"Cammina")
	_add_clip(root, &"run", &"Corre")
	_shot = _add_clip(root, &"shot", &"Fermo")
	_add_clip(root, &"grip", &"Colpo_Leggero")
	_join(root, &"gait", &"walk_at", &"run_at")
	_join(root, &"pick", &"gait", &"shot_at")
	var hand := _join(root, &"hand", &"pick", &"grip_at")
	hand.filter_enabled = true
	var base := String(clips.get_node(clips.root_node).get_path_to(skeleton))
	for bone in skeleton.get_bone_count():
		var bone_name := skeleton.get_bone_name(bone)
		if bone_name.ends_with(".R") and (".0" in bone_name) and not "DEF-toe" in bone_name:
			hand.set_filter_path(NodePath(base + ":" + bone_name), true)
	root.connect_node(&"output", 0, &"hand")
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
	_planter = FootPlanter.new()
	_planter.name = "FootPlanter"
	_planter.body = player
	skeleton.add_child(_planter)


func _mount_sword() -> void:
	var hand := BoneAttachment3D.new()
	hand.bone_name = "DEF-hand.R"
	skeleton.add_child(hand)
	var rows: Array = DATA.data["spada"]
	var basis := Basis(
		Vector3(rows[0][0], rows[1][0], rows[2][0]),
		Vector3(rows[0][1], rows[1][1], rows[2][1]),
		Vector3(rows[0][2], rows[1][2], rows[2][2])
	)
	var at_rest := Transform3D(basis, Vector3(rows[0][3], rows[1][3], rows[2][3]))
	var sword: PackedScene = load(FOLDER + "/spada/wpn_wren_sword.glb")
	_hand_sword = sword.instantiate()
	var rest := skeleton.get_bone_global_rest(skeleton.find_bone("DEF-hand.R"))
	_hand_sword.transform = rest.affine_inverse() * at_rest
	_sword_grip = _hand_sword.transform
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
	var turn := Basis(along.cross(out), along, out)
	var ring := sheath.find_child("RingSocket_0", true, false) as Node3D
	var mouth := SHEATH_RING - turn * ring.position
	var hips_rest := skeleton.get_bone_global_rest(skeleton.find_bone("DEF-hips"))
	sheath.transform = hips_rest.affine_inverse() * Transform3D(turn, mouth)
	hips.add_child(sheath)
	_sheathed_sword = sword.instantiate()
	(sheath.find_child("SwordSocket", true, false) as Node3D).add_child(_sheathed_sword)


## The sword is in the hand from the first blow until a while after the last.
func _carry_sword(delta: float) -> void:
	_calm = 0.0 if player.state == Player.State.ATTACK or player.is_in_combat() else _calm + delta
	if _calm > SHEATHE_AFTER and player.state == Player.State.MOVE:
		player.weapon_drawn = false
	var in_hand := player.weapon_drawn and not clip in [&"Climb_Up", &"Ledge_Pull"]
	_hand_sword.visible = in_hand
	_sheathed_sword.visible = not in_hand
	var blow := clip in [&"Colpo_Leggero", &"Colpo_Pesante"]
	_lowered = move_toward(_lowered, 0.0 if blow else 1.0, delta * (9.0 if blow else 3.0))
	_hand_sword.transform = _sword_grip
	var blade := _hand_sword.global_basis.y.normalized()
	var axis := blade.cross(Vector3.DOWN)
	if _lowered > 0.0 and axis.length() > 0.05:
		var turn := minf(deg_to_rad(LOWERED) * _lowered, blade.angle_to(Vector3.DOWN) * 0.7)
		_hand_sword.global_basis = Basis(axis.normalized(), turn) * _hand_sword.global_basis
