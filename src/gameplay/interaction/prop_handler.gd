## Loose objects Wren can touch (D-057): the one in front of her is outlined in
## gold, and the interact key takes it, lifts it to move it, or brings it close
## to look at. Any RigidBody3D with the metadata "action" (take, move, examine)
## is a prop; optional "item_id" and "amount" say what taking it gives.
class_name PropHandler
extends Node3D

enum Mode { IDLE, HOLDING, EXAMINING }

const GROUP := &"interactable_prop"
## Distance from Wren's chest within which a prop can be touched (m).
const REACH := 1.8
## Cosine of half the angle in front of Wren that counts.
const FRONT := 0.25
const HAND_BONE := "DEF-hand.R"
const OUTLINE := "res://assets/art/shaders/ink_outline.gdshader"
## Distance of an examined object from the camera (m).
const EXAMINE_DISTANCE := 0.7
const TURN_SPEED := 1.2
## Longest time a put-down prop keeps moving before it is pinned (s).
const SETTLE_TIME := 3.0

var mode := Mode.IDLE
## Prop in front of Wren, or the one held or examined.
var target: RigidBody3D
var _player: Player
var _stores: Stores
var _state: PropState
var _catalog: ItemCatalog
var _hulls: Array[MeshInstance3D] = []
var _ink: ShaderMaterial
var _home: Transform3D
var _layers := Vector2i.ZERO
var _settling: Dictionary[RigidBody3D, float] = {}
## Put-down props still in the air, with how fast they were falling.
var _falling: Dictionary[RigidBody3D, float] = {}


func setup(player: Player, stores: Stores, state: PropState, catalog: ItemCatalog) -> void:
	_player = player
	_stores = stores
	_state = state
	_catalog = catalog


func _ready() -> void:
	_ink = ShaderMaterial.new()
	_ink.shader = load(OUTLINE)
	_ink.set_shader_parameter("interactive_glow", 1.0)
	_ink.set_shader_parameter("width", 0.006)
	_ink.set_shader_parameter("distance_gain", 0.0008)
	get_tree().node_added.connect(_on_node_added)
	for node in get_tree().root.find_children("*", "RigidBody3D", true, false):
		_on_node_added(node)


func _physics_process(delta: float) -> void:
	match mode:
		Mode.IDLE:
			_point_at(nearest())
		Mode.HOLDING:
			if is_instance_valid(target):
				target.global_position = target.global_position.lerp(
					hand_position(), 1.0 - exp(-18.0 * delta)
				)
			else:
				mode = Mode.IDLE
		Mode.EXAMINING:
			_turn_examined(delta)
	for body: RigidBody3D in _settling.keys():
		if not is_instance_valid(body):
			_settling.erase(body)
			continue
		_settling[body] -= delta
		_land(body)
		if _settling[body] <= 0.0 or body.sleeping:
			_pin(body)


## Registers a prop: applies what is remembered about it.
func register(body: RigidBody3D) -> void:
	if not body.is_inside_tree() or body.is_in_group(GROUP):
		return
	if not _state.apply(body):
		body.queue_free()
		return
	body.add_to_group(GROUP)
	_refresh_light(body)


## The prop Wren can touch now, or null.
func nearest() -> RigidBody3D:
	var best: RigidBody3D = null
	var best_score := INF
	var chest := _player.global_position + Vector3.UP * 0.9
	var ahead := _player.facing()
	for node in get_tree().get_nodes_in_group(GROUP):
		var body := node as RigidBody3D
		if body == null or body.is_queued_for_deletion():
			continue
		var to := body.global_position - chest
		var flat := Vector3(to.x, 0.0, to.z)
		if to.length() > REACH or (flat.length() > 0.4 and flat.normalized().dot(ahead) < FRONT):
			continue
		var score := flat.length() - flat.normalized().dot(ahead) * 0.5
		if score < best_score:
			best = body
			best_score = score
	return best


## Prompt for what the interact key would do now ("" if nothing).
func prompt(key: String) -> String:
	var values := {"key": key}
	match mode:
		Mode.HOLDING:
			return tr("UI.HUD.PROP_PUT").format(values)
		Mode.EXAMINING:
			return tr("UI.HUD.PROP_BACK").format(values)
	if target == null:
		return ""
	values["name"] = display_name(target)
	return tr("UI.HUD.PROP_%s" % action_of(target).to_upper()).format(values)


func display_name(body: RigidBody3D) -> String:
	var id := StringName(body.get_meta(&"item_id", ""))
	if _catalog.get_material(id) != null:
		return _catalog.get_material(id).display_name
	var kind := String(body.get_meta(&"prop_kind", body.name))
	var text := tr("UI.PROP.%s" % kind.to_upper())
	return kind.capitalize() if text.begins_with("UI.PROP.") else text


## "take", "move" or "examine". Something to take that the stores have no place
## for can only be moved.
func action_of(body: RigidBody3D) -> String:
	var action := String(body.get_meta(&"action", "move"))
	var id := StringName(body.get_meta(&"item_id", ""))
	if action != "take" or id == &"coin":
		return action
	if _catalog.get_material(id) != null or _catalog.get_consumable(id) != null:
		return action
	return "move"


## What the interact key does. False if there was nothing to do.
func use() -> bool:
	match mode:
		Mode.HOLDING:
			put_down()
			return true
		Mode.EXAMINING:
			end_examine()
			return true
	if target == null:
		return false
	match action_of(target):
		"take":
			take(target)
		"examine":
			examine(target)
		_:
			lift(target)
	return true


## Puts what the prop holds in the stores and removes it for good.
func take(body: RigidBody3D) -> void:
	var id := StringName(body.get_meta(&"item_id", ""))
	var amount := int(body.get_meta(&"amount", 1))
	var label := display_name(body)
	if id == &"coin":
		_stores.add_coins(amount)
	elif _catalog.get_consumable(id) != null:
		_stores.add_consumable(_catalog.get_consumable(id), amount)
	elif _catalog.get_material(id) != null:
		_stores.add_material(id, amount)
	PropSounds.play(self, body)
	_state.take(body)
	_point_at(null)
	body.remove_from_group(GROUP)
	body.queue_free()
	Events.margin_note_requested.emit(
		tr("UI.HUD.GATHERED").format({"count": amount, "name": label})
	)


func lift(body: RigidBody3D) -> void:
	_point_at(body)
	_clear_outline()
	_settling.erase(body)
	_falling.erase(body)
	PropSounds.play(self, body)
	_hold_still(body)
	mode = Mode.HOLDING


## Lets go in front of Wren: it falls, comes to rest and stays there.
func put_down() -> void:
	var body := target
	mode = Mode.IDLE
	if not is_instance_valid(body):
		return
	body.global_position = (
		_player.global_position + _player.facing() * 0.6 + Vector3.UP * maxf(_height(body), 0.3)
	)
	body.rotation = Vector3(0.0, body.rotation.y, 0.0)
	body.collision_layer = _layers.x
	body.collision_mask = _layers.y
	body.freeze = false
	body.linear_velocity = Vector3.ZERO
	body.angular_velocity = Vector3.ZERO
	_settling[body] = SETTLE_TIME
	_falling[body] = 0.0
	target = null


func examine(body: RigidBody3D) -> void:
	_point_at(body)
	_clear_outline()
	_home = body.global_transform
	PropSounds.play(self, body)
	_hold_still(body)
	var camera := get_viewport().get_camera_3d()
	if camera != null:
		var ahead := -camera.global_transform.basis.z
		body.global_position = camera.global_position + ahead * EXAMINE_DISTANCE
	mode = Mode.EXAMINING


func end_examine() -> void:
	if is_instance_valid(target):
		target.global_transform = _home
		target.collision_layer = _layers.x
		target.collision_mask = _layers.y
		PropSounds.play(self, target, true)
	mode = Mode.IDLE
	target = null


## Where a lifted object sits: Wren's right hand, or in front of her chest
## when the body has no such bone.
func hand_position() -> Vector3:
	for node in _player.find_children("*", "Skeleton3D", true, false):
		var skeleton := node as Skeleton3D
		var bone := skeleton.find_bone(HAND_BONE)
		if bone == -1:
			bone = skeleton.find_bone(HAND_BONE.replace(".", "_"))
		if bone != -1:
			return skeleton.global_transform * skeleton.get_bone_global_pose(bone).origin
	return _player.global_position + Vector3.UP * 1.0 + _player.facing() * 0.45


func _turn_examined(delta: float) -> void:
	if not is_instance_valid(target):
		mode = Mode.IDLE
		return
	var turn := 0.4 + Input.get_axis("look_left", "look_right") * TURN_SPEED
	target.rotate_y(turn * delta)


func _hold_still(body: RigidBody3D) -> void:
	_layers = Vector2i(body.collision_layer, body.collision_mask)
	body.freeze = true
	body.collision_layer = 0
	body.collision_mask = 0


## The knock of a put-down prop, as it stops falling.
func _land(body: RigidBody3D) -> void:
	if not _falling.has(body):
		return
	var speed := body.linear_velocity.y
	if _falling[body] < -0.6 and speed > -0.2:
		_falling.erase(body)
		PropSounds.play(self, body, true)
	else:
		_falling[body] = minf(_falling[body], speed)


func _pin(body: RigidBody3D) -> void:
	_settling.erase(body)
	_falling.erase(body)
	body.freeze = true
	_state.keep_place(body)
	_refresh_light(body)


func _refresh_light(body: RigidBody3D) -> void:
	var node := body.get_parent()
	while node != null:
		if node.has_method("refresh_prop"):
			node.call("refresh_prop", body)
			return
		node = node.get_parent()


func _height(body: RigidBody3D) -> float:
	return body.global_position.y - _player.global_position.y


func _point_at(body: RigidBody3D) -> void:
	if body == target and (_hulls.is_empty() == (body == null)):
		return
	_clear_outline()
	target = body
	if body == null:
		return
	for node in body.find_children("*", "MeshInstance3D", true, false):
		var hull := MeshInstance3D.new()
		hull.mesh = (node as MeshInstance3D).mesh
		hull.material_override = _ink
		hull.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(hull)
		_hulls.append(hull)


func _clear_outline() -> void:
	for hull in _hulls:
		if is_instance_valid(hull):
			hull.queue_free()
	_hulls.clear()


func _on_node_added(node: Node) -> void:
	if node is RigidBody3D and node.has_meta(&"action"):
		register.call_deferred(node)
