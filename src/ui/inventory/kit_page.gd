## The notebook's Kit tab (D-057): the four belt slots, what is carried and the
## way into the skill tree. The belt is changed at the bench, at a rest.
class_name KitPage
extends VBoxContainer

var _stores: Stores
var _catalog: ItemCatalog
var _belt: QuickToolBelt
var _skills: SkillTree
var _skills_button: Button


## `belt` may be null where there is no player: the slots are left out.
func setup(stores: Stores, catalog: ItemCatalog, belt: QuickToolBelt, skills: SkillTree) -> void:
	_stores = stores
	_catalog = catalog
	_belt = belt
	_skills = skills


func _ready() -> void:
	add_theme_constant_override("separation", 4)
	if _belt != null:
		_heading("UI.NOTEBOOK.BELT")
		for slot in QuickToolBelt.SLOTS:
			var tool := _belt.tool_at(slot)
			var words := tr("UI.NOTEBOOK.EMPTY_SLOT")
			if tool != null:
				words = (
					"%s  %d/%d"
					% [tr(tool.display_name), _belt.charges(slot), _belt.max_charges(slot)]
				)
			_line("%d.  %s" % [slot + 1, words])
	_heading("UI.NOTEBOOK.CARRIED")
	var any := false
	for item in _catalog.consumables():
		var count: int = _stores.kit.get(item.id, 0)
		if count > 0:
			_line("%s  %d/%d" % [tr(item.display_name), count, _stores.kit_limit(item)])
			any = true
	if not any:
		_line(tr("UI.NOTEBOOK.NOTHING"))
	_skills_button = Button.new()
	_skills_button.text = "UI.SKILLS.OPEN"
	_skills_button.pressed.connect(open_skills)
	_skills_button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	add_child(_skills_button)


## The first thing the pad can reach.
func first_focus() -> Control:
	return _skills_button


func open_skills() -> SkillPanel:
	var panel := SkillPanel.new()
	panel.setup(_skills)
	panel.layer = 12
	add_child(panel)
	panel.closed.connect(_skills_button.grab_focus)
	return panel


func _heading(key: String) -> void:
	add_child(UiKit.label(tr(key), 34, UiKit.title_font()))


func _line(text: String) -> void:
	add_child(UiKit.label(text, 28))
