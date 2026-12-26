## DrawDistance: far things live longer by the radius of their box and dissolve on their own.
extends GdUnitTestSuite

## Room the renderer keeps for the instance uniforms of a node, and nodes that use them in the
## richest land, with a margin.
const VALUES_PER_NODE := 16
const NODES_OF_A_WOOD := 60000

var _land: Node3D
var _softener: DrawDistance


func before_test() -> void:
	_land = auto_free(Node3D.new())
	add_child(_land)
	_softener = DrawDistance.new()
	_land.add_child(_softener)


## E-170: a paint that dithers with distance casts no shadow. LevelBlend takes these things away.
func test_single_thing_is_pushed_further_and_keeps_its_paint() -> void:
	var rock := _box(100.0)
	var paint := StandardMaterial3D.new()
	rock.material_override = paint
	_land.add_child(rock)
	_softener.soften(rock)
	assert_float(rock.visibility_range_end).is_equal_approx(100.0 * DrawDistance.FARTHER, 0.01)
	assert_object(rock.material_override).is_same(paint)
	assert_bool(rock.has_meta(LevelBlend.ENDS_HERE)).is_true()


func test_a_paint_without_a_twin_dithers() -> void:
	var sign_board := _box(100.0)
	var paint := StandardMaterial3D.new()
	paint.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	sign_board.material_override = paint
	_land.add_child(sign_board)
	_softener.soften(sign_board)
	var faded := sign_board.material_override as BaseMaterial3D
	assert_int(faded.distance_fade_mode).is_equal(BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER)
	assert_float(faded.distance_fade_min_distance).is_greater(faded.distance_fade_max_distance)
	assert_int(paint.distance_fade_mode).is_equal(BaseMaterial3D.DISTANCE_FADE_DISABLED)
	assert_bool(sign_board.has_meta(LevelBlend.ENDS_HERE)).is_false()


## Plants and rocks draw back in their own shader: LevelBlend must not follow thousands of them.
func test_a_paint_that_draws_back_by_itself_is_left_alone() -> void:
	var fern := _box(100.0)
	fern.material_override = ShaderMaterial.new()
	(fern.material_override as ShaderMaterial).shader = Shader.new()
	_land.add_child(fern)
	_softener.soften(fern)
	assert_float(fern.visibility_range_end).is_greater(100.0)
	assert_bool(fern.has_meta(LevelBlend.ENDS_HERE)).is_false()


func test_a_thing_taken_out_of_the_land_before_its_turn_is_still_softened() -> void:
	# The softening is deferred: a rebuilt village may have dropped the piece by then.
	var piece: Node3D = auto_free(Node3D.new())
	var lamp := _box(100.0)
	piece.add_child(lamp)
	_softener.soften(lamp)
	assert_float(lamp.visibility_range_end).is_greater(100.0)


func test_a_plant_that_ends_where_a_wide_cell_starts_still_goes_softly() -> void:
	var wide := _box(400.0)
	wide.visibility_range_begin = 60.0
	wide.set_meta(DrawDistance.WIDE_CELL, true)
	_land.add_child(wide)
	var fern := _box(60.0)
	_land.add_child(fern)
	_softener.soften(fern)
	assert_float(fern.visibility_range_end).is_greater(60.0)


func test_softening_twice_changes_nothing() -> void:
	var rock := _box(100.0)
	_land.add_child(rock)
	_softener.soften(rock)
	var once := rock.visibility_range_end
	_softener.soften(rock)
	assert_float(rock.visibility_range_end).is_equal(once)


func test_cell_lives_longer_by_the_radius_of_its_box() -> void:
	var cell := MultiMeshInstance3D.new()
	cell.multimesh = MultiMesh.new()
	cell.custom_aabb = AABB(Vector3(-30.0, 0.0, -40.0), Vector3(60.0, 1.0, 80.0))
	cell.visibility_range_end = 100.0
	_land.add_child(cell)
	_softener.soften(cell)
	assert_float(cell.visibility_range_end).is_equal_approx(
		100.0 * DrawDistance.FARTHER + 50.0, 0.01
	)


func test_shadow_of_a_cell_stops_where_the_shadows_of_the_sun_end() -> void:
	var caster := MultiMeshInstance3D.new()
	caster.multimesh = MultiMesh.new()
	caster.custom_aabb = AABB(Vector3(-30.0, 0.0, -40.0), Vector3(60.0, 1.0, 80.0))
	caster.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	caster.visibility_range_end = LandDressing.SHADOW_RANGE
	_land.add_child(caster)
	_softener.soften(caster)
	assert_float(caster.visibility_range_end).is_equal_approx(LandDressing.SHADOW_RANGE, 0.01)


func test_level_switches_keep_their_distance() -> void:
	var near := _box(45.0)
	var far := _box(900.0)
	far.visibility_range_begin = 45.0
	_land.add_child(near)
	_land.add_child(far)
	_softener.soften(near)
	_softener.soften(far)
	assert_float(near.visibility_range_end).is_equal(45.0)
	assert_float(far.visibility_range_end).is_greater(900.0)


## A chair of the Plains ended where a wall of the same container changed level: it was taken for
## a switch, never softened, and jumped into view a few steps from Wren.
func test_a_thing_elsewhere_that_starts_there_is_not_the_next_level() -> void:
	var chair := _box(70.0)
	var wall := _box(900.0)
	wall.visibility_range_begin = 70.0
	wall.position.x = 12.0
	_land.add_child(chair)
	_land.add_child(wall)
	_softener.soften(chair)
	assert_float(chair.visibility_range_end).is_greater(70.0)


func test_level_in_a_scene_of_its_own_keeps_its_distance() -> void:
	var piece := Node3D.new()
	var near_scene := Node3D.new()
	var far_scene := Node3D.new()
	var near := _box(45.0)
	var far := _box(160.0)
	far.visibility_range_begin = 45.0
	near_scene.add_child(near)
	far_scene.add_child(far)
	piece.add_child(near_scene)
	piece.add_child(far_scene)
	_land.add_child(piece)
	_softener.soften(near)
	assert_float(near.visibility_range_end).is_equal(45.0)


func test_short_ranges_and_alpha_fades_are_left_alone() -> void:
	var door := _box(20.0)
	var card := _box(260.0)
	card.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	_land.add_child(door)
	_land.add_child(card)
	_softener.soften(door)
	_softener.soften(card)
	assert_float(door.visibility_range_end).is_equal(20.0)
	assert_float(card.visibility_range_end).is_equal(260.0)


## Regression (E-50): with room for 16,384 nodes the woods of Cedar Deep ran out of it, and the
## logs read the colour of something else.
func test_every_node_of_a_wood_has_room_for_its_own_values() -> void:
	var room := int(
		ProjectSettings.get_setting("rendering/limits/global_shader_variables/buffer_size")
	)
	assert_int(room / VALUES_PER_NODE).is_greater_equal(NODES_OF_A_WOOD)


func test_a_giant_casts_the_shadow_of_its_second_level() -> void:
	var spec := {"model": "tree_cedar_giant_a", "atlas": "cedar", "lod_ends": [60.0, 170.0]}
	var giant: MeshInstance3D = auto_free(TreeLibrary.build(spec, Transform3D.IDENTITY))
	var caster := giant.get_node("Shadow") as MeshInstance3D
	assert_int(giant.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	assert_int(caster.cast_shadow).is_equal(GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
	assert_int(caster.mesh.get_faces().size() * 3).is_less(giant.mesh.get_faces().size())


func _box(end: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = BoxMesh.new()
	node.visibility_range_end = end
	return node


func test_the_width_of_the_picture_is_not_stretched_twice() -> void:
	# The game window: a base of 1152 x 648 stretched to the screen.
	var screen: SubViewport = auto_free(SubViewport.new())
	screen.size = Vector2i(2560, 1440)
	screen.size_2d_override = Vector2i(1152, 648)
	screen.size_2d_override_stretch = true
	add_child(screen)
	assert_float(DrawDistance.width_of(screen)).is_equal_approx(2560.0, 1.0)
	screen.size_2d_override = Vector2i.ZERO
	assert_float(DrawDistance.width_of(screen)).is_equal_approx(2560.0, 1.0)


func test_a_large_piece_lives_until_its_edge_is_far() -> void:
	var land: Node3D = auto_free(Node3D.new())
	var river := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(200.0, 1.0, 10.0)
	river.mesh = mesh
	river.visibility_range_end = 100.0
	land.add_child(river)
	var soft: DrawDistance = auto_free(DrawDistance.new())
	land.add_child(soft)

	soft.soften(river)

	assert_float(river.visibility_range_end).is_greater(200.0)


func test_every_scatter_shader_dissolves_far_away() -> void:
	for shader in [
		"kit_leaves",
		"kit_surface",
		"land_line",
		"storybook_bark",
		"storybook_grass",
		"storybook_leaves",
		"storybook_stone",
	]:
		var path := "res://assets/art/shaders/%s.gdshader" % shader
		assert_str((load(path) as Shader).code).contains("far_shown(")
	var rooms := load("res://assets/art/shaders/interior_kit_body.gdshaderinc") as ShaderInclude
	assert_str(rooms.code).contains("far_shown(")


## A line that skips the shadows stays in full sun inside a vault: orange wedges and specks.
func test_the_line_of_the_stones_takes_the_shadows() -> void:
	var line := load(LandDressing.OUTLINE_SHADER) as Shader
	assert_str(line.code).not_contains("shadows_disabled;")
	assert_str(line.code).contains("LIGHT_VERTEX")
