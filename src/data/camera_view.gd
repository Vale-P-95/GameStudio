## Where the camera stands behind Wren in normal play: how far, where she is in the width of the
## picture and how wide the view is, going slowly and running. In a narrow passage it comes nearer.
## PlayerCamera.use_view puts it to use; the player can change it while playing.
class_name CameraView
extends Resource

## With so many times `narrow_room` of space a passage is no longer narrow.
const NARROW_FADE := 1.8

## Name shown to the player.
@export var label := ""
## Height over her feet of the point the camera hangs from (m).
@export_range(0.7, 2.5) var height := 1.55
@export_group("Slow", "slow_")
## Going at this speed or less (m/s) the view is the slow one.
@export_range(0.0, 8.0) var slow_speed := 1.8
## Metres from the point the camera hangs from.
@export_range(1.0, 8.0) var slow_distance := 3.6
## Where Wren is in the width of the picture: 0 the left edge, 0.5 the middle.
@export_range(0.2, 0.65) var slow_place := 0.4
## Vertical field of view (degrees).
@export_range(40.0, 90.0) var slow_fov := 53.0
@export_group("Fast", "fast_")
## The same at this speed or more.
@export_range(0.0, 8.0) var fast_speed := 5.0
@export_range(1.0, 8.0) var fast_distance := 3.6
@export_range(0.2, 0.65) var fast_place := 0.4
@export_range(40.0, 90.0) var fast_fov := 53.0
@export_group("Narrow", "narrow_")
## With less room than this between what is on her left and on her right (m) the camera stays
## within `narrow_distance`. 0 leaves it where it is.
@export_range(0.0, 8.0) var narrow_room := 0.0
@export_range(1.0, 8.0) var narrow_distance := 3.0


## How much of the fast view there is at `speed` (m/s), 0 to 1.
func haste(speed: float) -> float:
	return clampf((speed - slow_speed) / maxf(fast_speed - slow_speed, 0.01), 0.0, 1.0)


## Metres behind her at `speed`, with `room` metres from side to side.
func distance_at(speed: float, room := INF) -> float:
	var far := lerpf(slow_distance, fast_distance, haste(speed))
	if narrow_room <= 0.0:
		return far
	# By degrees: the room changes at every turn of the head, the camera must not go in and out.
	var open := smoothstep(narrow_room, narrow_room * NARROW_FADE, room)
	return lerpf(minf(far, narrow_distance), far, open)


func fov_at(speed: float) -> float:
	return lerpf(slow_fov, fast_fov, haste(speed))


## Metres the camera goes to her right to leave her in her place in the picture, standing
## `distance` metres behind her. The picture is `aspect` times as wide as it is high.
func side_at(speed: float, distance: float, aspect: float) -> float:
	var half_width := distance * tan(deg_to_rad(fov_at(speed) * 0.5)) * aspect
	return half_width * (1.0 - 2.0 * lerpf(slow_place, fast_place, haste(speed)))
