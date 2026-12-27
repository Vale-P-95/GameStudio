## The maths and the report of the automatic playtester (tools/godot/playtester).
extends GdUnitTestSuite

const FindingBook := preload("res://tools/godot/playtester/finding_book.gd")
const Track := preload("res://tools/godot/playtester/track.gd")
const ReportWriter := preload("res://tools/godot/playtester/report_writer.gd")
const VisualIndex := preload("res://tools/godot/playtester/visual_index.gd")
const MasterList := preload("res://tools/godot/playtester/master_list.gd")


func _corner() -> Track:
	return Track.new(PackedVector2Array([Vector2(0, 0), Vector2(10, 0), Vector2(10, 10)]))


func test_track_gives_the_spot_of_a_metre() -> void:
	var track := _corner()
	assert_float(track.length).is_equal_approx(20.0, 0.001)
	assert_vector(track.at(5.0)).is_equal_approx(Vector2(5, 0), Vector2.ONE * 0.001)
	assert_vector(track.at(15.0)).is_equal_approx(Vector2(10, 5), Vector2.ONE * 0.001)
	assert_vector(track.at(99.0)).is_equal(Vector2(10, 10))


func test_track_does_not_skip_a_loop() -> void:
	# Out and back on the same line: at the start the end is just as near.
	var track := Track.new(PackedVector2Array([Vector2(0, 0), Vector2(20, 0), Vector2(0, 0)]))
	assert_float(track.nearest(Vector2(1, 0), 0.0, 4.0)).is_equal_approx(1.0, 0.001)
	assert_float(track.nearest(Vector2(1, 0), 36.0, 40.0)).is_equal_approx(39.0, 0.001)


func test_track_measures_the_distance_of_a_spot() -> void:
	assert_float(_corner().distance_to(Vector2(5, 3))).is_equal_approx(3.0, 0.001)


func test_near_equal_defects_become_one() -> void:
	var book := FindingBook.new()
	book.add("blocco", FindingBook.Severity.MEDIUM, Vector3.ZERO, "strada", "x")
	book.add("blocco", FindingBook.Severity.CRITICAL, Vector3(1, 0, 0), "strada", "x")
	book.add("blocco", FindingBook.Severity.MEDIUM, Vector3(9, 0, 0), "strada", "x")
	assert_int(book.findings.size()).is_equal(2)
	assert_int(book.findings[0]["count"]).is_equal(2)
	assert_int(book.findings[0]["severity"]).is_equal(FindingBook.Severity.CRITICAL)


func test_defects_come_out_from_the_worst() -> void:
	var book := FindingBook.new()
	book.add("a", FindingBook.Severity.MINOR, Vector3.ZERO, "uno", "x")
	book.add("b", FindingBook.Severity.CRITICAL, Vector3.ZERO, "due", "x")
	var ranked := book.ranked()
	assert_str(ranked[0]["subject"]).is_equal("due")
	assert_int(ranked[0]["id"]).is_equal(1)
	assert_array(book.tally()).is_equal([1, 0, 0, 1])


func test_the_report_names_place_and_severity() -> void:
	var book := FindingBook.new()
	book.add("blocco", FindingBook.Severity.CRITICAL, Vector3(12, 3, -40), "strada", "Si ferma.")
	var run := {
		"land": "prova",
		"facts": [["Sentieri", "1"]],
		"paths": {"strada": [[0, 0], [10, 0]]},
		"findings": book.ranked(),
	}
	assert_str(ReportWriter.to_markdown(run)).contains("| 1 | blocco | 12, 3, -40 | Si ferma. |")
	assert_str(ReportWriter.to_markdown(run)).contains("## Critico")
	assert_str(ReportWriter.to_html(run)).contains("id='d1'")


func test_finding_book_includes_a_defect_of_another_report_as_the_same_one() -> void:
	var book := FindingBook.new()
	book.add("errore nel registro", FindingBook.Severity.SERIOUS, Vector3.ZERO, "x", "testo")
	(
		book
		. include(
			{
				"kind": "errore nel registro",
				"severity": 1.0,
				"at": [90.0, 0.0, 0.0],
				"subject": "x",
				"text": "testo",
				"details": {},
				"count": 4.0,
			}
		)
	)
	assert_int(book.findings.size()).is_equal(1)
	assert_int(book.findings[0]["count"]).is_equal(5)


func test_track_finds_where_the_line_comes_back_on_itself() -> void:
	var track := Track.new(PackedVector2Array([Vector2(0, 0), Vector2(0, 8), Vector2(0, -10)]))
	assert_float(track.turn_after(7.0, 1.6)).is_equal_approx(8.0, 0.001)
	assert_float(track.turn_after(3.0, 1.6)).is_equal(INF)
	assert_float(_corner().turn_after(9.0, 1.6)).is_equal(INF)


func _run(land: String, spots: Array) -> Dictionary:
	var book := FindingBook.new()
	for spot: Vector3 in spots:
		book.add("trappola", FindingBook.Severity.CRITICAL, spot, "fuori strada", "Non esce.")
	book.add("avviso nel registro", FindingBook.Severity.MINOR, Vector3.ONE, "x", "Avviso.")
	return {"land": land, "folder": "", "findings": book.ranked()}


func test_master_list_tells_a_repeated_defect_once_for_each_land() -> void:
	var runs: Array[Dictionary] = [
		_run("floe", [Vector3(9, 0, 0), Vector3(50, 0, 0)]), _run("narrows", [Vector3(9, 0, 0)])
	]
	var rows := MasterList.rows_of(runs)
	assert_int(rows.size()).is_equal(3)
	assert_array(rows[0]["lands"]).is_equal(["floe"])
	assert_array(rows[0]["places"]).has_size(2)
	assert_array(rows[2]["lands"]).is_equal(["floe", "narrows"])
	assert_str(MasterList.headline(rows)).starts_with("3 difetti diversi: 2 critici")


func test_visual_index_leaves_out_a_thing_taken_away_by_the_game() -> void:
	var root: Node3D = auto_free(Node3D.new())
	add_child(root)
	var gate := MeshInstance3D.new()
	gate.mesh = BoxMesh.new()
	root.add_child(gate)
	var index := VisualIndex.new()
	index.build(root, [])
	assert_int(index.around(Vector3.ZERO, 0.5).size()).is_equal(1)
	gate.free()
	assert_int(index.around(Vector3.ZERO, 0.5).size()).is_equal(0)
	assert_str(index.first_between(Vector3.BACK, Vector3.FORWARD)).is_equal("")
