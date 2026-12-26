## Pictures of the test land without any air: `./scatto.sh comune/viste.gd -- [views]`.
extends SceneTree

const Valle := preload("res://comune/valle.gd")


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var land := Valle.build(root)
	for view: String in args if not args.is_empty() else PackedStringArray(Valle.VIEWS.keys()):
		Valle.look(land, view)
		await Valle.shoot(root, "res://out/nuda/%s.png" % view, 6)
		print(view)
	quit()
