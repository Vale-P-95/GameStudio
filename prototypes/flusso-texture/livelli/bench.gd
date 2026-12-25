# PROTOTYPE - NOT FOR PRODUCTION
extends Node
## Where the time of one load goes: read, texture creation, swap, and the redraw of N materials that use it.
## `bash ../../../tools/godot/model_lab/godot_forward.sh --path . res://bench.tscn`

func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false
	var chain := CtexChain.open("/tmp/flusso-livelli/m0_colour.ctex")
	for level: int in [4, 2, 1, 0, 0, 0]:
		var t0 := Time.get_ticks_usec()
		var image := chain.read_tail(level)
		var t1 := Time.get_ticks_usec()
		var rid := RenderingServer.texture_2d_create(image)
		var t2 := Time.get_ticks_usec()
		RenderingServer.force_draw(false)
		RenderingServer.free_rid(rid)
		print("level %d %.1f MB read %.2f ms create %.2f ms" % [level, chain.bytes_from(level) / 1048576.0, (t1 - t0) / 1e3, (t2 - t1) / 1e3])
	for count: int in [1, 50, 200, 1000]:
		for maps: int in [1, 3]:
			_bench_materials(count, maps, chain)
	get_tree().quit()


## `count` different materials that share the same `maps` textures, all swapped in one frame.
func _bench_materials(count: int, maps: int, chain: CtexChain) -> void:
	var holder := Node3D.new()
	add_child(holder)
	var camera := Camera3D.new()
	camera.position.z = 60.0
	holder.add_child(camera)
	camera.make_current()
	var textures: Array[ImageTexture] = []
	for i: int in maps:
		textures.append(ImageTexture.create_from_image(chain.read_tail(4)))
	var mesh := QuadMesh.new()
	mesh.size = Vector2(0.2, 0.2)
	for i: int in count:
		var material := StandardMaterial3D.new()
		material.albedo_texture = textures[0]
		if maps == 3:
			material.roughness_texture = textures[1]
			material.metallic_texture = textures[2]
		var instance := MeshInstance3D.new()
		instance.mesh = mesh
		instance.material_override = material
		instance.position = Vector3(i % 40 - 20, i / 40 - 12, 0)
		holder.add_child(instance)
	for i: int in 6:
		RenderingServer.force_draw(false)
	var plain := PackedFloat64Array()
	var after := PackedFloat64Array()
	var swaps := PackedFloat64Array()
	for i: int in 15:
		plain.append(_timed_draw())
		var fresh: Array[RID] = []
		for map: int in maps:
			fresh.append(RenderingServer.texture_2d_create(chain.read_tail(4)))
		var start := Time.get_ticks_usec()
		for map: int in maps:
			RenderingServer.texture_replace(textures[map].get_rid(), fresh[map])
		swaps.append((Time.get_ticks_usec() - start) / 1e3)
		after.append(_timed_draw())
	plain.sort()
	after.sort()
	swaps.sort()
	print("materials %d, maps %d: replace %.3f ms, draw call %.2f -> %.2f ms (medians of 15)" % [count, maps, swaps[7], plain[7], after[7]])
	holder.free()


# The pause lets the software renderer finish the previous frames: otherwise the draw waits for them.
func _timed_draw() -> float:
	OS.delay_msec(40)
	var start := Time.get_ticks_usec()
	RenderingServer.force_draw(false)
	return (Time.get_ticks_usec() - start) / 1e3
