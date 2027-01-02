## The walls and the cliff that keep the sun away, for bake.py: their triangles in the space of the
## land. Then all that throws a shadow and never moves, to tell which of it stands behind them.
## It runs headless, from the folder of the game:
##
##   godot --headless --path . res://tools/pipelines/sun_shade/walls.tscn -- <folder>
extends Node

const ZONE := "res://src/levels/narrows_porto/zone/narrows_zone.tscn"
## The cliff, the fronts and the roofs: big, always drawn, and light to draw.
const WALLS := (
	"riva_porto/rupe_|cantina_rupe/|cava_terra/(cava_rupe|cava_fronte|rupe_)|Raccordi/"
	+ "|loggia_pesce/Ombra$|scaletta/Ombra_(Grotta|Pilastri|Nicchia)$|banchina/Ombra_Banchina$"
	+ "|Ombra_(Porta|Rimessa|Case|TorreBase|TorreMuro|Muro(Sud|Nord|Ovest|Est)"
	+ "|Tetto|FronteNord|Rupe|Veleria(Fronte|Retro|Testate|Tetto)|Terrazza)"
)
## Places with the same names where things move or are not worth it.
const LEFT_OUT := "^(Casotto|Relitto)"
const SETTLING := 12
## How much the wind moves what its paint bends (m), and the slack left to what stands still.
const WINDY := 0.5
const STILL := 0.2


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
	var sides := FileAccess.open(folder.path_join("sides.bin"), FileAccess.WRITE)
	var names: Array[String] = []
	var sizes: PackedInt32Array = []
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
		sizes.append(0)
		var place := land.global_transform.affine_inverse() * drawn.global_transform
		for surface in drawn.mesh.get_surface_count():
			var tool := SurfaceTool.new()
			tool.create_from(drawn.mesh, surface)
			var faces := place * tool.commit().get_faces()
			points.store_buffer(faces.to_byte_array())
			var seen: PackedByteArray = []
			seen.resize(faces.size() / 3)
			seen.fill(1 if _throws_from_behind(drawn, surface) else 0)
			sides.store_buffer(seen)
			sizes[-1] += seen.size()
	var list := FileAccess.open(folder.path_join("walls.json"), FileAccess.WRITE)
	list.store_string(JSON.stringify(names, "\t"))
	var counts := FileAccess.open(folder.path_join("wall_sizes.json"), FileAccess.WRITE)
	counts.store_string(JSON.stringify(sizes))
	_write_things(land, folder)
	get_tree().quit()


## things.json: for each thing its key, its shape and where it stands, once or many times.
## shapes.bin: the corners of the triangles of each shape.
func _write_things(land: Node3D, folder: String) -> void:
	var still := SunShade.still_things(land, SunShade.PLAIN_LAYER | ShorePlants.LOW_LAYER)
	for room: LitRoom in land.find_children("*", "LitRoom", true, false):
		for piece: GeometryInstance3D in room.find_children("*", "MeshInstance3D", true, false):
			if piece.layers & LitRoom.SHAPE_LAYER:
				still.append(piece)
	var into := land.global_transform.affine_inverse()
	var shapes: Dictionary[Mesh, int] = {}
	var sizes: PackedInt32Array = []
	var points := FileAccess.open(folder.path_join("shapes.bin"), FileAccess.WRITE)
	var places := FileAccess.open(folder.path_join("places.bin"), FileAccess.WRITE)
	var things := []
	for drawn in still:
		var many := drawn as MultiMeshInstance3D
		var mesh: Mesh = null
		if many != null and many.multimesh != null:
			mesh = many.multimesh.mesh
		elif drawn is MeshInstance3D:
			mesh = (drawn as MeshInstance3D).mesh
		var triangles := SunShadeMap.triangles_of(drawn)
		if triangles == 0:
			continue
		if not shapes.has(mesh):
			var faces := mesh.get_faces()
			shapes[mesh] = sizes.size()
			sizes.append(faces.size())
			points.store_buffer(faces.to_byte_array())
		var place := into * drawn.global_transform
		var copies := many.multimesh.instance_count if many != null else 1
		for i in copies:
			var at := place * many.multimesh.get_instance_transform(i) if many != null else place
			var row: PackedFloat32Array = []
			for side: Vector3 in [at.basis.x, at.basis.y, at.basis.z, at.origin]:
				row.append_array([side.x, side.y, side.z])
			places.store_buffer(row.to_byte_array())
		var key := SunShadeMap.thing_key(place * drawn.get_aabb(), triangles)
		var slack := WINDY if _sways(drawn, mesh) else STILL
		things.append([str(key), shapes[mesh], copies, slack, String(land.get_path_to(drawn))])
	var list := FileAccess.open(folder.path_join("things.json"), FileAccess.WRITE)
	list.store_string(JSON.stringify({"shapes": sizes, "things": things}))


static func _sways(drawn: GeometryInstance3D, mesh: Mesh) -> bool:
	for i in mesh.get_surface_count():
		var made_of := drawn.material_override
		if made_of == null and drawn is MeshInstance3D:
			made_of = (drawn as MeshInstance3D).get_active_material(i)
		if made_of == null:
			made_of = mesh.surface_get_material(i)
		if made_of is ShaderMaterial and "VERTEX" in (made_of as ShaderMaterial).shader.code:
			return true
	return false


## Whether the sun draws the triangles that turn their back to it as well. Most of the cliff is a
## skin with one side: from behind, its shadow is not there.
static func _throws_from_behind(drawn: MeshInstance3D, surface: int) -> bool:
	if drawn.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED:
		return true
	var made_of := drawn.get_active_material(surface)
	if made_of is BaseMaterial3D:
		return (made_of as BaseMaterial3D).cull_mode == BaseMaterial3D.CULL_DISABLED
	if made_of is ShaderMaterial:
		return "cull_disabled" in (made_of as ShaderMaterial).shader.code
	return false
