@echo off
rem Imports the project and leaves the pictures of the models compressed in video memory (BC7).
rem Run it after every update, from the root of the project. set GODOT=[path] to choose the engine:
rem the "_console" one shows the progress of the import in this window.
setlocal
if "%GODOT%"=="" set "GODOT=godot"
echo.
echo  Preparo le immagini del gioco per la scheda video.
echo  La prima volta puo' durare piu' di un'ora: non chiudere questa finestra.
echo  Le volte dopo si lavorano solo le immagini nuove.
echo.
echo [1/3] Lettura dei file nuovi...
"%GODOT%" --headless --path . --import || goto :failed
echo [2/3] Scelta delle immagini da comprimere...
"%GODOT%" --headless --path . -s res://tools/godot/memory_lens/pack_textures.gd -- --write || goto :failed
echo [3/3] Compressione, il passo lungo... iniziata alle %TIME:~0,5%
"%GODOT%" --headless --path . --import || goto :failed
echo Finito alle %TIME:~0,5%.
exit /b 0

rem The caller decides what to do: the game still starts, with more video memory in use.
:failed
echo Preparazione non riuscita.
exit /b 1
