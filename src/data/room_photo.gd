## The pictures of a room that stand for it from afar: how its surfaces are painted and how each
## light falls on them, taken from a few points in front of the openings and one or two inside.
## LitRoom lays them on the light shape it throws its shadows with, so they keep their depth.
## Made by tools/godot/photo_rooms/photo_rooms.sh.
class_name RoomPhoto
extends Resource

## Inside, each point takes the six faces of a cube.
const FACES := 6
const MAX_EYES := 2
const MAX_FRONTS := 3
## Layers of light of each picture, in the order of cuoci_luce.py: sky, fire, six hours of sun;
## then how much of the sky it mirrors to who stands outside.
const LIGHTS := 9
## Half the width of a face one metre away: a little over 1, so that the edges have neighbours.
const FACE_HALF := 1.02

## One layer for each picture; the alpha is the distance from where it was taken, in parts of `far`.
@export_file("*.png") var paint := ""
## LIGHTS layers for each picture, the fronts first.
@export_file("*.hdr") var light := ""
## Where the first pictures were taken, from the sea, and what is in the middle of them all (the
## room's own space, m). They face the front, and lean to the middle like a lens that shifts.
@export var fronts: PackedVector3Array = []
@export var front_aim := Vector3.ZERO
## Half the width of what they see, at the distance of `front_aim` (m).
@export var front_half := 4.0
## Where the others were taken, inside.
@export var eyes: PackedVector3Array = []
## Two opposite corners of each floor: the light shape has none, because they throw no shadow.
@export var floors: PackedVector3Array = []
@export var far := 24.0


## How far off its axis a picture taken from `front` looks, and half its width, one metre away.
func lens(front: Vector3) -> Vector3:
	var way := front_aim - front
	return Vector3(way.x, way.y, front_half) / -way.z


## Right, up and forward of a face of the cube.
static func face(which: int) -> Basis:
	var forward: Vector3 = [
		Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD, Vector3.UP, Vector3.DOWN
	][which]
	var up := Vector3.UP if which < 4 else Vector3.BACK
	return Basis(forward.cross(up), up, forward)
