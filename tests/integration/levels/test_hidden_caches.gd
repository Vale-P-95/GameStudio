## Integration tests: the hidden cache of each land gives the unique weapon of that land, and
## the ground around it leaves room for it (design/mechanics/scrigni-e-ricompense.md).
extends GdUnitTestSuite

const WEAPONS: Dictionary[String, StringName] = {
	"stillmere": &"stillmere_reel_grapnel",
	"cedar_deep": &"cedar_marking_maul",
	"hollow_plains": &"plains_coulter_blade",
	"narrows": &"narrows_line_caster",
	"scrivenhold": &"scrivenhold_parted_dividers",
}
const GROUND := 19.0
const PLAYER_LAYER := 2
## Half the side of the largest box Wren fits in, seen from above (m).
const WREN := 0.35
const HALF_MAP := 200


func _cache(land: String, arsenal: Arsenal) -> WeaponSpot:
	var finds: WeaponFinds = auto_free(WeaponFinds.new())
	add_child(finds)
	finds.build(
		land, arsenal, func(_x: float, _z: float) -> float: return GROUND, 0.0, PLAYER_LAYER
	)
	for spot in finds.spots:
		if spot.kind == "cache":
			return spot
	return null


func test_each_cache_gives_the_unique_weapon_of_its_land() -> void:
	for land in WEAPONS:
		var arsenal := Arsenal.new()
		var cache := _cache(land, arsenal)
		assert_object(cache).override_failure_message(land).is_not_null()
		(cache.get_parent() as WeaponFinds).take(cache, Stores.new())
		assert_bool(arsenal.has(WEAPONS[land])).override_failure_message(land).is_true()


## Wren stands against the front of the solid part, in the middle: from there it opens.
func test_each_solid_cache_is_reached_from_its_front() -> void:
	for land in WEAPONS:
		var cache := _cache(land, Arsenal.new())
		var size: Vector3 = WeaponSpot.SOLID.get(cache.model_id, Vector3.ZERO)
		var at: Vector3 = WeaponSpot.SOLID_AT.get(cache.model_id, Vector3.ZERO)
		var front := Vector3(at.x, 0.8, at.z + size.z * 0.5 + WREN)
		var reach := cache.get_child(0) as CollisionShape3D
		assert_float(front.distance_to(reach.position)).override_failure_message(land).is_less(
			WeaponSpot.REACH - WREN
		)


func test_the_hollow_of_the_grain_pit_is_deeper_than_the_pit_and_level_around() -> void:
	var dug := func(entry: Dictionary) -> bool: return entry.has("hollow")
	var row: Dictionary = WeaponFindsData.containers("hollow_plains").filter(dug)[0]
	var heights := Image.create(HALF_MAP * 2, HALF_MAP * 2, false, Image.FORMAT_RF)
	heights.fill(Color(GROUND, 0.0, 0.0))
	WeaponFinds.dig(heights, "hollow_plains", -INF)
	var level := float(row["y"])
	var middle := Vector2(row["x"], row["z"])
	var pit := WeaponSpot.bounds(ContainerModel.create("hollow_plains_cache")).position.y
	for z in range(-4, 5):
		for x in range(-4, 5):
			var at := Vector2i(roundi(middle.x) + x, roundi(middle.y) + z)
			var away := (Vector2(at) - middle).abs()
			var height := heights.get_pixelv(at + Vector2i.ONE * HALF_MAP).r
			if maxf(away.x, away.y) < 1.0:
				assert_float(height).is_less(level + pit - 0.1)
			elif away.length() <= 2.0:
				assert_float(height).is_equal_approx(level, 0.001)
			elif away.length() > 3.0:
				assert_float(height).is_equal_approx(GROUND, 0.001)
