@echo off
rem Imports the project and leaves the pictures of the models compressed in video memory (BC7).
rem Run it after every update, from the root of the project. set GODOT=<path> to choose the engine.
if "%GODOT%"=="" set GODOT=godot
"%GODOT%" --path . --import || exit /b 1
"%GODOT%" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write || exit /b 1
"%GODOT%" --path . --import || exit /b 1
