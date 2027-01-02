## What a thing the sea can take is made of: size, weight, how much air it holds and how fast the
## water gets to it. From data/galleggianti.json.
class_name DriftStuff
extends RefCounted

enum Form { BOX, CASK }

var form := Form.BOX
## Sides (m); a cask lies along x.
var size := Vector3.ONE
## Dry (kg).
var mass := 20.0
## Room for water inside (m³), and the share of it that comes in each second when it is all under.
var hollow := 0.0
var leaks := 0.0
## Volume with the hollow (m³).
var volume := 0.1
## Grip on sand and stone, and how much it bounces.
var grip := 0.6
var bounce := 0.1
## Lowest point of its weight under its middle (m): a load at the bottom keeps it upright.
var low := 0.0


static func from(spec: Dictionary) -> DriftStuff:
	var stuff := DriftStuff.new()
	stuff.form = Form.CASK if spec.get("forma", "") == "botte" else Form.BOX
	var sides: Array = spec["misure"]
	stuff.size = Vector3(sides[0], sides[1], sides[2])
	stuff.mass = spec["peso"]
	stuff.hollow = spec.get("vuoto", 0.0)
	stuff.leaks = spec.get("filtra", 0.0)
	stuff.grip = spec.get("presa", 0.6)
	stuff.bounce = spec.get("rimbalzo", 0.1)
	stuff.low = spec.get("basso", 0.0)
	var box := stuff.size.x * stuff.size.y * stuff.size.z
	stuff.volume = spec.get("volume", box * (0.7 if stuff.form == Form.CASK else 1.0))
	return stuff


## Share of the water's weight it has, dry: under 1 it floats.
func density() -> float:
	return mass / (volume * FloatingHull.WATER)


## The same once the water has filled it.
func soaked_density() -> float:
	return mass / ((volume - hollow) * FloatingHull.WATER)


## Points that stand for its volume, each for an equal share of it.
func points() -> PackedVector3Array:
	var out := PackedVector3Array()
	if form == Form.CASK:
		# Round: however it rolls, its middle line stands for all of it.
		for x: float in [-0.33, 0.0, 0.33]:
			out.append(Vector3(x * size.x, 0.0, 0.0))
		return out
	for x: float in [-0.29, 0.29]:
		for y: float in [-0.25, 0.25]:
			for z: float in [-0.29, 0.29]:
				out.append(Vector3(x, y, z) * size)
	return out


## Half the height that one of those points stands for (m).
func half_height() -> float:
	return size.y * 0.5 if form == Form.CASK else size[size.min_axis_index()] * 0.25


func shape() -> Shape3D:
	if form == Form.BOX:
		var box := BoxShape3D.new()
		box.size = size
		return box
	# Bellied, or it would roll as a tin does.
	var belly := ConvexPolygonShape3D.new()
	var corners := PackedVector3Array()
	for ring: Vector2 in [
		Vector2(-0.5, 0.42), Vector2(-0.2, 0.5), Vector2(0.2, 0.5), Vector2(0.5, 0.42)
	]:
		for turn in 12:
			var angle := turn * TAU / 12.0
			corners.append(
				Vector3(ring.x * size.x, cos(angle) * ring.y * size.y, sin(angle) * ring.y * size.z)
			)
	belly.points = corners
	return belly
