## The same eyes of a land with one way of shading after the other, on the same light.
##
## Usage: godot --path . --rendering-method forward_plus --resolution 1920x1080 \
##   res://tools/godot/velatura/compare.tscn -- <land> <out_dir> <zones.json> <mode,mode>
## Modes: `plain`, `sky_shade`, `baked` (Velatura without its network), `velatura`. The baked
## light of a zone is `<out_dir>/<zone>.baked` (32 bit numbers) with its `.json`. For each
## eye it writes `<zone>_<eye>_<mode>.png`, the
## darkness handed to the engine (`.shade.f32`) and the depth. A zone with "film": n takes n
## pictures walking 4 cm at a time, to look for flicker.
extends "res://tools/godot/velatura/capture.gd"

const VelaturaEffect := preload("res://src/rendering/velatura/velatura.gd")
const STEP := 0.04


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	get_tree().node_added.connect(
		func(one: Node) -> void:
			if one is PaintWarmup:
				one.queue_free.call_deferred()
	)
	await _build_land(args[0])
	get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	for i in 3:
		await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(args[1])
	var node: WorldEnvironment = _world.find_children("*", "WorldEnvironment", true, false)[0]
	var shade_tap := DepthTap.new()
	shade_tap.shade = true
	for zone: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(args[2])):
		# For the darkness alone the light of the land is not needed, and each picture is much quicker.
		var plain: bool = zone.get("plain", false)
		_world.get("sun").shadow_enabled = not plain
		get_viewport().debug_draw = (
			Viewport.DEBUG_DRAW_UNSHADED if plain else Viewport.DEBUG_DRAW_DISABLED
		)
		var index := 0
		for eye: Array in zone["eyes"]:
			await _set_light(str(eye[6]))
			camera.fov = eye[5]
			var start := Vector3(eye[0], _floor(eye[0], eye[2]) + eye[1], eye[2])
			camera.global_position = start
			camera.rotation = Vector3(eye[4], eye[3], 0.0)
			for i in 4:
				await get_tree().process_frame
			for ring in _world.ground.grass:
				ring.finish()
			# Leaves and people stay where they are from one way to the next.
			get_tree().paused = true
			for mode in args[3].split(","):
				# A run that was cut short goes on from where it was.
				if FileAccess.file_exists(
					"%s/%s_%02d_%s.json" % [args[1], zone["name"], index, mode]
				):
					continue
				camera.global_position = start
				SkyShade.apply(node, SkyShade.new() if mode == "sky_shade" else null)
				VelaturaEffect.apply(node, _velatura(mode, zone["name"]))
				if node.compositor == null:
					node.compositor = Compositor.new()
				var effects := node.compositor.compositor_effects.filter(
					func(one: CompositorEffect) -> bool: return one != _tap and one != shade_tap
				)
				effects.append_array([_tap, shade_tap])
				node.compositor.compositor_effects = effects
				for i in 2:
					await get_tree().process_frame
				for k in int(zone.get("film", 1)):
					camera.global_position = start + camera.global_basis.x * STEP * k
					var path := "%s/%s_%02d_%s" % [args[1], zone["name"], index, mode]
					if zone.has("film"):
						path += "_%02d" % k
					for tap: Object in [_tap, shade_tap]:
						tap.seen_from = camera.global_transform
						tap.wanted = true
					while _tap.wanted or shade_tap.wanted:
						await get_tree().process_frame
					await get_tree().process_frame
					if not plain:
						get_viewport().get_texture().get_image().save_png(path + ".png")
					FileAccess.open(path + ".shade.f32", FileAccess.WRITE).store_buffer(
						shade_tap.bytes
					)
					FileAccess.open(path + ".f32", FileAccess.WRITE).store_buffer(_tap.bytes)
					var t := camera.global_transform
					FileAccess.open(path + ".json", FileAccess.WRITE).store_string(
						JSON.stringify(
							{
								"size": [_tap.size.x, _tap.size.y],
								"basis": [_list(t.basis.x), _list(t.basis.y), _list(t.basis.z)],
								"origin": _list(t.origin),
								"projection": _rows(_tap.projection)
							}
						)
					)
			get_tree().paused = false
			index += 1
	print("compare: done")
	OS.kill(OS.get_process_id())


func _velatura(mode: String, zone: String) -> Object:
	if mode not in ["velatura", "baked"]:
		return null
	var effect := VelaturaEffect.new()
	effect.with_network = mode == "velatura"
	var file := "%s/%s.baked" % [OS.get_cmdline_user_args()[1], zone]
	var card: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file + ".json"))
	var corner: Array = card["corner"]
	var points: Array = card["points"]
	effect.bake(
		Vector3(corner[0], corner[1], corner[2]),
		Vector3i(points[0], points[1], points[2]),
		FileAccess.get_file_as_bytes(file)
	)
	return effect
