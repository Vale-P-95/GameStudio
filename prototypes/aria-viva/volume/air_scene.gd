## PROTOTYPE - NOT FOR PRODUCTION
## Common set up of the test land with our air, used by the pictures and the scene test.
extends RefCounted

const Valle := preload("res://comune/valle.gd")
const Volume := preload("air_volume.gd")
const Fallback := preload("fallback_inputs.gd")


## Adds the volume to the test land. Returns the AirVolume; its inputs are a Fallback.
static func add_air(land: Dictionary) -> Volume:
	var floor_y := Valle.height(0.0, 0.0)
	var s := Valle.HOUSE_SIZE
	var room := AABB(Vector3(-s.x / 2, floor_y, -s.z / 2), Vector3(s.x, s.y, s.z))
	var inputs := Fallback.new()
	inputs.room = room
	var air := Volume.new()
	air.sun = land.sun
	air.inputs = inputs
	air.sky_blockers = [[room, 0.12]]
	air.fixed_delta = 1.0 / 60.0
	air.attach(land.world)
	return air
