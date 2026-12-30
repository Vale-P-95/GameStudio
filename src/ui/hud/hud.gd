## Minimal combat HUD on paper (design/mechanics/meccaniche-di-gioco.md,
## section 8 "HUD"): Ink and stamina lines bottom left, Flow above them,
## the locked creature's name and Resolve top centre, the formula prompt,
## a margin note when a page line is written, and the one-line onboarding
## hint at the bottom (design/levels/stillmere/onboarding-15-minuti.md, section 5).
## Every visible text goes through tr() with an AREA.ENTITY.FIELD key.
##
## Listens to the player's components and to Events; owns no game state.
class_name Hud
extends CanvasLayer

const NOTE_TIME := 4.0
## Screens that need a clear view hide every HUD in this group.
const GROUP := &"hud"

@export var player: Player

var _ink_lines: InkLines
var _vitals_sheet: PaperPanel
var _minimap: Minimap
var _passage_label: Label
var _target_box: VBoxContainer
var _target_name: Label
var _target_bar: ProgressBar
var _prompt: PromptSlip
var _formula_bar: ProgressBar
var _note: PromptSlip
var _note_label: Label
var _note_tween: Tween
var _hint: PromptSlip
var _crosshair: Crosshair
var _action_text: String = ""


func _ready() -> void:
	add_to_group(GROUP)
	_build()
	GameSession.hud.changed.connect(_apply_settings)
	_apply_settings()
	Events.page_line_unlocked.connect(_on_page_line)
	Events.creature_catalogued.connect(_on_catalogued)
	Events.passage_granted.connect(_on_passage_granted)
	Events.creature_fled.connect(_on_creature_fled)
	Events.action_prompt_changed.connect(_on_action_prompt)
	Events.margin_note_requested.connect(_show_note)
	GameSession.hints.shown.connect(_on_hint_shown)
	GameSession.hints.cleared.connect(_on_hint_cleared)
	GameSession.glyphs.device_changed.connect(_on_device_changed)
	if GameSession.hints.current != null:
		_on_hint_shown(GameSession.hints.current)
	if player == null:
		return
	player.health.health_changed.connect(_ink_lines.set_ink)
	player.stamina.changed.connect(_on_ratio.bind(_ink_lines.set_stamina))
	player.flow.changed.connect(_on_ratio.bind(_ink_lines.set_flow))
	player.formula_progress.connect(_on_formula_progress)
	var health := player.health
	_ink_lines.set_ink(
		health.current if health.current >= 0.0 else health.max_health, health.max_health
	)
	_ink_lines.set_stamina(player.stamina.ratio())
	_ink_lines.set_flow(player.flow.ratio())
	_ink_lines.snap()


## Shows or puts away what the player chose in the options.
func _apply_settings() -> void:
	_vitals_sheet.visible = GameSession.hud.vitals
	_minimap.visible = GameSession.hud.minimap


func _process(_delta: float) -> void:
	if player == null:
		return
	_update_target()
	_update_prompt()
	_update_crosshair()
	var caster := player.passage_caster
	if caster != null and caster.technique != null:
		var key := HintData.key_label(&"passage")
		_passage_label.text = "[%s] %s" % [key, caster.technique.display_name]
		_passage_label.modulate.a = 1.0 if caster.can_cast() else 0.4


## Text of the margin note currently shown ("" if none). For tests.
func note_text() -> String:
	return _note_label.text if _note.visible else ""


## Text of the hint line currently shown ("" if none). For tests.
func hint_text() -> String:
	return _hint.label.text if _hint.visible else ""


func _update_target() -> void:
	var target := player.lock_on.target
	var resolve: ResolveComponent = target.get("resolve") if target != null else null
	_target_box.visible = resolve != null
	if resolve == null:
		return
	var data: CreatureData = target.get("data")
	var title := data.display_name if data != null else String(target.name)
	var part := player.lock_on.locked_part()
	if part != null:
		title += " · " + tr(part.part_name)
	_target_name.text = title
	_target_bar.value = resolve.ratio()


func _update_prompt() -> void:
	if player.state == Player.State.FORMULA:
		return
	var candidate := player.formula_candidate()
	_prompt.visible = candidate != null or _action_text != ""
	_prompt.label.text = _action_text
	_formula_bar.visible = false
	if candidate != null:
		_prompt.label.text = tr("UI.HUD.FORMULA_PROMPT").format(
			{"key": HintData.key_label(&"interact")}
		)


## Text of the prompt line ("" if hidden). For tests.
func prompt_text() -> String:
	return _prompt.label.text if _prompt.visible else ""


func _on_action_prompt(text: String) -> void:
	_action_text = text


func _on_ratio(current: float, maximum: float, setter: Callable) -> void:
	setter.call(InkLines.ratio_of(current, maximum))


func _on_formula_progress(ratio: float) -> void:
	_formula_bar.visible = ratio >= 0.0
	_prompt.visible = ratio >= 0.0
	if ratio >= 0.0:
		_prompt.label.text = tr("UI.HUD.FORMULA_SPEAKING")
		_formula_bar.value = ratio


func _on_page_line(creature_id: StringName, line_id: StringName) -> void:
	var data := GameSession.data.get_creature(creature_id)
	if data == null:
		return
	var line := data.get_line(line_id)
	if line != null:
		_show_note(tr("UI.HUD.NEW_LINE").format({"creature": data.display_name, "line": line.text}))


func _on_catalogued(creature_id: StringName) -> void:
	var data := GameSession.data.get_creature(creature_id)
	var creature_name := data.display_name if data != null else String(creature_id)
	_show_note(tr("UI.HUD.BACK_ON_PAGE").format({"creature": creature_name}))


func _on_creature_fled(creature_id: StringName) -> void:
	var data := GameSession.data.get_creature(creature_id)
	var creature_name := data.display_name if data != null else String(creature_id)
	_show_note(tr("UI.HUD.CREATURE_FLED").format({"creature": creature_name}))


func _on_passage_granted(passage_id: StringName) -> void:
	var passage := GameSession.data.get_passage(passage_id)
	if passage != null:
		var text := tr("UI.HUD.PASSAGE_LEARNED")
		_show_note(text.format({"name": passage.display_name, "description": passage.description}))


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED and _hint != null and _hint.visible:
		_on_hint_shown(GameSession.hints.current)


func _on_device_changed(_device: InputGlyphs.Device) -> void:
	if _hint.visible:
		_on_hint_shown(GameSession.hints.current)


func _on_hint_shown(hint_data: HintData) -> void:
	if hint_data == null:
		return
	_hint.write(hint_data.text(tr))


func _on_hint_cleared(_hint_data: HintData) -> void:
	_hint.hide()


func _show_note(text: String) -> void:
	_note_label.text = text
	_note.visible = true
	_note.reset_size.call_deferred()
	if _note_tween != null:
		_note_tween.kill()
	_note.modulate.a = 1.0
	_note_tween = create_tween()
	_note_tween.tween_interval(NOTE_TIME)
	_note_tween.tween_property(_note, "modulate:a", 0.0, 0.6)
	_note_tween.tween_callback(_note.hide)


func _build() -> void:
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	_crosshair = Crosshair.new()
	_crosshair.visible = false
	root.add_child(_crosshair)

	# Bottom right: quick-tool wheel, shown when a tool is pressed or used.
	var wheel := ToolWheel.new()
	wheel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	wheel.offset_left = -260
	wheel.offset_top = -260
	wheel.offset_right = -20
	wheel.offset_bottom = -20
	root.add_child(wheel)
	if player != null:
		wheel.bind(player)

	# Beside the wheel: the sling ammunition loaded now.
	var badge := SlingAmmoBadge.new()
	badge.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	badge.offset_left = -430
	badge.offset_top = -140
	badge.offset_right = -270
	badge.offset_bottom = -20
	root.add_child(badge)
	if player != null:
		badge.bind(player)

	var landing := SlingLanding.new()
	landing.player = player
	add_child(landing)
	root.add_child(CreatureMarkSigns.new())
	var markers := CombatMarkers.new()
	markers.player = player
	root.add_child(markers)

	_minimap = Minimap.new()
	_minimap.player = player
	root.add_child(_minimap)

	# Bottom left, on a slip of parchment: Flow drop, Ink line, graphite stamina line.
	_vitals_sheet = PaperPanel.new(&"slip", Vector2(32, 26))
	_vitals_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vitals_sheet.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_vitals_sheet.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_vitals_sheet.offset_left = 18
	_vitals_sheet.offset_bottom = -18
	root.add_child(_vitals_sheet)
	var vitals := VBoxContainer.new()
	vitals.add_theme_constant_override("separation", 6)
	_vitals_sheet.add_child(vitals)
	_passage_label = _label(16, UiPalette.SEPIA)
	vitals.add_child(_passage_label)
	_ink_lines = InkLines.new()
	vitals.add_child(_ink_lines)

	# Top centre: locked creature.
	_target_box = VBoxContainer.new()
	_target_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_target_box.position.y = 24
	_target_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_target_box.visible = false
	root.add_child(_target_box)
	_target_name = _label(22, UiPalette.SEPIA)
	_target_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_target_box.add_child(_target_name)
	_target_bar = UiPalette.line_bar(UiPalette.LIVING_INK, Vector2(360, 8))
	_target_box.add_child(_target_bar)

	# Lower centre, growing upwards: the prompt, the formula being spoken and
	# the one-line hint. One column, so they never lie on top of each other.
	var centre := VBoxContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	centre.grow_horizontal = Control.GROW_DIRECTION_BOTH
	centre.grow_vertical = Control.GROW_DIRECTION_BEGIN
	centre.offset_bottom = -18
	centre.alignment = BoxContainer.ALIGNMENT_END
	centre.add_theme_constant_override("separation", 8)
	root.add_child(centre)
	_prompt = PromptSlip.new(32)
	_prompt.visible = false
	centre.add_child(_prompt)
	_formula_bar = UiPalette.line_bar(UiPalette.GOLD, Vector2(260, 8))
	_formula_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_formula_bar.value = 0.0
	_formula_bar.visible = false
	centre.add_child(_formula_bar)
	_hint = PromptSlip.new(30)
	_hint.visible = false
	# Narrow enough to clear the vitals slip and the sling medallion.
	_hint.label.custom_minimum_size.x = 400
	_hint.label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	centre.add_child(_hint)

	# Right margin: the note that appears and withdraws.
	_note = PromptSlip.new(28)
	_note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_note.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_note.grow_vertical = Control.GROW_DIRECTION_BOTH
	_note.offset_right = -24
	_note.visible = false
	root.add_child(_note)
	_note_label = _note.label
	_note_label.custom_minimum_size.x = 300
	_note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func _label(size: int, color: Color) -> Label:
	var label := Label.new()
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", Color(UiPalette.PAPER, 0.8))
	label.add_theme_constant_override("outline_size", 4)
	return label


## Shows the sling crosshair while Wren aims, coloured by what it points at.
func _update_crosshair() -> void:
	var aiming := player.is_aiming() and player.camera_rig != null
	_crosshair.visible = aiming
	if not aiming:
		return
	var hit := player.camera_rig.aim_hit()
	_crosshair.kind = Crosshair.kind_for(hit.get("collider"))
	_crosshair.charge = player.sling_charge()


## True while the crosshair is on screen. For tests.
func crosshair_visible() -> bool:
	return _crosshair != null and _crosshair.visible
