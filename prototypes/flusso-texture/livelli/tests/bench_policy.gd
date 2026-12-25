# PROTOTYPE - NOT FOR PRODUCTION
extends SceneTree
## Cost of one `plan` with many textures: `godot --headless --path livelli -s tests/bench_policy.gd`

func _init() -> void:
	var offsets := CtexChain.chain_offsets(4096, 4096, 16, 13)
	var sizes := PackedInt64Array()
	for level: int in 13:
		sizes.append(offsets[13] - offsets[level])
	for count: int in [42, 200, 500, 1000]:
		var policy := StreamPolicy.new()
		policy.budget_bytes = 1500 << 20
		for id: int in count:
			policy.add(id, sizes, 4)
		var times: Array[int] = []
		for frame: int in 400:
			policy.begin_requests()
			for id: int in count:
				policy.request(id, 0.02 * absf(id - frame), 100.0)
			var start := Time.get_ticks_usec()
			for job: StreamPolicy.Job in policy.plan(frame / 60.0):
				policy.complete(job.id, true)
			times.append(Time.get_ticks_usec() - start)
		times.sort()
		print("%d textures: plan median %d us, p99 %d us, bias %.2f" % [count, times[200], times[396], policy.bias])
	quit()
