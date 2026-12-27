## Screenshots of every menu page over the main menu's painting:
## godot --path . res://tools/godot/capture_menus.tscn -- out_dir
extends Node


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0] if args.size() > 0 else "user://"
	TranslationServer.set_locale("it")
	var saves := SaveService.new("user://capture_saves")
	saves.save_slot(0, {"journey": {"land": MainMenu.START_LAND}})
	saves.save_slot(1, {"journey": {"land": "res://src/levels/cedar_deep/cedar_deep_world.tscn"}})
	saves.delete_slot(2)
	GameSession.save_service = saves
	# The first-launch screen arrives a frame late.
	await get_tree().process_frame
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	var menu: MainMenu = load("res://src/ui/menu/main_menu.tscn").instantiate()
	add_child(menu)
	await _shot(out, "titolo")
	for tab: StringName in OptionsHub.TABS:
		var hub := OptionsHub.new()
		hub.tab = tab
		await _over(menu, hub, out, "opzioni-" + tab)
	var load_slots := SlotsScreen.new()
	await _over(menu, load_slots, out, "carica")
	await _over(menu, SlotsScreen.new(SlotsScreen.Mode.NEW), out, "nuova-partita")
	await _over(menu, ConfirmDialog.new("UI.CONFIRM.OVERWRITE"), out, "conferma")
	await _over(menu, CreditsScreen.new(), out, "crediti")
	await _over(menu, PresetScreen.new(), out, "primo-avvio")
	var pause := PauseMenu.new()
	add_child(pause)
	menu.visible = false
	var painting := MenuBackdrop.new()
	add_child(painting)
	move_child(painting, 0)
	pause.open()
	await _shot(out, "pausa")
	get_tree().paused = false
	for slot in SaveService.SLOTS:
		saves.delete_slot(slot)
	get_tree().quit()


func _over(menu: MainMenu, screen: Node, out: String, file: String) -> void:
	var column := menu.get_child(1) as Control
	column.visible = false
	add_child(screen)
	await _shot(out, file)
	remove_child(screen)
	screen.queue_free()
	column.visible = true
	get_tree().paused = false


func _shot(out: String, file: String) -> void:
	for i in 40:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join(file + ".png"))
