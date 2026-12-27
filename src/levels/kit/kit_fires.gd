## The fires of the kit pieces (kit_fires.json): braziers, ovens, kilns, cauldrons and torches all
## burn with [HearthFire], and the hearths left cold show ash and half burnt wood. The models hold
## no flames of their own: tools/blender/fire_beds/strip_painted_fire.py takes them away.
##
## Each fire: `at` its foot in the metres of the model, `size` width and height of the flames,
## `bed` none, wood or coals with its `bed_size`, `yaw` (degrees) and `depth` where the mouth asks
## for them, `lit` false for a cold hearth, `light` false where another fire lights the place.
class_name KitFires
extends RefCounted

const PATH := "res://src/levels/kit/kit_fires.json"
## Every fire of a piece belongs to this group.
const GROUP := &"kit_fire"
const BEDS := {
	"none": HearthFire.Bed.NONE, "wood": HearthFire.Bed.WOOD, "coals": HearthFire.Bed.COALS
}
## Distance beyond which flames and bed are not drawn (m).
const SEEN_FROM := 90.0
## Flames narrower than this give no smoke and no sparks: nobody would see them (m).
const AIRY := 0.45
## A lamp or a fire of the layout this near is the same fire (m, on the plan).
const SAME_PLACE := 1.3
const OUT_OF_MOUTH := 0.4

static var _data: Dictionary = {}


static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	return _data


## Lights the fires of `piece` under `parent`, once for each of its `spots` (local transforms).
static func light_up(parent: Node3D, piece: String, spots: Array[Transform3D]) -> void:
	var specs: Array = data().get(piece, [])
	for spot in spots:
		for spec: Dictionary in specs:
			var fire := create(spec)
			var foot: Array = spec["at"]
			var turn := Basis(Vector3.UP, deg_to_rad(float(spec.get("yaw", 0.0))))
			fire.transform = (
				spot * Transform3D(turn, Vector3(float(foot[0]), float(foot[1]), float(foot[2])))
			)
			parent.add_child(fire)


## One fire as `spec` describes it.
static func create(spec: Dictionary) -> HearthFire:
	var fire := HearthFire.new()
	var size: Array = spec["size"]
	fire.size = Vector2(float(size[0]), float(size[1]))
	fire.depth = float(spec.get("depth", fire.size.x * 0.8))
	fire.bed = BEDS[spec["bed"]]
	if spec.has("bed_size"):
		fire.bed_size = Vector2(float(spec["bed_size"][0]), float(spec["bed_size"][1]))
	fire.lit = spec.get("lit", true)
	fire.with_haze = false
	fire.with_smoke = fire.size.x >= AIRY
	fire.with_sparks = fire.size.x >= AIRY
	fire.with_light = spec.get("light", true)
	fire.light_shadows = false
	# A fire with a depth of its own burns in a mouth: its light comes out of it.
	fire.light_ahead = OUT_OF_MOUTH if spec.has("depth") else 0.0
	fire.light_color = Color(1.0, 0.62, 0.32)
	fire.light_energy = float(spec.get("energy", 1.5))
	fire.light_range = float(spec.get("range", 6.0))
	fire.seen_from = float(spec.get("seen_from", SEEN_FROM))
	fire.seed_from_place = true
	fire.add_to_group(GROUP)
	return fire


## The burning fires under `host`, each with its place on the plan.
static func burning(host: Node3D) -> Dictionary[HearthFire, Vector2]:
	var found: Dictionary[HearthFire, Vector2] = {}
	for child in host.find_children("*", "Node3D", true, false):
		var fire := child as HearthFire
		if fire != null and fire.lit and fire.is_in_group(GROUP):
			var place := _place_under(host, fire)
			found[fire] = Vector2(place.x, place.z)
	return found


## The one of the `fires` of [method burning] that stands at `spot`, or null.
static func at(fires: Dictionary[HearthFire, Vector2], spot: Vector3) -> HearthFire:
	for fire in fires:
		if fires[fire].distance_to(Vector2(spot.x, spot.z)) < SAME_PLACE:
			return fire
	return null


static func _place_under(host: Node3D, node: Node3D) -> Vector3:
	var place := node.transform
	var above := node.get_parent() as Node3D
	while above != null and above != host:
		place = above.transform * place
		above = above.get_parent() as Node3D
	return place.origin
