# PROTOTYPE - NOT FOR PRODUCTION
## Bakes the path fields of a tree and reports how close they are to the marched crown.
## Usage: godot --headless --path . --script res://bake.gd -- <model> <atlas>
extends SceneTree

const CrownField := preload("res://crown_field.gd")
const ASSETS := "res://tmp_assets/"


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var model := args[0] if args.size() > 0 else "tree_oak_a"
	var atlas := args[1] if args.size() > 1 else "oak"
	var start := Time.get_ticks_msec()
	var picture := Image.load_from_file(
		ProjectSettings.globalize_path("%stree_%s_leaves.png" % [ASSETS, atlas])
	)
	var crown := CrownField.new()
	var levels: Array[Array] = []
	for level in 3:
		levels.append(CrownField.surfaces_of("%s%s_LOD%d.glb" % [ASSETS, model, level])["leaves"])
	crown.build(levels[0], picture)
	var points: PackedVector3Array = levels[0][Mesh.ARRAY_VERTEX]
	crown.calibrate(points, 500, 24, 5)
	print("%s: grid %s, leaf area %.0f m2, clumping %.3f, %d ms" % [
		model, crown.size, crown.leaf_area, crown.clumping, Time.get_ticks_msec() - start])
	_report(crown, points)
	var file := FileAccess.open("res://fields/%s.path" % model, FileAccess.WRITE)
	var light := -1.0
	for level in 3:
		var baked := crown.bake(levels[level], light)
		if level == 0:
			light = baked["light"]
		var reach: PackedByteArray = baked["reach"]
		file.store_32(reach.size())
		file.store_buffer(baked["field"])
		file.store_buffer(reach)
		print("  level %d: %d vertices, mean light %.3f, depth times %.2f" % [
			level, reach.size(), baked["light"], baked["thicker"]])
	print("bytes %d, total %d ms" % [file.get_position(), Time.get_ticks_msec() - start])
	file.close()
	quit()


## Error of the light that reaches a leaf, over the upper half of the sky: the three ways to fit
## against the marched voxels, and the packed result against rays through the real cards.
func _report(crown: CrownField, points: PackedVector3Array) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var errors := {"depth": 0.0, "cone": 0.0, "light": 0.0, "packed": 0.0, "flat": 0.0}
	var short := 0.0
	var over := 0.0
	var top := 0.0
	var ray_error := 0.0
	var march_error := 0.0
	var ray_bias := 0.0
	var gap := {"depth": 0.0, "light": 0.0}
	var gap_count := 0
	var count := 0
	var ray_count := 0
	for n in 400:
		var p := points[rng.randi() % points.size()]
		var depths := PackedFloat32Array()
		var exits := PackedFloat32Array()
		var mean := 0.0
		for way in crown.directions:
			var ray := crown.march(p, way)
			depths.append(ray.x)
			exits.append(ray.y)
			mean += ray.x / crown.directions.size()
		var fits := {}
		for kind: String in ["depth", "cone", "light"]:
			fits[kind] = crown.fit(depths, kind)
		fits["packed"] = CrownField.unpack(CrownField.pack(fits["light"]), 0)
		fits["flat"] = Vector4(0, 0, 0, mean)
		var c: Vector4 = fits["light"]
		top = maxf(top, maxf(c.w, Vector3(c.x, c.y, c.z).length()))
		var reach := crown.reach_of(c, exits)
		for i in crown.directions.size():
			var way := crown.directions[i]
			if way.y < 0.05:
				continue
			count += 1
			for kind: String in fits:
				errors[kind] += pow(exp(-CrownField.depth(fits[kind], way)) - exp(-depths[i]), 2.0)
			if exp(-depths[i]) > 0.5:
				gap_count += 1
				for kind: String in gap:
					gap[kind] += exp(-CrownField.depth(fits[kind], way)) - exp(-depths[i])
			var shift := CrownField.depth(c, way) * reach
			short += maxf(exits[i] - shift, 0.0)
			over += maxf(shift - exits[i], 0.0)
			if n < 60 and i % 6 == 0:
				var truth := crown.ray_transmittance(p, way, 48, rng)
				ray_count += 1
				ray_error += pow(exp(-CrownField.depth(fits["packed"], way)) - truth, 2.0)
				march_error += pow(exp(-depths[i]) - truth, 2.0)
				ray_bias += exp(-CrownField.depth(fits["packed"], way)) - truth
	for kind: String in errors:
		print("  light error (rms) %s: %.4f" % [kind, sqrt(errors[kind] / count)])
	print("  bias where light > 0.5: depth %.4f, light %.4f" % [
		gap["depth"] / gap_count, gap["light"] / gap_count])
	print("  against rays: marched %.4f, packed %.4f, bias %.4f" % [
		sqrt(march_error / ray_count), sqrt(ray_error / ray_count), ray_bias / ray_count])
	print("  largest coefficient %.2f; exit short %.2f m, over %.2f m (mean)" % [
		top, short / count, over / count])
