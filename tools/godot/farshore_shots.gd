## Evidence screenshots of the far shore of the Narrows (stilt houses and salt pans).
##
## Usage: godot --path . --rendering-method forward_plus \
##   res://tools/godot/farshore_shots.tscn -- <out_dir> [view,view...]
extends "res://tools/godot/narrows_shots.gd"

## [eye (x, height above ground or sea, z), target (level coordinates), fov, hour].
const FAR_VIEWS := {
	"riva_alto": [Vector3(-22.0, 26.0, 14.0), Vector3(-57.0, 10.0, -19.0), 58.0, "15.5"],
	"palafitte": [Vector3(-32.0, 3.5, 2.0), Vector3(-50.0, 13.0, -22.0), 68.0, "10.0"],
	"saline": [Vector3(-54.0, 4.2, 3.0), Vector3(-63.0, 10.0, -18.0), 68.0, "15.5"],
	"pontile": [Vector3(-54.6, 1.7, 3.0), Vector3(-52.0, 12.0, -24.0), 72.0, "15.5"],
	"dal_porto": [Vector3(20.0, 6.0, -6.0), Vector3(-55.0, 13.0, -20.0), 40.0, "15.5"],
	"argano": [Vector3(-58.6, 2.6, -18.6), Vector3(-64.4, 11.6, -24.2), 64.0, "15.5"],
	"sosta": [Vector3(-43.6, 2.8, -49.6), Vector3(-50.4, 11.6, -44.2), 62.0, "10.0"],
	"bucato": [Vector3(-48.6, 2.4, -48.6), Vector3(-55.2, 11.6, -44.0), 62.0, "10.0"],
	"approdo": [Vector3(-39.5, 3.4, 4.0), Vector3(-47.4, 10.8, -2.2), 56.0, "10.0"],
	"flora": [Vector3(-56.0, 3.2, 9.0), Vector3(-61.0, 10.4, 0.0), 66.0, "15.5"],
}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir := args[0] if args.size() > 0 else "user://shots"
	var wanted := args[1].split(",") if args.size() > 1 else PackedStringArray(FAR_VIEWS.keys())
	DirAccess.make_dir_recursive_absolute(out_dir)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: NarrowsWorld = load("res://src/levels/narrows/narrows_world.tscn").instantiate()
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	# Software Vulkan (lavapipe) is unstable with anisotropy on the ground arrays.
	var ground := world.terrain.material.shader_override
	if ground != null:
		ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "PresetScreen", true, false):
		node.queue_free()
	get_tree().paused = false
	for view_name in wanted:
		var view: Array = FAR_VIEWS[view_name]
		camera.fov = view[2]
		await _set_light(world, view[3])
		world.environment.glow_enabled = false
		world.environment.sky.process_mode = Sky.PROCESS_MODE_QUALITY
		camera.global_position = _above(world, view[0])
		camera.look_at(view[1])
		for i in 4:
			await get_tree().process_frame
		for ring in world.ground.grass:
			ring.finish()
		await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out_dir, view_name])
		print("saved %s" % view_name)
	OS.kill(OS.get_process_id())
