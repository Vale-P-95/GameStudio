## Writes the project Theme from UiKit:
## godot --headless --path . --script res://tools/godot/build_ui_theme.gd
extends SceneTree


func _initialize() -> void:
	var error := ResourceSaver.save(UiKit.build_theme(), "res://assets/ui/theme.tres")
	print("ui theme: ", error_string(error))
	quit(0 if error == OK else 1)
