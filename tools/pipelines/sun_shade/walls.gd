## The walls and the cliff that keep the sun away, for bake.py: their triangles in the space of the
## land. It runs headless, from the folder of the game:
##
##   godot --headless --path . res://tools/pipelines/sun_shade/walls.tscn -- <folder>
extends Node

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## The cliff, the fronts and the roofs: big, always drawn, and light to draw.
const WALLS := (
	"riva_porto/rupe_|cantina_rupe/|cava_terra/(cava_rupe|cava_fronte|rupe_)|Raccordi/"
	+ "|loggia_pesce/Ombra$|Ombra_(Porta|Rimessa|Case|TorreBase|TorreMuro|Muro(Sud|Nord|Ovest|Est)"
	+ "|Tetto|FronteNord|Rupe|Veleria(Fronte|Retro|Testate|Tetto)|Terrazza)"
)
## Places with the same names where things move or are not worth it.
const LEFT_OUT := "^(Casotto|Relitto)"
const SETTLING := 10


func _ready() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var land := (load(ZONE) as PackedScene).instantiate() as Node3D
	add_child(land)
	for i in SETTLING:
		await get_tree().process_frame
	var wanted := RegEx.create_from_string(WALLS)
	var unwanted := RegEx.create_from_string(LEFT_OUT)
	var points := FileAccess.open(folder.path_join("walls.bin"), FileAccess.WRITE)
	var names: Array[String] = []
	for drawn: MeshInstance3D in land.find_children("*", "MeshInstance3D", true, false):
		var title := String(land.get_path_to(drawn))
		if wanted.search(title) == null or unwanted.search(title) != null:
			continue
		if title.contains("@") or not drawn.is_visible_in_tree():
			continue
		if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			continue
		if drawn.visibility_range_begin > 0.0 or drawn.visibility_range_end > 0.0:
			continue
		names.append(title)
		var place := land.global_transform.affine_inverse() * drawn.global_transform
		points.store_buffer((place * drawn.mesh.get_faces()).to_byte_array())
	var list := FileAccess.open(folder.path_join("walls.json"), FileAccess.WRITE)
	list.store_string(JSON.stringify(names, "\t"))
	get_tree().quit()
