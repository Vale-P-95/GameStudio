## Unit tests of the look of gas and smoke clouds (src/vfx/gas_cloud.gd).
extends GdUnitTestSuite

const SECONDS := 20.0


func test_presence_swells_holds_and_thins_out() -> void:
	assert_float(GasCloud.presence_at(0.0, SECONDS)).is_equal(0.0)
	assert_float(GasCloud.presence_at(SECONDS * 0.5, SECONDS)).is_equal(1.0)
	assert_float(GasCloud.presence_at(SECONDS, SECONDS)).is_equal(0.0)


func test_create_fills_the_inside_and_marks_the_edge() -> void:
	var radius := 10.0
	var cloud: GasCloud = auto_free(GasCloud.create(radius, 4.0, SECONDS, Color.WHITE, Color.BLACK))
	assert_object(cloud.get_node("Body")).is_instanceof(GPUParticles3D)
	var edge := cloud.get_node("Edge") as GPUParticles3D
	var motion := edge.process_material as ParticleProcessMaterial
	assert_float(motion.emission_ring_radius).is_less_equal(radius)
	assert_float(motion.emission_ring_inner_radius).is_greater(radius * 0.5)


func test_fever_cloud_is_no_longer_a_bare_sphere() -> void:
	var cloud: FeverCloud = auto_free(FeverCloud.create(10.0, SECONDS, 8.0))
	assert_int(cloud.get_child_count()).is_equal(1)
	assert_object(cloud.get_child(0)).is_instanceof(GasCloud)
