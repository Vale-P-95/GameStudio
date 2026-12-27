## What the painted ground of a land is made of at a point: which soils give dust under a running
## foot, and which keep the wet print of a boot. Grass, stone, snow and shingle are not here.
class_name GroundUnderfoot
extends RefCounted

## By the name of the ground layer (`_terrain_layers` of each land). `dust` is how much a step
## raises, `crumbs` how much earth it throws, `prints` how well a wet boot shows; `color` is the
## mean of its painted texture, so that what flies up belongs to the ground it comes from.
const SOILS := {
	"dirt": {"dust": 1.0, "crumbs": 1.0, "prints": 1.0, "color": Color(0.89, 0.64, 0.43)},
	"clay": {"dust": 1.0, "crumbs": 0.8, "prints": 1.0, "color": Color(0.74, 0.45, 0.24)},
	"furrows": {"dust": 0.7, "crumbs": 1.0, "prints": 0.8, "color": Color(0.48, 0.32, 0.24)},
	"cracked": {"dust": 1.0, "crumbs": 0.7, "prints": 1.0, "color": Color(0.45, 0.36, 0.25)},
	"bank": {"dust": 0.6, "crumbs": 1.0, "prints": 1.0, "color": Color(0.29, 0.22, 0.14)},
	"humus": {"dust": 0.4, "crumbs": 0.8, "prints": 0.7, "color": Color(0.25, 0.24, 0.11)},
	"cedar": {"dust": 0.7, "crumbs": 0.9, "prints": 0.9, "color": Color(0.43, 0.26, 0.14)},
	"red_earth": {"dust": 0.9, "crumbs": 1.0, "prints": 0.9, "color": Color(0.34, 0.16, 0.08)},
	"silt": {"dust": 0.9, "crumbs": 0.8, "prints": 1.0, "color": Color(0.75, 0.61, 0.52)},
	"gravel": {"dust": 0.6, "crumbs": 0.5, "prints": 0.6, "color": Color(0.41, 0.40, 0.36)},
	"mud": {"dust": 0.0, "crumbs": 0.6, "prints": 0.8, "color": Color(0.27, 0.16, 0.09)},
	"wetmud": {"dust": 0.0, "crumbs": 0.6, "prints": 0.8, "color": Color(0.40, 0.31, 0.19)},
}
## The same layer has other colours in other lands, by the name of their painted ground.
const LAND_COLORS := {
	"eight_vales": {"gravel": Color(0.44, 0.51, 0.53), "mud": Color(0.35, 0.31, 0.25)},
	"hollow_plains": {"gravel": Color(0.73, 0.53, 0.38)},
}
## A foot higher than this over the ground stands on something else: a plank, a step, a rug (m).
const TOUCH := 0.2
## The flats the tide wets: no dust up to the first height over the sea, all of it from the second
## (m). It is where the skin of NarrowsTideFlats keeps its pools.
const TIDE_DAMP := Vector2(0.35, 0.9)
const GroundHeight := preload("res://src/levels/ground_height.gd")


## The soil of `land` under a foot at `at`, with the keys of SOILS, already weighed by how much of
## it shows there. Empty where the ground gives neither dust nor prints.
static func at(land: Node, at: Vector3) -> Dictionary:
	var terrain := land.get(&"terrain") as Terrain3D if land != null else null
	if terrain == null or terrain.data == null or terrain.assets == null:
		return {}
	var height := GroundHeight.at(terrain, at.x, at.z)
	if is_nan(height) or absf(at.y - height) > TOUCH:
		return {}
	var painted := terrain.data.get_texture_id(at)
	if is_nan(painted.x):
		return {}
	var plate := str(land.get(&"ground_plate"))
	var soil := blend(_layer(terrain, painted.x), _layer(terrain, painted.y), painted.z, plate)
	if not soil.is_empty() and land.has_node(^"TideFlats"):
		soil["dust"] *= dry_part(height - (land.get(&"layout") as StillmereLayout).water_level())
	return soil


## How dry (0..1) the flats of the tide are at `over` metres above the sea.
static func dry_part(over: float) -> float:
	return smoothstep(TIDE_DAMP.x, TIDE_DAMP.y, over)


## The soil of two layers that melt into each other, `share` (0..1) of the second, in the
## colours of the land whose painted ground is `plate`.
static func blend(base: String, over: String, share: float, plate := "") -> Dictionary:
	var out := {"dust": 0.0, "crumbs": 0.0, "prints": 0.0, "color": Color.BLACK}
	var earth := 0.0
	for part: Array in [[base, 1.0 - share], [over, share]]:
		var soil: Dictionary = SOILS.get(part[0], {})
		if soil.is_empty() or part[1] <= 0.0:
			continue
		earth += part[1]
		var color: Color = LAND_COLORS.get(plate, {}).get(part[0], soil["color"])
		out["color"] = (out["color"] as Color).lerp(color, part[1] / earth)
		for key: String in ["dust", "crumbs", "prints"]:
			out[key] += float(soil[key]) * part[1]
	return out if earth > 0.0 else {}


static func _layer(terrain: Terrain3D, id: float) -> String:
	var asset := terrain.assets.get_texture_asset(int(id))
	return asset.name if asset != null else ""
