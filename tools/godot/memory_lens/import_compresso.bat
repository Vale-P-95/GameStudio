@echo off
rem Imports the project and leaves the pictures of the models compressed in video memory (BC7).
rem Run it after every update, from the root of the project. set GODOT=[path] to choose the engine:
rem the "_console" one shows the progress of the import in this window.
setlocal
if "%GODOT%"=="" set "GODOT=godot"
echo.
echo  Preparo le immagini del gioco per la scheda video.
echo  La prima volta dura circa 2 ore e mezza: meglio di notte. Se la interrompi, al giro dopo riprende.
echo  Wren e le armi vengono per prime, le volte dopo si lavorano solo le immagini nuove.
echo.
echo [1/3] Lettura dei file nuovi... %TIME:~0,5%
"%GODOT%" --headless --path . --import || goto :failed
echo [2/3] Wren e le armi, circa un'ora... %TIME:~0,5%
"%GODOT%" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write characters/wren weapons/hero || goto :failed
"%GODOT%" --headless --path . --import || goto :failed
echo [3/3] Tutto il resto... %TIME:~0,5%
"%GODOT%" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write || goto :failed
"%GODOT%" --headless --path . --import || goto :failed
echo Finito alle %TIME:~0,5%.
exit /b 0

:failed
echo Preparazione non riuscita: si puo' rilanciare, riprende da dove era.
exit /b 1
