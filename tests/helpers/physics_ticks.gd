class_name PhysicsTicks
extends RefCounted
## Waits for an exact number of physics ticks, so integration tests do not
## depend on wall-clock time (frame delays vary on CI runners and under
## Engine.time_scale changes such as hitstop).


## Returns after at least [param count] full physics ticks have run.
static func run(node: Node, count: int) -> void:
	var tree := node.get_tree()
	# physics_frame fires before the tick's nodes are processed, so one extra
	# wait guarantees the last requested tick has fully completed.
	for i in count + 1:
		await tree.physics_frame
