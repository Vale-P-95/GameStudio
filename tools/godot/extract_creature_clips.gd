## Builds one AnimationLibrary from several rigged GLB files that share a
## skeleton (the Higgsfield 3d_rigging output: one clip per file).
##
## Usage (glTF import needs a renderer; in a container wrap with xvfb-run):
##   godot --path . --rendering-driver opengl3 \
##     -s res://tools/godot/extract_creature_clips.gd -- <out.res> \
##     Idle=/abs/idle.glb:loop Walk=/abs/walk.glb:loop Attack=/abs/attack.glb
## Each clip is renamed, the horizontal motion of the root bone is removed
## (the CharacterBody3D moves the creature, not the clip) and `:loop` marks
## the clip as looping. Mesh and textures are dropped: only tracks are saved.
extends SceneTree

const ROOT_BONE := ":Hips"


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("usage: -- <out.res> Name=/path.glb[:loop] ...")
		quit(1)
		return
	var library := AnimationLibrary.new()
	for spec in args.slice(1):
		var clip := _load_clip(spec)
		if clip.is_empty():
			quit(1)
			return
		library.add_animation(clip.name, clip.animation)
		print("%s  %.2f s  loop=%s" % [clip.name, clip.animation.length, clip.loop])
	var err := ResourceSaver.save(library, args[0])
	print("saved ", args[0], " err ", err)
	quit(0 if err == OK else 1)


func _load_clip(spec: String) -> Dictionary:
	var name_and_path := spec.split("=", true, 1)
	var path := name_and_path[1]
	var loop := path.ends_with(":loop")
	if loop:
		path = path.trim_suffix(":loop")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		push_error("cannot read " + path)
		return {}
	var scene := doc.generate_scene(state)
	var players := scene.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		push_error("no animation in " + path)
		return {}
	var player := players[0] as AnimationPlayer
	var animation := (
		player.get_animation(player.get_animation_list()[0]).duplicate(true) as Animation
	)
	animation.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
	_pin_root(animation)
	scene.free()
	return {"name": StringName(name_and_path[0]), "animation": animation, "loop": loop}


## Keeps the root bone over its first horizontal position (height stays).
static func _pin_root(animation: Animation) -> void:
	for t in animation.get_track_count():
		if animation.track_get_type(t) != Animation.TYPE_POSITION_3D:
			continue
		if not str(animation.track_get_path(t)).ends_with(ROOT_BONE):
			continue
		var first: Vector3 = animation.track_get_key_value(t, 0)
		for k in animation.track_get_key_count(t):
			var v: Vector3 = animation.track_get_key_value(t, k)
			animation.track_set_key_value(t, k, Vector3(first.x, v.y, first.z))
