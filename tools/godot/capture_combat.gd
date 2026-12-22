## Demo of the combat readability work (piano del combattimento, fase 1) on the
## test range: part lock-on, off-screen tells, cracked posture, pencil pages.
##
## Video:  godot --path . --write-movie <out>.avi --fixed-fps 30 <this scene>.tscn
## Stills: godot --path . res://tools/godot/capture_combat.tscn -- <out_dir>
extends Node

const RANGE := "res://src/levels/test_range/test_range.tscn"

var _range: Node
var _player: Player
var _hodag: Creature
var _caption: Label
var _stills := ""


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		_stills = args[0]
		DirAccess.make_dir_recursive_absolute(_stills)
	_range = load(RANGE).instantiate()
	add_child(_range)
	_player = _range.find_child("Player")
	_hodag = _range.find_child("Hodag")
	_player.read_device_input = false
	TranslationServer.set_locale("it")
	for other: String in ["Kappa", "Dummies"]:
		_range.find_child(other).queue_free()
	# An open corner of the range, away from the traversal pillars.
	_hodag.global_position = Vector3(-22, 0.1, -20)
	_add_caption()
	await _wait(0.3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	_hodag.bt_player.active = false
	_hodag.stop()
	_hodag.bt_player.blackboard.set_var(&"target", _player)
	_player.global_position = _hodag.global_position + Vector3(0, 0.1, 6.5)
	_player.camera_rig.yaw = 0.0
	_hodag.visual.rotation.y = PI
	# The camera trails the teleport for a moment.
	await _wait(2.5)
	await _run()
	get_tree().quit()


func _run() -> void:
	_caption.text = "1. Si aggancia la creatura..."
	_player.lock_on.set_target(_hodag)
	await _wait(2.0)
	_caption.text = "...e poi una sua parte: qui gli aculei del hodag"
	_player.lock_on.cycle(1)
	await _wait(1.0)
	await _still("fase1_parte_agganciata")
	await _wait(2.0)

	_player.lock_on.set_target(null)
	_caption.text = "2. Attacco fuori dallo schermo, bianco: si può parare"
	await _hidden_attack(true, "fase1_fuori_schermo_parata")
	_caption.text = "Rosso con le punte: va schivato"
	await _hidden_attack(false, "fase1_fuori_schermo_schivata")

	_caption.text = "3. Postura a metà: testa bassa e fiato corto"
	_hodag.cancel_attack()
	_player.camera_rig.yaw = 0.0
	_hodag.visual.rotation.y = PI * 0.5
	_player.global_position = _hodag.global_position + Vector3(0, 0.1, 3.5)
	_player.lock_on.set_target(_hodag)
	await _wait(2.0)
	await _still("fase1_postura_integra")
	_hodag.resolve.poise_regen = 0.0
	_hodag.resolve.damage_posture(_hodag.resolve.max_poise * 0.6)
	await _wait(1.0)
	await _still("fase1_postura_incrinata")
	await _wait(3.0)

	_caption.text = "4. Pagine a matita: gli aiuti, uno per uno"
	# Above the screen's title, clear of its rows.
	_caption.offset_top = -650
	_caption.offset_bottom = -610
	var screen := AssistScreen.new()
	screen.settings = AccessibilitySettings.new()
	screen.path = "user://capture_assist.cfg"
	add_child(screen)
	await _wait(1.0)
	await _still("fase1_pagine_a_matita")
	var slider: HSlider = screen.find_child("parry_window_scale", true, false)
	for i in 5:
		slider.value += 0.1
		await _wait(0.3)
	await _wait(1.5)


func _hidden_attack(parryable: bool, still: String) -> void:
	_player.camera_rig.yaw = PI
	await _wait(2.0)
	for attack in _hodag.data.attacks:
		if attack.parryable == parryable:
			_hodag.cancel_attack()
			_hodag.start_attack(attack)
			break
	await _wait(0.3)
	await _still(still)
	await _wait(1.5)


## Seconds of game time, counted also while a screen pauses the game.
func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _still(file: String) -> void:
	if _stills.is_empty():
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_stills, file])


func _add_caption() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 30
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	_caption = Label.new()
	_caption.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_caption.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_caption.offset_top = -230
	_caption.offset_bottom = -190
	_caption.add_theme_font_size_override("font_size", 28)
	_caption.add_theme_color_override("font_color", Color.WHITE)
	_caption.add_theme_color_override("font_outline_color", Color.BLACK)
	_caption.add_theme_constant_override("outline_size", 8)
	layer.add_child(_caption)
