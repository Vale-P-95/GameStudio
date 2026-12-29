## The healing plants of the orchard: a tap picks one into the kit, holding the
## key picks a tonic plant and chews it at once. It uses the gathering points,
## the Stores and the belt of the other lands.
class_name HerbGarden
extends Node3D

const POINTS := "res://src/levels/narrows_porto/data/orti_erbe.json"
## Seconds the key is held to chew.
const HOLD := 0.5
const KNEEL_TIME := 2.2
const REACH_TIME := 1.4

var gathering: Gathering
var catalog := ItemCatalog.new()
var _player: Player
var _animator: PlayerAnimator
var _prompt := Label.new()
var _state := Label.new()
var _held := -1.0
var _busy := false


func setup(player: Player) -> void:
	_player = player


func _ready() -> void:
	gathering = Gathering.new()
	gathering.name = "Gathering"
	add_child(gathering)
	gathering.build(POINTS, _no_ground, -INF, StillmereWorld.LAYER_PLAYER_BODY)
	FieldInteraction.bind_belt(_player, GameSession.stores, catalog)
	for node in _player.find_children("*", "PlayerAnimator", true, false):
		_animator = node
	_add_words()


func _process(delta: float) -> void:
	var point := gathering.in_reach(_player) if not _busy else null
	_prompt.text = "" if point == null else _words_for(point)
	var tonic := _player.tools.tonic
	_state.text = ""
	if tonic.id != &"":
		var left := ceili(tonic.seconds_left)
		var words := tr("UI.HUD.TONIC_%s" % tonic.id)
		_state.text = "%s  %d:%02d" % [words, floori(left / 60.0), left % 60]
	if _held < 0.0:
		return
	_held += delta
	if point == null:
		_held = -1.0
	elif _held >= HOLD:
		_held = -1.0
		_gesture(point, true)


func _unhandled_input(event: InputEvent) -> void:
	if _busy:
		return
	var point := gathering.in_reach(_player)
	if event.is_action_pressed("interact") and point != null:
		get_viewport().set_input_as_handled()
		if Tonic.EFFECTS.has(point.item_id):
			_held = 0.0
		else:
			_gesture(point, false)
	elif event.is_action_released("interact") and _held >= 0.0 and point != null:
		_held = -1.0
		_gesture(point, false)


## Picks `point` into the kit and, with `chew`, eats one unit at once.
func harvest(point: GatherPoint, chew: bool) -> bool:
	if not gathering.collect(point, GameSession.stores, catalog):
		return false
	if chew and GameSession.stores.use_consumable(point.item_id):
		_player.tools.chew(point.item_id)
	return true


func _words_for(point: GatherPoint) -> String:
	var key := "UI.HUD.HERB_PROMPT" if Tonic.EFFECTS.has(point.item_id) else "UI.HUD.GATHER_PROMPT"
	var values := {
		"key": HintData.key_label(&"interact"), "name": Gathering.item_name(point, catalog)
	}
	return tr(key).format(values)


## Wren turns to the plant and reaches for it; it is hers when the hand arrives.
func _gesture(point: GatherPoint, chew: bool) -> void:
	_busy = true
	var to := point.global_position - _player.global_position
	if _player.visual != null and Vector2(to.x, to.z).length() > 0.05:
		_player.visual.rotation.y = MovementMath.yaw_of(to)
	_player.input.move = Vector2.ZERO
	_player.velocity = Vector3.ZERO
	_player.read_device_input = false
	var high := to.y > 0.5
	var seconds := REACH_TIME if high else KNEEL_TIME
	if _animator != null:
		_animator.gesture(&"reach" if high else &"pickup", seconds)
	await get_tree().create_timer(seconds * 0.55).timeout
	harvest(point, chew)
	await get_tree().create_timer(seconds * 0.45).timeout
	_player.read_device_input = true
	_busy = false


## Every point of the list carries its own height.
func _no_ground(_x: float, _z: float) -> float:
	return 0.0


func _add_words() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	for row: Array in [[_prompt, -150.0], [_state, -110.0]]:
		var label := row[0] as Label
		label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		label.offset_top = row[1]
		label.offset_bottom = float(row[1]) + 36.0
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_size_override("font_size", 22)
		label.add_theme_color_override("font_color", Color(0.96, 0.92, 0.8))
		label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
		label.add_theme_constant_override("outline_size", 6)
		layer.add_child(label)
