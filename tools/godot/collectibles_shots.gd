## Evidence of the Stillmere collectibles (D-057): a few pieces where they lie in
## the land, then the notebook tabs after picking them up.
##
## Usage: godot --path . --rendering-driver vulkan --resolution 1280x720 \
##   res://tools/godot/collectibles_shots.tscn -- <out_dir>
extends Node

const WORLD := "res://src/levels/%s/%s_world.tscn"
## Land -> piece -> offset of the camera from it.
const SHOTS := {
	"stillmere":
	{
		&"reed_whistle": Vector3(1.9, 1.5, 1.9),
		&"ribbon_letter": Vector3(1.9, 1.5, 1.9),
		&"tale_landing_stone": Vector3(1.6, 1.4, -3.2),
		&"tale_bone_shrine": Vector3(-2.6, 1.6, 2.8),
		&"sketch_hill_crest": Vector3(2.4, 1.7, 2.4),
		&"ox_bell": Vector3(1.9, 1.5, 1.9),
	},
	"cedar_deep":
	{
		&"cd_stub_glove": Vector3(1.1, 1.0, 1.1),
		&"cd_carved_bird": Vector3(1.1, 1.0, 1.1),
		&"cd_iron_hook": Vector3(1.1, 1.1, 1.1),
		&"cd_tale_cairns": Vector3(1.8, 1.3, 1.8),
		&"cd_tale_seven": Vector3(0.6, 1.3, -2.4),
		&"cd_sketch_fires": Vector3(1.9, 1.5, 1.9),
	},
}

var _out := "user://shots"
var _land := "stillmere"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		_out = args[0]
	if args.size() > 1:
		_land = args[1]
	DirAccess.make_dir_recursive_absolute(_out)
	TranslationServer.set_locale("it")
	var world: StillmereWorld = (load(WORLD % [_land, _land]) as PackedScene).instantiate()
	add_child(world)
	await _wait(5)
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.free()
	get_tree().paused = false
	var camera := Camera3D.new()
	camera.fov = 50.0
	camera.far = 3000.0
	add_child(camera)
	camera.current = true
	await _wait(8)
	var land := world.field.collectibles
	for id: StringName in SHOTS[_land]:
		var spot: CollectibleSpot = null
		for s in land.spots:
			if s.id == id:
				spot = s
		var at := spot.global_position
		print(id, " at ", at, " terrain ", world.height_at(at.x, at.z))
		world.player.global_position = at + Vector3(-1.2, 0.3, 0.6)
		var eye: Vector3 = at + SHOTS[_land][id]
		eye.y = maxf(eye.y, world.height_at(eye.x, eye.z) + 0.6)
		camera.global_position = eye
		camera.look_at(at + Vector3.UP * 0.25)
		await _wait(4)
		_hush()
		await _wait(12)
		_hush()
		await _save(String(id))
	for row: Dictionary in GameSession.collection.rows(_land):
		if String(row["id"]).hash() % 3 != 0:
			GameSession.collection.add(StringName(row["id"]))
	var book := BestiaryPanel.new()
	var books := get_tree().root.find_children("*", "BestiaryPanel", true, false)
	if books.is_empty():
		add_child(book)
	else:
		book.free()
		book = books[0]
	await _wait(5)
	book.toggle()
	var page := book.show_collections()
	await _wait(10)
	page.entry_of(SHOTS[_land].keys()[0]).grab_focus()
	await _wait(8)
	_hush()
	await _save("quaderno_raccolte")
	if _land == "stillmere":
		book.show_kit()
		await _wait(8)
		await _save("quaderno_kit")
		book.show_bench()
		await _wait(8)
		await _save("quaderno_banco")
	get_tree().paused = false
	get_tree().quit()


## The land's own story lines would cover the shots and pause the game.
func _hush() -> void:
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		var script := node.get_script() as Script
		if script != null and script.resource_path.ends_with("dialogue_balloon.gd"):
			node.queue_free()
	get_tree().paused = false


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _save(shot: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_out, shot])
	print("saved ", shot)
