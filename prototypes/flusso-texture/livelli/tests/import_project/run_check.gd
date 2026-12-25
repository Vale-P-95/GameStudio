# PROTOTYPE - NOT FOR PRODUCTION
extends Node3D
## Runs inside the throwaway project made by `run.sh`.

var _failed := 0


func _ready() -> void:
	_run.call_deferred()


func _check(condition: bool, text: String) -> void:
	print("ok   " if condition else "FAIL ", text)
	if not condition:
		_failed += 1


func _real_width(texture: Texture2D) -> int:
	return texture.get_image().get_width()


func _frames(count: int) -> void:
	for i: int in count:
		await RenderingServer.frame_post_draw


func _need(streamer: TextureStreamer, needs: Dictionary, frames := 40) -> void:
	for i: int in frames:
		streamer.submit(needs)
		streamer.step(Time.get_ticks_usec() / 1e6)
		await RenderingServer.frame_post_draw


func _photo() -> Image:
	return get_viewport().get_texture().get_image()


func _difference(a: Image, b: Image) -> float:
	return a.compute_image_metrics(b, false).max


func _load_on_thread(path: String) -> Texture2D:
	ResourceLoader.load_threaded_request(path, "", true, ResourceLoader.CACHE_MODE_IGNORE)
	return ResourceLoader.load_threaded_get(path)


func _run() -> void:
	var streamer: TextureStreamer = get_node("/root/Boot").streamer
	await _frames(3)
	var colour: Texture2D = load("res://colour.png")
	var bump: Texture2D = load("res://bump.png")
	_check(colour is CompressedTexture2D and $Quad.strict == colour, "scene and strict export get the same CompressedTexture2D")
	_check(colour.get_size() == Vector2(1024, 512) and _real_width(colour) == 128, "declares 1024, holds 128")
	_check(_real_width(load("res://excluded.png")) == 1024, "excluded one is full")
	_check(_real_width(load("res://lossless.png")) == 1024, "uncompressed one is full")
	var odd: Texture2D = load("res://odd.png")
	_check(_real_width(odd) < 129, "600x300 is streamed, now %d" % _real_width(odd))
	var blurred := _photo()

	await _need(streamer, {"res://colour.png": 0.5, "res://bump.png": 0.5, "res://odd.png": 0.5})
	_check(_real_width(colour) == 1024 and _real_width(bump) == 1024 and _real_width(odd) == 600, "full size after the request")
	var sharp := _photo()
	_check(_difference(blurred, sharp) > 0.05, "the picture changed")

	streamer.loader.exclude("res://colour.png")
	streamer.loader.exclude("res://bump.png")
	var native: Texture2D = ResourceLoader.load("res://colour.png", "", ResourceLoader.CACHE_MODE_IGNORE)
	var native_bump: Texture2D = ResourceLoader.load("res://bump.png", "", ResourceLoader.CACHE_MODE_IGNORE)
	_check(native.get_image().get_data() == colour.get_image().get_data(), "same bytes as the engine loader")
	var material: StandardMaterial3D = $Quad.material_override
	material.albedo_texture = native
	material.normal_texture = native_bump
	await _frames(3)
	_check(_difference(_photo(), sharp) == 0.0, "same picture as the engine loader, normal map included")
	material.albedo_texture = colour
	material.normal_texture = bump
	streamer.include("res://colour.png")
	streamer.include("res://bump.png")

	streamer.drop_after = 0.05
	await _need(streamer, {})
	_check(_real_width(colour) == 128, "dropped when nobody asks")
	await _frames(2)
	_check(_difference(_photo(), blurred) == 0.0, "same picture as before")

	var second := _load_on_thread("res://colour.png")
	_check(second != colour and _real_width(second) == 128, "threaded load of a second copy")
	await _need(streamer, {"res://colour.png": 0.5})
	_check(_real_width(second) == 1024 and _real_width(colour) == 1024, "both copies follow the path")

	# The copy dies while its load is under way.
	streamer.drop_after = 0.05
	await _need(streamer, {})
	streamer.submit({"res://colour.png": 0.5})
	streamer.step(Time.get_ticks_usec() / 1e6)
	second = null
	var before: int = streamer.stats().textures
	await _need(streamer, {"res://colour.png": 0.5})
	_check(streamer.stats().textures == before - 1, "freed during a load: %d -> %d" % [before, streamer.stats().textures])

	ResourceLoader.load("res://colour.png", "", ResourceLoader.CACHE_MODE_REPLACE)
	await _need(streamer, {"res://colour.png": 0.5})
	_check(_real_width(colour) == 1024, "recovers after a reload with CACHE_MODE_REPLACE")
	await _more(streamer, colour, bump, odd)
	print("failed checks: ", _failed)
	get_tree().quit(1 if _failed > 0 else 0)


func _more(streamer: TextureStreamer, colour: Texture2D, bump: Texture2D, odd: Texture2D) -> void:
	# A material is swapped in one frame.
	await _need(streamer, {})
	var linked := streamer.link_material($Quad.material_override)
	_check(linked == PackedStringArray(["res://colour.png", "res://bump.png"]), "link_material finds both maps: %s" % [linked])
	var split := 0
	for i: int in 40:
		streamer.submit({"res://colour.png": 0.5, "res://bump.png": 0.5})
		streamer.step()
		if _real_width(colour) != _real_width(bump):
			split += 1
		await RenderingServer.frame_post_draw
	_check(split == 0 and _real_width(colour) == 1024, "maps of one material always at the same level")

	var stats := streamer.stats()
	_check(stats.textures == 3 and stats.failures == 0 and stats.in_debt == 0 and stats.alive_bytes <= stats.budget_bytes, "stats add up")
	_check(stats.not_streamed.has("res://excluded.png") and stats.not_streamed.has("res://lossless.png"), "stats say what is not streamed")
	streamer.submit({"res://nothing.png": 0.0, "res://odd.png": NAN})
	_check(streamer.stats().unknown_paths == 1, "unknown path counted, NAN accepted")

	# A file that disappears: three tries, then the level stays.
	await _need(streamer, {})
	var chain: CtexChain = streamer._slots[streamer._ids_by_path["res://odd.png"][0]].chain
	var real_path := chain.path
	chain.path = "res://gone.ctex"
	await _need(streamer, {"res://odd.png": 0.0})
	_check(streamer.stats().failures == 3 and _real_width(odd) == 75, "unreadable file: 3 tries, small copy stays")
	chain.path = real_path

	# Excluded while its load is under way.
	streamer.submit({"res://bump.png": 0.5})
	streamer.step()
	streamer.exclude("res://bump.png")
	_check(_real_width(bump) == 1024 and streamer.stats().textures == 2, "excluded while loading: full at once, no more followed")
	await _need(streamer, {}, 5)

	var custom := ShaderMaterial.new()
	custom.shader = Shader.new()
	custom.shader.code = "shader_type spatial; uniform sampler2D map; void fragment() { ALBEDO = texelFetch(map, ivec2(0), 0).rgb; }"
	custom.set_shader_parameter("map", colour)
	streamer.link_material(custom)
	_check(_real_width(colour) == 1024 and streamer.loader.is_excluded("res://colour.png"), "texelFetch shader: excluded and full")

	streamer.submit({"res://odd.png": 0.5})
	streamer.step()
	streamer.uninstall()
	_check(_real_width(odd) == 600 and streamer.stats().textures == 0, "uninstall restores full size, a load under way included")
	streamer.step()
	streamer.uninstall()
	var after: Texture2D = ResourceLoader.load("res://odd.png", "", ResourceLoader.CACHE_MODE_IGNORE)
	_check(_real_width(after) == 600, "engine loader is back")
	streamer.install()
	after = ResourceLoader.load("res://odd.png", "", ResourceLoader.CACHE_MODE_IGNORE)
	_check(_real_width(after) == 75, "install again works")
	await _need(streamer, {"res://odd.png": 0.5})
	_check(_real_width(after) == 600, "and streams")
