extends Node3D
## Drives the VFX showcase: scatters wind-swayed grass blades and spawns a
## water ripple at a fixed interval on the pond.

## Seconds between two ripples.
@export var ripple_interval: float = 1.0
## Pond surface node; ripples spawn around its origin.
@export var water: Node3D
## Half size of the area around the pond centre where ripples appear (m).
@export var ripple_area: Vector2 = Vector2(1.2, 0.9)
## Grass blades to scatter.
@export var grass: MultiMeshInstance3D
## Number of grass blades.
@export var grass_count: int = 600
## Half size of the grass field (m).
@export var grass_area: Vector2 = Vector2(7.0, 4.5)
## Circles kept free of grass: x, z = centre, w = radius (y unused).
@export var grass_holes: Array[Vector4] = []
## Half height of the grass blade mesh (m), used to plant blades on the ground.
@export var blade_half_height: float = 0.25
## Seed of the scatter, so the showcase looks the same every run.
@export var scatter_seed: int = 7

var _timer: float = 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = scatter_seed
	_scatter_grass()


func _process(delta: float) -> void:
	_timer += delta
	if water == null or _timer < ripple_interval:
		return
	_timer -= ripple_interval
	var offset := Vector3(
		_rng.randf_range(-ripple_area.x, ripple_area.x),
		0.0,
		_rng.randf_range(-ripple_area.y, ripple_area.y)
	)
	WaterRipple.spawn(self, water.global_position + offset)


func _scatter_grass() -> void:
	if grass == null or grass.multimesh == null:
		return
	var transforms: Array[Transform3D] = []
	var tries := 0
	while transforms.size() < grass_count and tries < grass_count * 4:
		tries += 1
		var pos := Vector3(
			_rng.randf_range(-grass_area.x, grass_area.x),
			0.0,
			_rng.randf_range(-grass_area.y, grass_area.y)
		)
		if _in_hole(pos):
			continue
		var size := _rng.randf_range(0.6, 1.3)
		var basis := Basis(Vector3.UP, _rng.randf() * TAU)
		basis = basis.rotated(Vector3.RIGHT, _rng.randf_range(-0.2, 0.2))
		basis = basis.scaled(Vector3.ONE * size)
		# The blade mesh is centred on its origin: lift it so its base sits on the ground.
		pos.y = blade_half_height * size * 0.9
		transforms.append(Transform3D(basis, pos))
	grass.multimesh.instance_count = transforms.size()
	for i in transforms.size():
		grass.multimesh.set_instance_transform(i, transforms[i])


func _in_hole(pos: Vector3) -> bool:
	for hole in grass_holes:
		if Vector2(pos.x - hole.x, pos.z - hole.z).length() < hole.w:
			return true
	return false
