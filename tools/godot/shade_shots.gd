## Pictures of the Hollow Plains with the shadow techniques on and off, from the same eye.
## Usage: godot --path . --resolution 1280x720 res://tools/godot/shade_shots.tscn -- \
##   <out_dir> <view,view> <hour,hour> <mode,mode>
## Modes: "base", or techniques joined with "+": horizon, meadow, crown (nodes of the land with
## `set_enabled(bool)`, named HorizonShadows, MeadowShade, CanopyVolume). "black" paints the leaves
## black: against "base" it tells which pixels are leaves.
## Any other word ("off") is "base" again: after a technique it tells whether all is put back.
## The view "chioma" stands beside the shade of the lone oak, wherever the sun is;
## "chioma_vicino" looks down into it.
extends Node

const Shots := preload("res://tools/godot/hollow_plains_shots.gd")
const NODES := {"horizon": "HorizonShadows", "meadow": "MeadowShade", "crown": "CanopyVolume"}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var camera := Camera3D.new()
	camera.far = 4000.0
	add_child(camera)
	camera.current = true
	var world: HollowPlainsWorld = (
		load("res://src/levels/hollow_plains/hollow_plains_world.tscn").instantiate()
	)
	world.with_player = false
	world.show_poi_labels = false
	add_child(world)
	await get_tree().process_frame
	for node in get_tree().root.find_children("*", "CanvasLayer", true, false):
		(node as CanvasLayer).hide()
	get_tree().paused = false
	var ground := world.terrain.material.shader_override
	ground.code = ground.code.replace("_mipmap_anisotropic", "_mipmap")
	var cycle := world.get_node("DayNightCycle") as DayNightCycle
	for mode in args[3].split(","):
		for key: String in NODES:
			var node := world.find_child(NODES[key], true, false)
			if node != null:
				node.call("set_enabled", key in mode.split("+"))
				if node.has_method("finish"):
					node.call("finish")
		for hour in args[2].split(","):
			world.apply_preset("plains_noon")
			cycle.day_minutes = 0.0
			for i in 2:
				await get_tree().process_frame
			cycle.time_of_day = hour.to_float()
			cycle.apply()
			cycle.holding = true
			# Wind and clouds stand still: two modes differ by the technique alone.
			Engine.time_scale = 0.0
			var clouds := world.find_child("CloudShadows", true, false) as Node3D
			if clouds != null:
				clouds.hide()
			for view_name in args[1].split(","):
				var view: Array = (
					_beside_shade(world, view_name)
					if "chioma" in view_name
					else Shots.VIEWS[view_name]
				)
				camera.fov = view[2]
				camera.global_position = _above(world, view[0])
				camera.look_at(_above(world, view[1]))
				for i in 2:
					await get_tree().process_frame
				for ring in world.ground.grass:
					ring.finish()
				var map: Variant = null
				var horizon := world.find_child("HorizonShadows", true, false)
				if horizon != null:
					map = horizon.get("map")
				var waited := 0
				# Time stands still: the map is told that a tenth of a second went by.
				while map != null and waited < 90 and (waited < 3 or not map.is_settled()):
					map._process(0.1)
					await get_tree().process_frame
					waited += 1
				for i in 3:
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				var file := "%s/%s_%s_%s.png" % [out, view_name, hour, mode]
				get_viewport().get_texture().get_image().save_png(file)
				print("saved ", file, " at ", Time.get_ticks_msec())
	get_tree().quit()


func _above(world: HollowPlainsWorld, at: Vector3) -> Vector3:
	return Vector3(at.x, world.height_at(at.x, at.z) + at.y, at.z)


## The shade of the lone oak seen from the side, at the height of the eyes.
func _beside_shade(world: HollowPlainsWorld, view_name: String) -> Array:
	var oak := Vector3.ZERO
	for tree: Node in world.objects.find_children("Shadow", "MeshInstance3D", true, false):
		var at := (tree as MeshInstance3D).global_position
		if at.distance_to(Vector3(-35, at.y, 247)) < oak.distance_to(Vector3(-35, at.y, 247)):
			oak = Vector3(at.x, 0.0, at.z)
	var away := world.sun.global_basis.z * Vector3(-1, 0, -1)
	away = away.normalized()
	var aside := away.cross(Vector3.UP)
	print("oak ", oak, " sun ", world.sun.global_basis.z)
	if view_name == "chioma_vicino":
		return [oak + away * 5.0 + aside * 8.5 + Vector3.UP * 2.6, oak + away * 5.0, 65.0]
	return [
		oak + away * 7.0 + aside * 12.0 + Vector3.UP * 2.4,
		oak + away * 3.0 + Vector3.UP * 1.6,
		65.0
	]
