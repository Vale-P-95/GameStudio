class_name OldWren
extends RefCounted
## For tests of moves the realistic Wren does not have yet (guard, charged blow, second
## weapon, bow, active skills, slide, skid): they run on the body that has them.
## Call [method use] before the player is made and [method restore] after the test.

static var _before: Variant


static func use() -> void:
	if _before == null:
		_before = ProjectSettings.get_setting(RealWren.SETTING, false)
	ProjectSettings.set_setting(RealWren.SETTING, false)


static func restore() -> void:
	if _before != null:
		ProjectSettings.set_setting(RealWren.SETTING, _before)
		_before = null
