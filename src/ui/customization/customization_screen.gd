## Customization screen: build a weapon from its parts, pick a coat and see
## Wren wear it on a turntable (design section 3 "Costruire da zero" and
## section 6 "Equipaggiamento").
##
## Left: family, head, haft, binding, three graft sockets, the coat, and the
## weapon's numbers. Right: Wren in a SubViewport, turning slowly; drag with
## the mouse to turn by hand. Grafts that wait for a page line or an outcome
## are listed greyed with what they need. All choices go through CustomizationModel.
class_name CustomizationScreen
extends Control

const BODY := "res://assets/art/3d/characters/wren/char_wren_v01.glb"
const IDLE_CLIP := &"Sword_Idle"
## Turntable speed in radians per second.
@export var spin_speed := 0.5

var model := CustomizationModel.new()
var rig: EquipmentRig

var _family: OptionButton
var _slots: Dictionary[WeaponPart.Slot, OptionButton] = {}
var _graft_buttons: Array[OptionButton] = []
var _outfit: OptionButton
var _wear: OptionButton
var _stats: Label
var _note: Label
var _turntable: Node3D
var _dragging := false
var _anim: AnimationPlayer


func _ready() -> void:
	model.load_all()
	_build_ui()
	_build_preview()
	_refresh_all()


func _process(delta: float) -> void:
	if not _dragging and _turntable != null:
		_turntable.rotate_y(spin_speed * delta)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_dragging = event.pressed
	elif event is InputEventMouseMotion and _dragging:
		_turntable.rotate_y(event.relative.x * 0.01)


## Rebuilds the weapon shown in Wren's hands from the model.
func refresh_preview() -> void:
	var weapon := model.build()
	rig.show_weapons(weapon, [], null)
	_play_idle()
	var lines := model.stats_lines(weapon)
	_stats.text = "\n".join(lines) if not lines.is_empty() else "Incomplete weapon"
	_note.text = (
		""
		if model.is_playable(model.family_id)
		else "Preview only: this family has no moveset yet."
	)


func _build_ui() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(row)
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(380, 0)
	var style := UiPalette.box(UiPalette.PAPER, UiPalette.SEPIA, 2)
	style.set_content_margin_all(16.0)
	panel.add_theme_stylebox_override("panel", style)
	row.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	panel.add_child(column)
	column.add_child(_title("Binder's bench"))
	_family = _option(column, "Family")
	_family.item_selected.connect(_on_family_selected)
	for slot: WeaponPart.Slot in [
		WeaponPart.Slot.HEAD, WeaponPart.Slot.HAFT, WeaponPart.Slot.BINDING
	]:
		var button := _option(column, String(WeaponPart.Slot.keys()[slot]).capitalize())
		button.item_selected.connect(_on_part_selected.bind(slot))
		_slots[slot] = button
	for i in Weapon.MAX_GRAFTS:
		var button := _option(column, "Graft %d" % (i + 1))
		button.item_selected.connect(_on_graft_selected.bind(i))
		_graft_buttons.append(button)
	_outfit = _option(column, "Coat")
	_outfit.item_selected.connect(_on_outfit_selected)
	_wear = _option(column, "Land wear")
	_wear.item_selected.connect(_on_wear_selected)
	_stats = _label(column, "")
	_note = _label(column, "")
	_note.add_theme_color_override("font_color", UiPalette.GRAPHITE)
	var view := SubViewportContainer.new()
	view.stretch = true
	view.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	view.mouse_filter = Control.MOUSE_FILTER_PASS
	row.add_child(view)
	var viewport := SubViewport.new()
	viewport.name = "Preview"
	viewport.own_world_3d = true
	viewport.msaa_3d = Viewport.MSAA_2X
	view.add_child(viewport)


func _build_preview() -> void:
	var viewport: SubViewport = find_child("Preview", true, false)
	var world := Node3D.new()
	viewport.add_child(world)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = UiPalette.PAPER.darkened(0.12)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(1, 0.96, 0.9)
	env.environment.ambient_light_energy = 0.6
	world.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40, 30, 0)
	sun.light_energy = 1.3
	world.add_child(sun)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 1.0, 3.8)
	camera.fov = 40.0
	world.add_child(camera)
	camera.look_at(Vector3(0, 0.95, 0))
	_turntable = Node3D.new()
	_turntable.name = "Turntable"
	world.add_child(_turntable)
	var body := (load(BODY) as PackedScene).instantiate() as Node3D
	_turntable.add_child(body)
	var player := body.find_children("*", "AnimationPlayer", true, false)
	if not player.is_empty():
		_anim = player[0] as AnimationPlayer
	rig = EquipmentRig.new()
	rig.skeleton = body.find_children("*", "Skeleton3D", true, false)[0]
	var hand := Node3D.new()
	hand.name = "PoleSocket"
	var grip: Transform3D = rig.off_hand_offset
	grip.origin.x = -grip.origin.x
	hand.transform = grip
	rig.slot(&"DEF-hand.R").add_child(hand)
	rig.hand_mount = hand
	add_child(rig)


## Wren holds the weapon in the family's grip idle (Sword_Idle when none).
func _play_idle() -> void:
	if _anim == null:
		return
	var clip := PlayerAnimator.idle_clip(model.family_id, IDLE_CLIP)
	if not _anim.has_animation(clip):
		clip = IDLE_CLIP
	if not _anim.has_animation(clip) or _anim.current_animation == clip:
		return
	_anim.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_anim.play(clip)


func _refresh_all() -> void:
	_family.clear()
	for id in model.family_ids():
		var label := model.families[id].display_name
		_family.add_item(label if model.is_playable(id) else label + " (preview)")
	_family.select(model.family_ids().find(model.family_id))
	_fill_parts()
	for button in _graft_buttons:
		button.clear()
		button.add_item("(empty)")
		for graft in model.grafts:
			var reason := model.lock_reason(graft)
			if reason.is_empty():
				button.add_item(graft.display_name)
				continue
			# Locked: greyed and not selectable, with what it waits for.
			button.add_item("%s (locked: %s)" % [graft.display_name, reason])
			var item := button.item_count - 1
			button.set_item_disabled(item, true)
			button.set_item_tooltip(item, "Needs: " + reason)
		button.select(0)
	_outfit.clear()
	for look in model.outfits:
		_outfit.add_item(look.display_name)
	_outfit.select(model.outfits.find(model.outfit))
	rig.apply_outfit(model.outfit)
	_wear.clear()
	_wear.add_item("(clean)")
	for look in model.wears:
		_wear.add_item("%s: %s" % [look.land, look.display_name])
	_wear.select(model.wears.find(model.wear) + 1)
	rig.apply_wear(model.wear)
	refresh_preview()


func _fill_parts() -> void:
	var chosen := {
		WeaponPart.Slot.HEAD: model.head,
		WeaponPart.Slot.HAFT: model.haft,
		WeaponPart.Slot.BINDING: model.binding,
	}
	for slot: WeaponPart.Slot in _slots:
		var button := _slots[slot]
		button.clear()
		var options := model.parts_for(slot)
		for part in options:
			button.add_item(part.display_name)
		button.select(options.find(chosen[slot]))


func _on_family_selected(index: int) -> void:
	model.select_family(model.family_ids()[index])
	_fill_parts()
	refresh_preview()


func _on_part_selected(index: int, slot: WeaponPart.Slot) -> void:
	model.select_part(model.parts_for(slot)[index])
	refresh_preview()


func _on_graft_selected(index: int, socket: int) -> void:
	model.select_graft(socket, model.grafts[index - 1] if index > 0 else null)
	refresh_preview()


func _on_outfit_selected(index: int) -> void:
	model.outfit = model.outfits[index]
	rig.apply_outfit(model.outfit)


func _on_wear_selected(index: int) -> void:
	model.wear = model.wears[index - 1] if index > 0 else null
	rig.apply_wear(model.wear)


func _title(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 26)
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	return label


func _label(parent: Node, text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD
	label.add_theme_color_override("font_color", UiPalette.SEPIA)
	parent.add_child(label)
	return label


func _option(parent: Node, caption: String) -> OptionButton:
	_label(parent, caption)
	var button := OptionButton.new()
	button.name = caption.replace(" ", "")
	parent.add_child(button)
	return button
