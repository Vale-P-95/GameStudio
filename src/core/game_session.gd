## Session state and save/load entry point (autoload "GameSession").
##
## Systems that need saving register a provider with `register_saveable()`:
## any object with `save_state() -> Dictionary` and `load_state(Dictionary)`.
## GameSession never knows what the systems are; it only routes dictionaries
## by key. Reading at rest (story bible) calls `save_game()`.
extends Node

const DEFAULT_SLOT := 0

## Creature and passage definitions, loaded once.
var data := DataRegistry.new()
## File layer. Replace in tests with one pointing at a temp folder.
var save_service := SaveService.new()
## Slot that saving and loading use when none is named.
var active_slot := DEFAULT_SLOT
## The player's book. Saved under "bestiary".
var bestiary := Bestiary.new()
## Coins, materials, kit and weapon rack. Saved under "stores".
var stores := Stores.new()
## Land weapons owned and carried. Saved under "arsenal".
var arsenal := Arsenal.new()
## What people give for the pages of their creatures (§14).
var page_rewards := PageRewards.new(arsenal, stores, bestiary, data)
## Loose objects taken or moved. Saved under "props".
var props := PropState.new()
## Where the great machines have been left. Saved under "machines".
var machines := MachineState.new()
## Wren's skills and points. Saved under "skills".
var skills := SkillTree.new()
var collection := Collection.new()
## Comfort options read by camera and feedback.
var accessibility := AccessibilitySettings.new()
## Onboarding hints, shown once each. Saved under "hints".
var hints := HintBook.new(_load_hints())
## Game language, kept in user settings.
var language := LanguageSettings.new()
## Volume sliders and mono output, kept in user settings.
var audio := AudioVolumes.new()
## The player's own keys and buttons, kept in user settings.
var controls := ControlBindings.new()
## Picture options, kept in user settings.
var graphics := GraphicsSettings.new()
## Camera sensitivity and inversion, kept in user settings.
var camera := CameraSettings.new()
## Lessons of the first quarter hour already given. Saved under "onboarding".
var onboarding := OnboardingState.new()
## Health bar and small map on screen, kept in user settings.
var hud := HudSettings.new()
## The first-launch comfort switches, kept in user settings.
var presets := ComfortPresets.new()
## Places noted on the map and map sheets owned (I-15). Saved under "map".
var map := MapKnowledge.new()
## The leprechaun's bench (I-115). Saved under "cobbler".
var cobbler := CobblerOrders.new()
## What was said and done that later scenes ask about. Saved under "story".
var story := StoryState.new()
## Where Wren was at the last save. Saved under "journey".
var journey := Journey.new()
## Refuges read and roads walked (D-062). Saved under "travel".
var travel := TravelLog.new()

## Which device the player last used, for prompts and menu footers.
var glyphs: InputGlyphs

var _saveables: Dictionary[String, Object] = {}


func _ready() -> void:
	# Prompts follow the device even while a menu holds the game.
	glyphs = InputGlyphs.new()
	glyphs.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(glyphs)
	register_saveable("bestiary", bestiary)
	register_saveable("stores", stores)
	register_saveable("arsenal", arsenal)
	register_saveable("props", props)
	register_saveable("machines", machines)
	register_saveable("skills", skills)
	register_saveable("collection", collection)
	register_saveable("hints", hints)
	register_saveable("onboarding", onboarding)
	register_saveable("map", map)
	register_saveable("cobbler", cobbler)
	register_saveable("story", story)
	register_saveable("journey", journey)
	register_saveable("travel", travel)
	Events.creature_catalogued.connect(cobbler.on_creature_catalogued)
	Events.hit_landed.connect(onboarding.on_hit_landed)
	Events.creature_sighted.connect(func(_id: StringName) -> void: _chime("ui_bestiary_page"))
	Events.game_saved.connect(func(_slot: int) -> void: _chime("ui_save"))
	map.place_noted.connect(func(_id: StringName) -> void: _chime("ui_map_pin"))
	Events.creature_catalogued.connect(skills.on_creature_catalogued)
	Events.creature_catalogued.connect(_on_page_paid)
	language.load_saved()
	audio.load_saved()
	controls.load_saved()
	camera.load_saved()
	hud.load_saved()
	graphics.load_saved()
	graphics.apply_window(get_window())
	add_child(AutoGraphicsDriver.new(graphics))
	accessibility.load_assist()
	Engine.time_scale = accessibility.game_speed
	if presets.load_saved():
		presets.apply(accessibility)
	elif DisplayServer.get_name() != "headless" and Engine.get_write_movie_path() == "":
		open_presets.call_deferred()
	if PlaytestStopwatch.requested():
		get_tree().root.add_child.call_deferred(PlaytestStopwatch.new())


func _unhandled_input(event: InputEvent) -> void:
	# Debug only: reading at rest is the real save (story bible).
	if not OS.is_debug_build():
		return
	if event.is_action_pressed("debug_save"):
		save_game()
	elif event.is_action_pressed("debug_load"):
		load_game()


## Opens the comfort preset screen (first launch, or from the book).
func open_presets() -> PresetScreen:
	var screen := PresetScreen.new()
	get_tree().root.add_child(screen)
	return screen


## Registers `provider` under `key`. Re-registering a key replaces it.
func register_saveable(key: String, provider: Object) -> void:
	assert(provider.has_method("save_state") and provider.has_method("load_state"))
	_saveables[key] = provider


## Removes a provider, e.g. when its scene is freed.
func unregister_saveable(key: String) -> void:
	_saveables.erase(key)


## Collects every provider's state into one Dictionary.
func collect_state() -> Dictionary:
	var state := {}
	for key in _saveables:
		state[key] = _saveables[key].save_state()
	return state


## Hands each provider its part of `state`. A provider whose part is missing
## (or is not a Dictionary) starts anew, not from the game being played.
func apply_state(state: Dictionary) -> void:
	for key in _saveables:
		var part: Variant = state.get(key)
		_saveables[key].load_state(part if part is Dictionary else {})


## Puts every registered system back to the state of a new game. The save on
## disk stays until the next save.
func new_game() -> void:
	for key in _saveables:
		_saveables[key].load_state({})


## Saves every registered system to `slot`, or to `active_slot` if negative.
func save_game(slot: int = -1) -> Error:
	var target := active_slot if slot < 0 else slot
	var err := save_service.save_slot(target, collect_state())
	if err == OK:
		active_slot = target
		Events.game_saved.emit(target)
	return err


## Loads `slot` (or `active_slot` if negative) into every registered system.
## Returns false, changing nothing, if the slot is missing or unreadable.
func load_game(slot: int = -1) -> bool:
	var target := active_slot if slot < 0 else slot
	var state := save_service.load_slot(target)
	if state.is_empty():
		return false
	active_slot = target
	apply_state(state)
	Events.game_loaded.emit(target)
	return true


static func _load_hints() -> Array[HintData]:
	var catalog := load("res://src/resources/hints/onboarding_hints.tres") as HintCatalog
	return catalog.hints if catalog != null else ([] as Array[HintData])


## The people who live with the creature thank Wren, once per page.
func _on_page_paid(creature: StringName) -> void:
	var coins := page_rewards.pay_page(creature)
	if coins > 0:
		Events.margin_note_requested.emit(tr("UI.ARMS.THANKS").format({"count": coins}))


## A paper sound for something noted in the book.
func _chime(sound: String) -> void:
	UiSounds.play(self, sound)
