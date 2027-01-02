## Shows what Wren carries and wears on the animated body.
##
## The active melee weapon rides in the hand mount (the WeaponPivot under
## HandR/PoleSocket), the other melee weapons hang on the back and the ranged
## weapon on the hip. An Outfit swaps the body's colours and attaches its
## accessories to bones. Slots are BoneAttachment3D nodes made on demand.
class_name EquipmentRig
extends Node

## Group of accessory models, so they can be cleared on outfit change.
const FLAT_META := &"stow_flat"
## Set on a stowed blade: hilt up over the right shoulder, where the hand draws it.
const HILT_UP_META := &"stow_hilt_up"
## How far a flipped blade slides up its own diagonal to cross the same back.
const HILT_UP_SHIFT := Vector3(-0.5, 0.866, 0.0) * 0.56
const LIFT_META := &"stow_lift"
const OFFSET_META := &"stow_offset"
const PAIR_META := &"stow_pair"
## The second of two twin tools rides mirrored across the spine, this far over the first (m).
const PAIR_LIFT := 0.035
## How fast the carrying arm takes over from the clip, and lets go, per second.
const CARRY_EASE := 4.0
## A blade's point halfway between the back and the hand: out to the right and up.
const BLADE_PASS := Vector3(0.6, 0.75, -0.3)
const ACCESSORY_GROUP := &"equipment_accessory"
## Group of the quick-tool model held during the gesture.
const QUICK_TOOL_GROUP := &"quick_tool_visual"
## The sling while it is held in the hand to aim.
const SLING_HAND_GROUP := &"sling_hand_visual"
## Mesh of the shot lying in the pouch, in a weapon's `hand_scene`.
const SLING_STONE := "Stone"
## The quiver on the hip while Wren carries a bow.
const QUIVER_GROUP := &"quiver_visual"
## Prefix of the BoneAttachment3D nodes this rig creates.
const SLOT_PREFIX := "Equip_"
## Name of the dressed-body mesh an outfit with a body_scene adds to the skeleton.
const OUTFIT_BODY := "OutfitBody"

## Player whose weapon_changed drives the weapon models. Optional in tests.
@export var player: Player
## The old body's bones. Null with the realistic Wren, who wears and carries her own things:
## then this rig shows nothing, loads nothing, and only gives the weapon its sounds.
@export var skeleton: Skeleton3D
## Node that holds the active weapon (grip at origin, forward -Z).
@export var hand_mount: Node3D
## Placeholder mesh hidden when the active weapon has a model.
@export var placeholder: Node3D
## Twin tools put a second copy of the weapon in the left hand.
@export var off_hand_bone: StringName = &"DEF-hand.L"
## Fist grip: the weapon's forward (-Z) leaves the thumb side of the fist (bone
## +Z) leaning 28 degrees toward the knuckles, where its edge (+Y) faces. Mirror
## of the right hand's PoleSocket.
@export var off_hand_offset := Transform3D(
	Basis(Vector3(-1.0, 0.0, 0.0), Vector3(0.0, 0.8829, -0.4695), Vector3(0.0, -0.4695, -0.8829)),
	Vector3(0.028, 0.042, 0.0)
)
## Families held in both hands.
@export var two_handed_families: Array[StringName] = [&"twin"]
## Long weapons, carried upright between blows and held in both hands on guard.
@export var carried_long: Array[StringName] = [&"pole", &"maul", &"flail", &"hook"]
## Short two-handed-grip families whose point is kept low and clear of the coat.
@export var carried_low: Array[StringName] = [&"twin", &"crossbow"]
@export var back_bone: StringName = &"DEF-spine.003"
## Stowed weapons cross the back diagonally, 30 degrees from the spine, head up
## over the right shoulder. +Y points away from the back; how far out they ride
## is the outfit's `back_depth`.
@export var back_offset := Transform3D(
	Basis(Vector3(-0.866, -0.5, 0.0), Vector3(0.0, 0.0, -1.0), Vector3(0.5, -0.866, 0.0)),
	Vector3(0.07, -0.132, 0.0)
)
## Hero models are rolled for the hand (Weapon.hero_roll_degrees). On the back
## they roll to this instead, so a curved blade lies flat against the coat.
@export var stow_roll_degrees := 180.0
@export var hip_bone: StringName = &"DEF-hips"
## The coiled sling hangs from the belt behind the right hand, clear of the
## arm's swing and of the coats (wpn_hero_sling.glb at 86% of its size).
@export var hip_offset := Transform3D(
	Basis(
		Vector3(-0.4037, 0.3781, 0.6585),
		Vector3(-0.7446, -0.0509, -0.4273),
		Vector3(-0.1489, -0.7707, 0.3513)
	),
	Vector3(-0.1466, 0.1609, -0.1516)
)
## The quiver hangs slanted behind the waist, its mouth up on the right, clear
## of the hand and of the coiled sling.
@export var quiver_offset := Transform3D(
	Basis(
		Vector3(-0.7427, -0.5673, 0.3557),
		Vector3(-0.0349, -0.4977, -0.8667),
		Vector3(0.6687, -0.6561, 0.3498)
	),
	Vector3(0.1945, -0.0539, -0.1481)
)
@export var outfit: Outfit
## How the coat tails of a dressed body swing (springs of its CLOTH-* chains).
## Firm: they trail on a blow and settle at once instead of flying open.
@export_range(0.0, 4.0) var coat_stiffness := 6.0
@export_range(0.0, 1.0) var coat_drag := 0.6
@export_range(0.0, 4.0) var coat_gravity := 0.2
## Land wear over the coat; null is a clean coat.
@export var wear: CoatWear

var _bow: BowVisual
var _crossbow: CrossbowVisual
var _haft: HaftCarry
var _hands_free := false
## The weapon is still waiting for the hand to reach it (PlayerAnimator).
var _swap_pending := false
var _swap_serial := 0
var _sling_serial := 0
## Angle of the current weapon on the back, for the draw and stow gestures.
var _seat := Quaternion.IDENTITY
## Models shown only for a moment, kept so that their first use does not wait for the disk.
var _at_hand: Array[PackedScene] = []


func _ready() -> void:
	_keep_at_hand()
	if player != null:
		player.weapon_changed.connect(_on_weapon_changed)
		player.weapon_drawn_changed.connect(_on_weapon_drawn_changed)
		player.state_changed.connect(_on_state_changed)
		player.stone_thrown.connect(_on_stone_thrown)
	if outfit != null or wear != null:
		apply_outfit(outfit)
	else:
		_refresh_body_material()


func _keep_at_hand() -> void:
	if skeleton == null or player == null or player.stats == null:
		return
	for tool in player.stats.quick_tools:
		_at_hand.append(tool.hand_model)
	if player.stats.ranged_weapon != null:
		_at_hand.append(player.stats.ranged_weapon.hand_scene)
	for weapon in player.stats.melee_weapons:
		for shot in weapon.family.ammo:
			_at_hand.append(shot.scene)


## Turns a stowed hero model about its haft from the hand's roll to the back's.
func _lay_flat(model: Node3D, weapon: Weapon, extra := 0.0) -> void:
	if weapon.shows_hero():
		var turn := deg_to_rad(
			stow_roll_degrees + weapon.stow_roll_degrees - weapon.hero_roll_degrees + extra
		)
		model.transform.basis = model.transform.basis * Basis(Vector3.FORWARD, turn)


## Lays the stowed weapons on the back of the outfit worn now.
func _seat_stowed() -> void:
	var back := slot(back_bone)
	if back == null:
		return
	var depth := outfit.back_depth if outfit != null else Outfit.BODY_BACK_DEPTH
	var row := 0
	for model in back.get_children():
		if not model.has_meta(FLAT_META) or model.is_queued_for_deletion():
			continue
		var lift: float = model.get_meta(LIFT_META)
		# The second of a pair shares the place of the first.
		var paired := model.has_meta(PAIR_META)
		var place := row - 1 if paired else row
		var seat := back_offset.translated_local(Vector3(0.06 * place, depth + lift, 0.0))
		seat = seat * (model.get_meta(OFFSET_META) as Transform3D)
		if paired:
			var mirror := Transform3D.FLIP_X
			seat = mirror * seat.translated_local(Vector3.UP * PAIR_LIFT) * mirror
		else:
			row += 1
		seat.basis = seat.basis * (model.get_meta(FLAT_META) as Basis)
		if model.has_meta(HILT_UP_META):
			seat.basis = seat.basis * Basis(Vector3.UP, PI)
			seat.origin += HILT_UP_SHIFT
		(model as Node3D).transform = seat


## Rebuilds every weapon model: `active` in the hand, `stowed` on the back,
## `ranged` on the hip. Any of them may be null or empty.
func show_weapons(active: Weapon, stowed: Array[Weapon], ranged: Weapon) -> void:
	_clear_weapons(hand_mount)
	_clear_weapons(slot(off_hand_bone))
	_clear_weapons(slot(back_bone))
	_clear_weapons(slot(hip_bone))
	var has_model := false
	var is_bow := active != null and active.family != null and active.family.shot != null
	is_bow = is_bow and not active.family.held_right
	if active != null and hand_mount != null and not is_bow:
		var model := WeaponVisual.build(active, true)
		hand_mount.add_child(model)
		has_model = model.get_child_count() > 0
	if placeholder != null:
		placeholder.visible = active != null and not has_model and not is_bow
	var off_hand := slot(off_hand_bone)
	if active != null and off_hand != null and (is_bow or is_two_handed(active)):
		var copy := WeaponVisual.build(active, false, true)
		copy.transform = off_hand_offset
		off_hand.add_child(copy)
	var back := slot(back_bone)
	var current: Node3D = null
	for i in stowed.size():
		if stowed[i] == null or back == null:
			continue
		var first := back.get_child_count()
		_stow(back, stowed[i])
		if player != null and stowed[i] == player.current_weapon():
			current = back.get_child(first)
	_seat_stowed()
	if current != null:
		_seat = current.quaternion
	var hip := slot(hip_bone)
	if ranged != null and hip != null:
		var model := WeaponVisual.build(ranged)
		model.transform = hip_offset
		hip.add_child(model)
	var carried := stowed.duplicate()
	carried.append(active)
	_show_quiver(carried)


## Hangs `weapon` on the back, with its strap; two of them for twin tools.
func _stow(back: Node3D, weapon: Weapon) -> void:
	for copy in 2 if is_two_handed(weapon) and weapon.stow_holder != null else 1:
		var model := WeaponVisual.build(weapon, false, copy > 0)
		# The second tool of a pair is turned over: curved blades mirror each other.
		_lay_flat(model, weapon, 180.0 * copy)
		WeaponVisual.add_holder(model, weapon)
		model.set_meta(FLAT_META, model.transform.basis)
		model.set_meta(LIFT_META, weapon.family.stow_lift if weapon.family != null else 0.0)
		model.set_meta(OFFSET_META, weapon.stow_offset)
		if weapon.family != null and weapon.family.id == &"blade":
			model.set_meta(HILT_UP_META, true)
		if copy > 0:
			model.set_meta(PAIR_META, true)
		back.add_child(model)


## True when `weapon` is held in both hands (one copy each).
func is_two_handed(weapon: Weapon) -> bool:
	return weapon.family != null and two_handed_families.has(weapon.family.id)


## Applies `look`: body colours and accessories. Null restores the default.
func apply_outfit(look: Outfit) -> void:
	outfit = look
	_apply_body_scene(look.body_scene if look != null and skeleton != null else null)
	_refresh_body_material()
	_seat_stowed()
	for node in _accessories():
		node.get_parent().remove_child(node)
		node.queue_free()
	if look == null:
		return
	for accessory in look.accessories:
		var parent := slot(accessory.bone)
		if parent == null or accessory.scene == null:
			continue
		var model := accessory.scene.instantiate() as Node3D
		model.name = String(accessory.id)
		model.transform = accessory.offset
		model.add_to_group(ACCESSORY_GROUP)
		parent.add_child(model)
		ClothRig.attach(model, skeleton, accessory)


## BoneAttachment3D that follows `bone`, created the first time. Null if the
## skeleton is missing or has no such bone.
func slot(bone: StringName) -> BoneAttachment3D:
	if skeleton == null or skeleton.find_bone(bone) < 0:
		return null
	var node_name := SLOT_PREFIX + String(bone).validate_node_name()
	var existing := skeleton.get_node_or_null(node_name) as BoneAttachment3D
	if existing != null:
		return existing
	var attachment := BoneAttachment3D.new()
	attachment.name = node_name
	attachment.bone_name = bone
	skeleton.add_child(attachment)
	return attachment


## The skinned body mesh under the skeleton (first MeshInstance3D that is not
## an outfit's dressed body).
func body_mesh() -> MeshInstance3D:
	if skeleton == null:
		return null
	for child in skeleton.get_children():
		if child is MeshInstance3D and child.name != OUTFIT_BODY:
			return child
	return null


## The dressed body added by the current outfit, or null.
func outfit_body() -> MeshInstance3D:
	if skeleton == null:
		return null
	return skeleton.get_node_or_null(OUTFIT_BODY) as MeshInstance3D


## The springs of the dressed body's coat tails, or null.
func body_cloth() -> ClothRig:
	return get_node_or_null("BodyCloth") as ClothRig


## Swaps the body for `scene`'s skinned mesh (null restores Wren's own body).
## The mesh keeps the Skin from its glTF, whose binds name Wren's bones.
func _apply_body_scene(scene: PackedScene) -> void:
	var cloth := body_cloth()
	if cloth != null:
		cloth.remove()
	var old := outfit_body()
	if old != null:
		skeleton.remove_child(old)
		old.queue_free()
	var body := body_mesh()
	if body != null:
		body.visible = scene == null
	if scene == null or skeleton == null:
		return
	var root := scene.instantiate()
	var source: MeshInstance3D = null
	for node in root.find_children("*", "MeshInstance3D", true, false):
		if (node as MeshInstance3D).skin != null:
			source = node
			break
	if source == null:
		root.free()
		if body != null:
			body.visible = true
		return
	var dressed := MeshInstance3D.new()
	dressed.name = OUTFIT_BODY
	dressed.mesh = source.mesh
	dressed.skin = source.skin
	for i in source.get_surface_override_material_count():
		dressed.set_surface_override_material(i, source.get_surface_override_material(i))
	var source_bones := source.get_parent() as Skeleton3D
	if source_bones != null:
		var swing := Accessory.new()
		swing.cloth_stiffness = coat_stiffness
		swing.cloth_drag = coat_drag
		swing.cloth_gravity = coat_gravity
		ClothRig.attach_body(self, source_bones, skeleton, swing)
	root.free()
	skeleton.add_child(dressed)
	dressed.skeleton = dressed.get_path_to(skeleton)


func _on_weapon_drawn_changed(drawn: bool) -> void:
	if player.stats.melee_weapons.is_empty():
		return
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	var wait := animator.gestures.play(drawn) if animator != null else 0.0
	var sounds := player.get_node_or_null("PlayerSounds") as PlayerSounds
	if sounds != null:
		var heard := wait if player.real_wren == null else player.real_wren.sword_wait(drawn)
		sounds.weapon_moved(drawn, heard)
	_swap_serial += 1
	_swap_pending = wait > 0.0
	if not _swap_pending:
		_show_drawn()
		return
	get_tree().create_timer(wait, false, true).timeout.connect(_finish_swap.bind(_swap_serial))


func _finish_swap(serial: int) -> void:
	if serial == _swap_serial and _swap_pending:
		_show_drawn()


func _show_drawn() -> void:
	_swap_pending = false
	_on_weapon_changed(player.current_weapon())
	set_hands_free(_hands_free)
	_ease_held()


func _on_weapon_changed(weapon: Weapon) -> void:
	var in_hand := weapon if player.weapon_drawn else null
	var stowed: Array[Weapon] = []
	for other in player.stats.melee_weapons:
		if other != in_hand:
			stowed.append(other)
	show_weapons(in_hand, stowed, player.stats.ranged_weapon)
	_bow = _held_bow()
	_crossbow = null
	if hand_mount != null:
		for node in hand_mount.find_children("*", "Node3D", true, false):
			if node is CrossbowVisual and not node.is_queued_for_deletion():
				_crossbow = node
	var quiver := player.shooter.quiver
	if quiver != null and not quiver.changed.is_connected(_count_arrows):
		quiver.changed.connect(_count_arrows)
	_count_arrows()


func _process(delta: float) -> void:
	_carry_weapon(delta)
	if _bow != null and is_instance_valid(_bow) and player != null:
		_bow.follow(player.shooter.draw_amount(), player.shooter.fired, delta)
	if _crossbow != null and is_instance_valid(_crossbow) and player != null:
		_wind_crossbow(delta)


func _wind_crossbow(delta: float) -> void:
	var weapon := player.current_weapon()
	if weapon == null or weapon.family == null or weapon.family.shot == null:
		return
	var quiver := player.shooter.quiver
	var supplied := quiver == null or quiver.count(quiver.current()) != 0
	_crossbow.follow(player.shooter.fired, supplied, weapon.family.shot.reload_time, delta)


## Sets the arm that carries a long weapon, between blows (HaftCarry).
func _carry_weapon(delta: float) -> void:
	if _haft == null:
		_add_haft_carry()
	if _haft == null:
		return
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var wanted := HaftCarry.Stance.NONE
	var shown := not _hands_free and player.state in [Player.State.MOVE, Player.State.BLOCK]
	shown = shown and player.weapon_drawn and not _gesturing()
	if shown and player.is_on_floor():
		if carried_long.has(family):
			var blocking := player.state == Player.State.BLOCK
			wanted = HaftCarry.Stance.GUARD if blocking else HaftCarry.Stance.CARRY
		elif (
			player.state == Player.State.MOVE
			and (carried_low.has(family) or (family == &"blade" and _moving()))
		):
			wanted = HaftCarry.Stance.LOW
		elif family == &"shortbow" and player.state == Player.State.MOVE:
			wanted = HaftCarry.Stance.BOW
	# Not before the machine has said where the bar is.
	if player.state == Player.State.WORK and player.work.is_held:
		wanted = HaftCarry.Stance.WORK
	if wanted != HaftCarry.Stance.NONE:
		_haft.stance = wanted
	var target := 0.0 if wanted == HaftCarry.Stance.NONE else 1.0
	_haft.weight = move_toward(_haft.weight, target, delta * CARRY_EASE)
	_haft.active = _haft.weight > 0.0


## During a draw or a stow the weapon in hand turns gradually from and to the
## angle it has on the back.
func _ease_held() -> void:
	if player == null or hand_mount == null:
		return
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	var back := slot(back_bone)
	if animator == null or back == null:
		return
	var weapon := player.current_weapon()
	var family: StringName = weapon.family.id if weapon != null and weapon.family != null else &""
	var body := HaftCarry.body_frame(player.facing(), Vector3.UP)
	var carry := body * HaftCarry.CARRY_AXIS if carried_long.has(family) else Vector3.ZERO
	var via := body * BLADE_PASS if family == &"blade" else Vector3.ZERO
	var off_hand := slot(off_hand_bone)
	if family == &"shortbow" and off_hand != null:
		for child in off_hand.get_children():
			if child.is_in_group(WeaponVisual.GROUP) and not child.is_queued_for_deletion():
				var model := child as Node3D
				model.transform = off_hand_offset
				var left := model.global_transform
				animator.gestures.ease_bow(model, hand_mount, left, back, _seat)
	for child in hand_mount.get_children():
		if child.is_in_group(WeaponVisual.GROUP) and not child.is_queued_for_deletion():
			animator.gestures.ease_weapon(child as Node3D, back, _seat, carry, via)


## The draw or stow gesture moves the carrying arm by itself.
func _gesturing() -> bool:
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	return animator != null and animator.gestures.owns_arms()


func _moving() -> bool:
	return Vector2(player.velocity.x, player.velocity.z).length() > 0.5


func _add_haft_carry() -> void:
	if player == null or skeleton == null:
		return
	var socket := skeleton.find_child("PoleSocket", true, false) as Node3D
	var animations := player.find_children("*", "AnimationPlayer", true, false)
	if socket == null or animations.is_empty():
		return
	var animator := animations[0] as AnimationPlayer
	_haft = HaftCarry.new()
	_haft.name = "HaftCarry"
	_haft.player = player
	_haft.right_socket = socket.transform
	_haft.left_socket = off_hand_offset
	_haft.right_fist = _fist(animator, &"Pole_Idle", ".R")
	_haft.left_fist = _fist(animator, &"Punch_Enter", ".L")
	_haft.active = false
	skeleton.add_child(_haft)
	# After the modifiers, so the weapon is turned against the hand as drawn.
	skeleton.skeleton_updated.connect(_ease_held)


## The finger rotations of one hand at the end of `clip`.
func _fist(
	animator: AnimationPlayer, clip: StringName, side: String
) -> Dictionary[StringName, Quaternion]:
	var out: Dictionary[StringName, Quaternion] = {}
	if not animator.has_animation(clip):
		return out
	var anim := animator.get_animation(clip)
	for track in anim.get_track_count():
		if anim.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var bone := String(anim.track_get_path(track).get_concatenated_subnames())
		var finger := bone.contains("f_") or bone.contains("thumb")
		if finger and bone.ends_with(side):
			out[StringName(bone)] = anim.rotation_track_interpolate(track, anim.length)
	return out


## The model of the bow in the left hand, or null.
func _held_bow() -> BowVisual:
	var hand := slot(off_hand_bone)
	if hand == null:
		return null
	for node in hand.find_children("*", "Node3D", true, false):
		if node is BowVisual:
			return node
	return null


## Hangs the quiver of the bow among `carried` on the hip, or takes it off.
func _show_quiver(carried: Array[Weapon]) -> void:
	var hip := slot(hip_bone)
	if hip == null:
		return
	for child in hip.get_children():
		if child.is_in_group(QUIVER_GROUP):
			hip.remove_child(child)
			child.queue_free()
	for weapon in carried:
		if weapon == null or weapon.family == null or weapon.family.quiver_scene == null:
			continue
		var model := weapon.family.quiver_scene.instantiate() as Node3D
		model.transform = quiver_offset
		model.add_to_group(QUIVER_GROUP)
		hip.add_child(model)
		return


## As many arrows in the quiver as Wren has left of the chosen kind.
func _count_arrows() -> void:
	var hip := slot(hip_bone)
	var quiver := player.shooter.quiver if player != null else null
	if hip == null or quiver == null:
		return
	var left := quiver.count(quiver.current())
	for child in hip.get_children():
		if child.is_in_group(QUIVER_GROUP):
			for node in child.find_children("QuiverArrow*", "Node3D", true, false):
				(node as Node3D).visible = (
					String(node.name).trim_prefix("QuiverArrow").to_int() <= left
				)


## Lays a land's wear over the coat (null cleans it). Cosmetic only.
func apply_wear(look: CoatWear) -> void:
	wear = look
	_refresh_body_material()


## Repaints the visible body (the outfit's dressed body when there is one): the outfit's colours,
## the wear of the land on the clothes, and Wren's own light on every surface (WrenLook).
func _refresh_body_material() -> void:
	var mesh := outfit_body()
	if mesh == null:
		mesh = body_mesh()
	if mesh == null:
		return
	mesh.set_surface_override_material(0, null)
	var texture: Texture2D = outfit.body_texture if outfit != null else null
	var base := mesh.get_active_material(0)
	if texture != null and base is BaseMaterial3D:
		var material := (base as BaseMaterial3D).duplicate() as BaseMaterial3D
		material.albedo_texture = texture
		mesh.set_surface_override_material(0, material)
	WrenLook.dress_mesh(mesh, wear)


func _clear_weapons(parent: Node) -> void:
	if parent == null:
		return
	for child in parent.get_children():
		if child.is_in_group(WeaponVisual.GROUP):
			parent.remove_child(child)
			child.queue_free()


func _accessories() -> Array[Node]:
	var found: Array[Node] = []
	if skeleton == null:
		return found
	for child in skeleton.get_children():
		if not String(child.name).begins_with(SLOT_PREFIX):
			continue
		for model in child.get_children():
			if model.is_in_group(ACCESSORY_GROUP):
				found.append(model)
	return found


## Puts `tool`'s model in the off hand (null clears it). A twin weapon's
## off-hand copy hides while the tool is held.
func show_quick_tool(tool: QuickToolData) -> void:
	var hand := slot(off_hand_bone)
	if hand == null:
		return
	for child in hand.get_children():
		if child.is_in_group(QUICK_TOOL_GROUP):
			hand.remove_child(child)
			child.queue_free()
		elif child.is_in_group(WeaponVisual.GROUP):
			child.visible = tool == null
	if tool == null or tool.hand_model == null:
		return
	var model := tool.hand_model.instantiate() as Node3D
	model.name = "Tool_" + String(tool.id)
	model.transform = off_hand_offset
	model.add_to_group(QUICK_TOOL_GROUP)
	hand.add_child(model)


## Takes the weapon out of Wren's hands while she handles something else, and
## gives it back.
func set_hands_free(free: bool) -> void:
	_hands_free = free
	for hand: Node in [hand_mount, slot(off_hand_bone)]:
		if hand == null:
			continue
		for child in hand.get_children():
			if child.is_in_group(WeaponVisual.GROUP):
				(child as Node3D).visible = not free
	if placeholder != null and free:
		placeholder.visible = false


## While Wren aims the sling (`ranged` non-null) the hand weapon goes out of
## sight and the sling leaves the hip for the hand; null puts them back.
func show_sling_in_hand(ranged: Weapon) -> void:
	if hand_mount == null:
		return
	for child in hand_mount.get_children():
		if child.is_in_group(SLING_HAND_GROUP):
			hand_mount.remove_child(child)
			child.queue_free()
		elif child.is_in_group(WeaponVisual.GROUP):
			child.visible = ranged == null
	var hip := slot(hip_bone)
	if hip != null:
		for child in hip.get_children():
			if child.is_in_group(WeaponVisual.GROUP):
				child.visible = ranged == null
	if ranged == null:
		return
	var model: Node3D
	if ranged.hand_scene != null:
		model = ranged.hand_scene.instantiate()
	else:
		model = WeaponVisual.build(ranged)
		model.remove_from_group(WeaponVisual.GROUP)
	model.add_to_group(SLING_HAND_GROUP)
	hand_mount.add_child(model)


## Empties or fills the pouch of the sling in the hand: its mesh SLING_STONE
## leaves with the shot and is back once the next one is loaded.
func show_stone_in_sling(shown: bool) -> void:
	if hand_mount == null:
		return
	for child in hand_mount.get_children():
		if child.is_in_group(SLING_HAND_GROUP):
			var stone := child.find_child(SLING_STONE, true, false) as Node3D
			if stone != null:
				stone.visible = shown


func _on_stone_thrown(_stone: SlingStone) -> void:
	show_stone_in_sling(false)
	var reload := get_tree().create_timer(player.stats.sling_reload_time)
	reload.timeout.connect(show_stone_in_sling.bind(true))


## Shows the sling in the hand once the hand has been to the belt for it.
func _swap_sling(aiming: bool) -> void:
	_sling_serial += 1
	var animator := player.get_node_or_null("PlayerAnimator") as PlayerAnimator
	var wait := animator.gestures.reach_hip() if aiming and animator != null else 0.0
	var sounds := player.get_node_or_null("PlayerSounds") as PlayerSounds
	if sounds != null:
		sounds.sling_moved(aiming, wait)
	if wait <= 0.0:
		show_sling_in_hand(player.stats.ranged_weapon if aiming else null)
		return
	var serial := _sling_serial
	get_tree().create_timer(wait, false, true).timeout.connect(
		func() -> void:
			if serial == _sling_serial:
				show_sling_in_hand(player.stats.ranged_weapon)
	)


func _on_state_changed(state: Player.State) -> void:
	if _swap_pending and state != Player.State.MOVE:
		_show_drawn()
	var aiming := state == Player.State.AIM and player != null and not player.shooter.has_bow()
	_swap_sling(aiming)
	if state == Player.State.TOOL:
		show_quick_tool(player.belt.tool_at(player.tools.slot) if player.belt != null else null)
	else:
		show_quick_tool(null)
