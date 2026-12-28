## Copies the crank clip of the villagers to a file of its own, so that Wren does not load all
## their work. godot --headless --path . -s res://tools/godot/estrai_manovella.gd
extends SceneTree

const FROM := "res://assets/art/3d/characters/villagers/villager_work_anims.glb"
const TO := "res://src/resources/player/turn_crank.res"


func _initialize() -> void:
	var scene := (load(FROM) as PackedScene).instantiate()
	var player := scene.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var clip := player.get_animation(&"Turn_Crank").duplicate(true) as Animation
	clip.loop_mode = Animation.LOOP_LINEAR
	print(clip.track_get_path(0), " ", clip.length, " s ", clip.get_track_count())
	print(ResourceSaver.save(clip, TO, ResourceSaver.FLAG_COMPRESS))
	scene.free()
	quit()
