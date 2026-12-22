## Evidence screenshots of gathering, the margin note and the binder's bench, on
## a bare stage so it runs without importing the land's models.
##
## Usage: godot --path . --rendering-driver opengl3 --resolution 1280x720 \
##   res://tools/godot/field_kit_shots.tscn -- <out_dir>
extends Node

const DATA := "res://src/levels/stillmere/data/stillmere_gathering.json"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	DirAccess.make_dir_recursive_absolute(out_dir)
	TranslationServer.set_locale("en")
	await _wait(3)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.free()
	get_tree().paused = false
	_stage()
	var catalog := ItemCatalog.new()
	var stores := Stores.new()
	stores.stock_starter(catalog)
	var gathering := Gathering.new()
	add_child(gathering)
	gathering.build(DATA, func(_x: float, _z: float) -> float: return 0.0, -1.0, 2)
	var shown := ["herbs_landing", "rush_shore", "clay_ford", "ash_woods", "cucumber_patch"]
	for point in gathering.points:
		point.visible = shown.has(String(point.name))
		if point.visible:
			point.position = Vector3(-2.4 + 1.2 * shown.find(String(point.name)), 0.0, 0.0)
	var hud := Hud.new()
	add_child(hud)
	var prompt := tr("UI.HUD.GATHER_PROMPT").format({"key": "E", "name": "Healing herbs"})
	Events.action_prompt_changed.emit(prompt)
	Events.margin_note_requested.emit(
		tr("UI.HUD.GATHERED").format({"count": 2, "name": "Healing herbs"})
	)
	await _wait(10)
	await _save(out_dir + "/raccolta.png")
	hud.queue_free()
	stores.add_material(&"herbs", 3)
	var tools: Array[QuickToolData] = []
	for res in DataRegistry.load_dir("res://src/resources/tools"):
		tools.append(res)
	var slots: Array[QuickToolData] = []
	for tool_name in ["bait", "smoke", "cucumber", "bandage"]:
		slots.append(load("res://src/resources/tools/%s.tres" % tool_name))
	var belt := QuickToolBelt.new(slots)
	belt.bind_stores(stores, catalog)
	var bench := BenchPanel.new()
	bench.setup(stores, catalog, belt, tools)
	add_child(bench)
	await _wait(10)
	await _save(out_dir + "/banco.png")
	get_tree().quit()


func _stage() -> void:
	var camera := Camera3D.new()
	camera.position = Vector3(0.0, 2.2, 4.0)
	camera.rotation_degrees.x = -28.0
	add_child(camera)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, 30.0, 0.0)
	sun.shadow_enabled = true
	add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(30.0, 30.0)
	var material := StandardMaterial3D.new()
	material.albedo_color = Color("#7E8F5A")
	plane.material = material
	ground.mesh = plane
	add_child(ground)


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("saved ", path)
