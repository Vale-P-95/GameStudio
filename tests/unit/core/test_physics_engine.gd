extends GdUnitTestSuite
## Guards ADR 0004: without this line in project.godot Godot silently falls
## back to GodotPhysics3D.


func test_project_uses_the_built_in_jolt_engine() -> void:
	var engine: String = ProjectSettings.get_setting("physics/3d/physics_engine")
	assert_str(engine).is_equal("Jolt Physics")
