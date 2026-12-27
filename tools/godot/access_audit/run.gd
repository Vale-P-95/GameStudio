## Prints what access finds in the lands.
##
##   godot --headless --path . -s res://tools/godot/access_audit/run.gd -- stillmere narrows
##   godot --headless --path . -s res://tools/godot/access_audit/run.gd -- floors stillmere
##
## `floors` looks at the pieces of the lands one by one, `all` keeps the known exceptions too.
extends SceneTree

## Loaded when the autoloads are there: compiled earlier, the scripts of the lands miss them.
const AUDIT := "res://tools/godot/access_audit/access_audit.gd"
const LANDS: Array[String] = [
	"stillmere", "cedar_deep", "hollow_plains", "eight_vales", "floe", "narrows", "scrivenhold"
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var access: GDScript = load(AUDIT)
	var words := OS.get_cmdline_user_args()
	var lands := LANDS.filter(func(l: String) -> bool: return words.has(l))
	for land: String in lands if not lands.is_empty() else LANDS:
		var from := Time.get_ticks_msec()
		var world: Node3D = load("res://src/levels/%s/%s_world.tscn" % [land, land]).instantiate()
		root.add_child(world)
		await physics_frame
		var audit: RefCounted = access.new(world)
		if words.has("floors"):
			audit.stage_floors()
			await physics_frame
			await physics_frame
			audit.check_floors()
		else:
			audit.prepare()
			await physics_frame
			await physics_frame
			audit.run()
		var found: Array[Dictionary] = audit.findings
		if not words.has("all"):
			found = access.unexplained(land, found)
		for one in found:
			print("FOUND ", land, " | ", access.line(one))
		var seconds := (Time.get_ticks_msec() - from) / 1000.0
		print(
			(
				"LAND %s: %d pezzi, %d segnalazioni, %.0f s"
				% [land, audit.pieces.size(), found.size(), seconds]
			)
		)
		world.free()
		await process_frame
	quit()
