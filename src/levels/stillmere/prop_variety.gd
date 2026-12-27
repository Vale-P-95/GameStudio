## Keeps the repeated props of Stillmere from looking stamped out: by where it stands, each one
## takes its own wear (a tint of its own materials), size, turn and lean. Textures stay shared,
## so no video memory is added but a few small material copies.
class_name PropVariety
extends RefCounted

## Loose things: tint, size, turn and lean all change. The value is the largest turn (degrees).
const LOOSE := {
	"marsh_reed_bed": 180.0,
	"marsh_reed_bed_b": 180.0,
	"marsh_fish_traps": 180.0,
	"stillmere_driftwood": 180.0,
	"marsh_lily_pads": 180.0,
	"marsh_fish_rack": 9.0,
	"marsh_net_rack": 9.0,
	"marsh_laundry": 7.0,
	"marsh_reed_boat": 14.0,
	"marsh_boat_heron": 4.0,
	"marsh_boat_fisher": 6.0,
	"marsh_boat_awning": 6.0,
	"marsh_boat_raft": 6.0,
	"marsh_boat_skiff": 8.0,
	"marsh_mooring_cluster": 180.0,
}
## Built things that must keep their measures: only the weathering changes.
const WEATHERED: Array[String] = [
	"marsh_post_notched",
	"marsh_marker_stakes",
	"marsh_tether_stump",
	"marsh_stone_cairn",
	"marsh_offering_box",
	"marsh_shell_chime",
	"marsh_crag",
	"marsh_peat_bank",
	"marsh_menhir",
	"marsh_log_bridge",
	"marsh_snag",
	"marsh_fungus_log",
	"marsh_weir",
	"marsh_sunk_roof",
	"marsh_hull_ribs",
	"marsh_old_posts",
	"marsh_sluice",
	"marsh_reed_mat",
	"marsh_wattle",
	"marsh_path_litter",
	"marsh_house_small",
	"marsh_house_two",
	"marsh_house_gable",
	"marsh_boat_house",
	"marsh_boat_shop",
	"marsh_smokehouse",
	"marsh_pier_4",
	"marsh_pier_nets",
	"marsh_jetty_narrow",
	"marsh_catwalk_6",
	"marsh_walkway_high",
]
## Fresh, sun bleached, damp, mossy and smoke stained.
const WEAR: Array[Color] = [
	Color(1.0, 1.0, 1.0),
	Color(1.14, 1.09, 0.98),
	Color(0.80, 0.83, 0.86),
	Color(0.95, 0.96, 0.86),
	Color(1.04, 0.90, 0.80),
]

static var _copies: Dictionary[String, Material] = {}


## The size of a loose prop, its own for each place; (1, 1, 1) for the rest.
static func size_at(piece: String, at: Vector3) -> Vector3:
	if not LOOSE.has(piece):
		return Vector3.ONE
	var wide := _share(at, 1) * 0.32 + 0.84
	return Vector3(wide, _share(at, 2) * 0.34 + 0.83, wide)


## Degrees added to the yaw of a loose prop, and its lean as (pitch, roll).
static func turn_at(piece: String, at: Vector3) -> Vector3:
	if not LOOSE.has(piece):
		return Vector3.ZERO
	var yaw := (_share(at, 3) * 2.0 - 1.0) * float(LOOSE[piece])
	var lean := 0.0 if "_boat" in piece or piece.ends_with("pads") else 2.5
	return Vector3((_share(at, 4) * 2.0 - 1.0) * lean, yaw, (_share(at, 5) * 2.0 - 1.0) * lean)


## Gives the meshes of `body` the weathering of its place.
static func weather(body: Node3D, piece: String, at: Vector3) -> void:
	if not (LOOSE.has(piece) or piece in WEATHERED):
		return
	var shade := int(_share(at, 6) * WEAR.size()) % WEAR.size()
	if shade == 0:
		return
	for node in body.find_children("*", "MeshInstance3D", true, false):
		var part := node as MeshInstance3D
		if part.mesh == null:
			continue
		for i in part.mesh.get_surface_count():
			var source := part.get_active_material(i)
			if source is BaseMaterial3D or _is_stone_or_kit(source):
				part.set_surface_override_material(i, _weathered(source, shade))


static func _is_stone_or_kit(material: Material) -> bool:
	return material is ShaderMaterial and material.resource_name == KitLibrary.SOLID_MATERIAL


static func _weathered(source: Material, shade: int) -> Material:
	var key := "%d/%d" % [source.get_instance_id(), shade]
	if not _copies.has(key):
		_copies[key] = _tinted(source, WEAR[shade])
	return _copies[key]


static func _tinted(source: Material, wear: Color) -> Material:
	var plain := source as BaseMaterial3D
	if plain != null:
		var copy := plain.duplicate() as BaseMaterial3D
		copy.albedo_color = plain.albedo_color * wear
		return copy
	var painted := source as ShaderMaterial
	if painted.shader != LandDressing.STONE_SHADER:
		return KitSurface.tinted(painted, wear)
	var rock := painted.duplicate() as ShaderMaterial
	for part: String in ["stone_color", "deep_color"]:
		rock.set_shader_parameter(part, (painted.get_shader_parameter(part) as Color) * wear)
	return rock


## 0-1, the same every time for the same place and question.
static func _share(at: Vector3, question: int) -> float:
	var key := Vector3i((at * 10.0).round())
	return float(absi(hash([key.x, key.z, question])) % 1000) / 1000.0
