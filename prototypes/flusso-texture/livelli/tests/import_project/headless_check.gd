# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## The defects found by the reviews, without a screen: loads, frees and removals of the streamer.
## `run.sh` copies it into the throwaway project and runs it.
##
## Without a renderer `texture_replace` changes nothing that can be read back, so Spy notes the size of
## what was swapped in.

class Spy:
	extends TextureStreamer
	static var widths: Dictionary[int, int] = {}

	func _replace(id: int, texture: Texture2D, fresh: RID) -> void:
		widths[texture.get_instance_id()] = RenderingServer.texture_2d_get(fresh).get_width()
		super(id, texture, fresh)

const FULL := 1024
const TAIL := 128

var _failed := 0


func _initialize() -> void:
	await process_frame
	for test: Callable in [
		_uncovered_goes_full, _array_from_excluded, _uninstall_during_loads, _relative_include,
		_damaged_tail, _free_restores, _reload_without_device, _both_pieces,
	]:
		var before := _failed
		await test.call()
		print("%s %s" % ["ok  " if _failed == before else "FAIL", test.get_method()])
	print("failed checks: ", _failed)
	quit(1 if _failed > 0 else 0)


func _check(condition: bool, text: String) -> void:
	if not condition:
		_failed += 1
		print("     FAIL ", text)


func _streamer(full: Array[String] = []) -> TextureStreamer:
	var made := Spy.new()
	made.tail_side = TAIL
	made.set("always_full", full)
	made.install()
	root.add_child(made)
	return made


func _fresh(path: String) -> Texture2D:
	return ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_IGNORE)


## Side really on the card.
func _width(texture: Texture2D) -> int:
	return Spy.widths.get(texture.get_instance_id(), texture.get_image().get_width())


func _frames(streamer: TextureStreamer, from: float, needs: Dictionary) -> void:
	for i: int in 30:
		streamer.submit(needs)
		streamer.wait_for_loads()
		streamer.step(from + i / 60.0)


## A decal: nobody measures it, so nobody asks for it.
func _uncovered_goes_full() -> void:
	var streamer := _streamer()
	var decal := _fresh("res://decal.png")
	var hidden := _fresh("res://hidden.png")
	_check(_width(decal) == TAIL, "starts small")
	if streamer.has_method("cover"):
		streamer.call("cover", ["res://hidden.png"] as Array[String])
	_frames(streamer, 0.0, {})
	_frames(streamer, 10.0, {})
	_check(_width(decal) == FULL, "the unknown one goes to full size, is %d" % _width(decal))
	_check(_width(hidden) == TAIL, "the measured one stays small, is %d" % _width(hidden))
	_check(streamer.stats().get("uncovered", 0) > FULL * 512 / 2, "its bytes are in stats")
	streamer.free()


func _array_from_excluded() -> void:
	var streamer := _streamer(["res://terrain/*"])
	var grass := _fresh("res://terrain/grass.png")
	var image := grass.get_image()
	_check(image.get_width() == grass.get_width(), "get_image %d, get_width %d" % [image.get_width(), grass.get_width()])
	streamer.free()


## Threads load while the streamer goes away: every texture must come out, and full.
func _uninstall_during_loads() -> void:
	var streamer := _streamer()
	var small := 0
	var missing := 0
	for turn: int in 40:
		for i: int in 16:
			ResourceLoader.load_threaded_request("res://many%d.png" % i, "", true, ResourceLoader.CACHE_MODE_IGNORE)
		OS.delay_usec(turn * 150)
		streamer.uninstall()
		for i: int in 16:
			var texture: Texture2D = ResourceLoader.load_threaded_get("res://many%d.png" % i)
			if texture == null:
				missing += 1
			elif _width(texture) < FULL:
				small += 1
		streamer.install()
	_check(small == 0 and missing == 0, "of 640 textures %d small, %d missing" % [small, missing])
	streamer.free()


func _relative_include() -> void:
	var streamer := _streamer()
	var material := ShaderMaterial.new()
	material.shader = load("res://inc/relative.gdshader")
	material.set_shader_parameter("map", load("res://late.png"))
	streamer.link_material(material)
	_check(streamer.loader.is_excluded("res://late.png"), "textureSize two relative includes down")
	streamer.free()


func _damaged_tail() -> void:
	# The folder survives from one run to the next: a copy damaged then would pass for the good one.
	for name_of: String in DirAccess.get_files_at("user://mip_tails"):
		DirAccess.remove_absolute("user://mip_tails/" + name_of)
	var streamer := _streamer()
	var good := _fresh("res://damaged.png").get_image().get_data()
	var copies := DirAccess.get_files_at("user://mip_tails")
	_check(copies.size() == 1, "%d reduced copies on disk" % copies.size())
	for name_of: String in copies:
		var path := "user://mip_tails/" + name_of
		var bytes := FileAccess.get_file_as_bytes(path)
		for i: int in range(200, bytes.size()):
			bytes[i] = 0
		FileAccess.open(path, FileAccess.WRITE).store_buffer(bytes)
	_check(_fresh("res://damaged.png").get_image().get_data() == good, "a damaged reduced copy is written again")
	streamer.free()


func _free_restores() -> void:
	for how: String in ["free", "queue_free", "with its parent"]:
		var streamer := _streamer()
		var texture := _fresh("res://late.png")
		streamer.submit({"res://late.png": 0.0})
		streamer.step(0.0)
		if how == "free":
			streamer.free()
		elif how == "queue_free":
			streamer.queue_free()
			await process_frame
			await process_frame
		else:
			var parent := Node.new()
			root.add_child(parent)
			streamer.reparent(parent)
			parent.free()
		_check(not is_instance_valid(streamer), how + ": the node is gone")
		_check(_width(texture) == FULL, how + ": full size, is %d" % _width(texture))
		_check(_width(_fresh("res://late.png")) == FULL, how + ": the engine loader is back")
		if is_instance_valid(streamer):
			streamer.uninstall()


## The engine reloads a texture by itself: the streamer must find out, also without a RenderingDevice.
func _reload_without_device() -> void:
	var streamer := _streamer()
	var texture: Texture2D = load("res://seen.png")
	_frames(streamer, 0.0, {"res://seen.png": 0.0})
	_check(streamer.level_of("res://seen.png") == 0, "full before the reload")
	Spy.widths.clear()
	ResourceLoader.load("res://seen.png", "", ResourceLoader.CACHE_MODE_REPLACE)
	streamer.step(20.0)
	_check(streamer.level_of("res://seen.png") == 3, "small after the reload, level %d" % streamer.level_of("res://seen.png"))
	_frames(streamer, 21.0, {"res://seen.png": 0.0})
	_check(_width(texture) == FULL, "and full again")
	streamer.free()


## SceneNeed gives the levels, the streamer obeys: the lines of README.md.
func _both_pieces() -> void:
	var streamer := _streamer()
	var world := Node3D.new()
	root.add_child(world)
	var camera := Camera3D.new()
	world.add_child(camera)
	var need: RefCounted = load("res://scene_need.gd").new()
	need.height = 540.0
	if not need.has_method("add"):
		_check(false, "SceneNeed has no add()")
		return
	node_added.connect(need.add)
	node_removed.connect(need.remove)
	need.refresh(world)
	var seen := _body(world, "res://seen.png", Vector3(0, 0, -2))
	_body(world, "res://hidden.png", Vector3(0, 0, 4))
	var decal := Decal.new()
	decal.texture_albedo = _fresh("res://decal.png")
	world.add_child(decal)
	var clock := 0.0
	for i: int in 400:
		if need.step(500):
			streamer.cover(need.paths())
			streamer.submit(need.levels)
			need.begin(need.poses(camera))
		elif i == 0:
			need.begin(need.poses(camera))
		clock += 1.0 / 60.0
		streamer.wait_for_loads()
		streamer.step(clock)
		OS.delay_usec(200)
	var asked: float = need.levels.get("res://seen.png", -1.0)
	_check(asked >= 0.0 and streamer.level_of("res://seen.png") == maxi(floori(asked - streamer.margin), 0),
		"in view: asked %.2f, has %d" % [asked, streamer.level_of("res://seen.png")])
	_check(streamer.level_of("res://hidden.png") == 3, "behind the camera: small")
	_check(_width(decal.texture_albedo) == FULL, "decal: full")
	_check(streamer.stats().uncovered_paths == ["res://decal.png"], "only the decal is uncovered")
	seen.free()
	world.free()
	need.forget()
	streamer.step(clock)
	_check(streamer.stats().textures == 0, "unloaded land: nothing followed any more")
	streamer.free()


func _body(world: Node3D, path: String, at: Vector3) -> MeshInstance3D:
	var body := MeshInstance3D.new()
	body.mesh = QuadMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_texture = ResourceLoader.load(path, "", ResourceLoader.CACHE_MODE_REUSE)
	body.material_override = material
	body.position = at
	world.add_child(body)
	return body
