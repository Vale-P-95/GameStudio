## Minimal combat HUD on paper (design/mechanics/meccaniche-di-gioco.md,
## section 8 "HUD"): Ink and stamina lines bottom left, Flow above them,
## the locked creature's name and Resolve top centre, the formula prompt,
## and a margin note when a page line is written.
##
## Listens to the player's components and to Events; owns no game state.
class_name Hud
extends CanvasLayer

const NOTE_TIME := 4.0

@export var player: Player

var _ink_bar: ProgressBar
var _stamina_bar: ProgressBar
var _flow_bar: ProgressBar
var _passage_label: Label
var _target_box: VBoxContainer
var _target_name: Label
var _target_bar: ProgressBar
var _prompt: Label
var _formula_bar: ProgressBar
var _note: PanelContainer
var _note_label: Label
var _note_tween: Tween


func _ready() -> void:
	_build()
	Events.page_line_unlocked.connect(_on_page_line)
	Events.creature_catalogued.connect(_on_catalogued)
	Events.passage_granted.connect(_on_passage_granted)
	if player == null:
		return
	player.health.health_changed.connect(_on_ratio.bind(_ink_bar))
	player.stamina.changed.connect(_on_ratio.bind(_stamina_bar))
	player.flow.changed.connect(_on_ratio.bind(_flow_bar))
	player.formula_progress.connect(_on_formula_progress)
	_flow_bar.value = player.flow.ratio()


func _process(_delta: float) -> void:
	if player == null:
		return
	_update_target()
	_update_prompt()
	var caster := player.passage_caster
	if caster != null and caster.technique != null:
		_passage_label.text = "[F] %s" % caster.technique.display_name
		_passage_label.modulate.a = 1.0 if caster.can_cast() else 0.4


## Text of the margin note currently shown ("" if none). For tests.
func note_text() -> String:
	return _note_label.text if _note.visible else ""


func _update_target() -> void:
	var target := player.lock_on.target
	var resolve: ResolveComponent = target.get("resolve") if target != null else null
	_target_box.visible = resolve != null
	if resolve == null:
		return
	var data: CreatureData = target.get("data")
	_target_name.text = data.display_name if data != null else String(target.name)
	_target_bar.value = resolve.ratio()


func _update_prompt() -> void:
	if player.state == Player.State.FORMULA:
		return
	var candidate := player.formula_candidate()
	_prompt.visible = candidate != null
	_formula_bar.visible = false
	if candidate != null:
		_prompt.text = "Hold [E] to speak the formula"


func _on_ratio(current: float, maximum: float, bar: ProgressBar) -> void:
	bar.value = current / maximum if maximum > 0.0 else 0.0


func _on_formula_progress(ratio: float) -> void:
	_formula_bar.visible = ratio >= 0.0
	_prompt.visible = ratio >= 0.0
	if ratio >= 0.0:
		_prompt.text = "Speaking the formula..."
		_formula_bar.value = ratio


func _on_page_line(creature_id: StringName, line_id: StringName) -> void:
	var data := GameSession.data.get_creature(creature_id)
	if data == null:
		return
	var line := data.get_line(line_id)
	if line != null:
		_show_note("%s, new line:\n%s" % [data.display_name, line.text])


func _on_catalogued(creature_id: StringName) -> void:
	var data := GameSession.data.get_creature(creature_id)
	var creature_name := data.display_name if data != null else String(creature_id)
	_show_note("%s is back on its page." % creature_name)


func _on_passage_granted(passage_id: StringName) -> void:
	var passage := GameSession.data.get_passage(passage_id)
	if passage != null:
		_show_note("Passage learned: %s\n%s" % [passage.display_name, passage.description])


func _show_note(text: String) -> void:
	_note_label.text = text
	_note.visible = true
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

	# Bottom left: Flow drop, Ink line, graphite stamina line.
	var vitals := VBoxContainer.new()
	vitals.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	vitals.position = Vector2(32, -110)
	vitals.grow_vertical = Control.GROW_DIRECTION_BEGIN
	vitals.add_theme_constant_override("separation", 6)
	root.add_child(vitals)
	_passage_label = _label(16, UiPalette.SEPIA)
	vitals.add_child(_passage_label)
	_flow_bar = UiPalette.line_bar(UiPalette.GOLD, Vector2(140, 8))
	_flow_bar.value = 0.0
	vitals.add_child(_flow_bar)
	_ink_bar = UiPalette.line_bar(UiPalette.LIVING_INK, Vector2(280, 12))
	vitals.add_child(_ink_bar)
	_stamina_bar = UiPalette.line_bar(UiPalette.GRAPHITE, Vector2(220, 6))
	vitals.add_child(_stamina_bar)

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

	# Lower centre: formula prompt and progress.
	var centre := VBoxContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	centre.position.y = -150
	centre.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(centre)
	_prompt = _label(20, UiPalette.SEPIA)
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.visible = false
	centre.add_child(_prompt)
	_formula_bar = UiPalette.line_bar(UiPalette.GOLD, Vector2(260, 8))
	_formula_bar.value = 0.0
	_formula_bar.visible = false
	centre.add_child(_formula_bar)

	# Right margin: the note that appears and withdraws.
	_note = PanelContainer.new()
	_note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_note.position = Vector2(-380, -60)
	_note.custom_minimum_size = Vector2(340, 0)
	var style := UiPalette.box(Color(UiPalette.PAPER, 0.92), UiPalette.SEPIA, 1)
	style.set_content_margin_all(12.0)
	_note.add_theme_stylebox_override("panel", style)
	_note.visible = false
	root.add_child(_note)
	_note_label = _label(17, UiPalette.SEPIA)
	_note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_note.add_child(_note_label)


func _label(size: int, color: Color) -> Label:
	var label := Label.new()
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", Color(UiPalette.PAPER, 0.8))
	label.add_theme_constant_override("outline_size", 4)
	return label
