@echo off
rem Apre nel pannello una cartella risultato: trascinarla su questo file,
rem oppure:  apri_risultato.bat C:\lavoro\risultato
rem Godot: variabile GODOT (percorso completo dell'eseguibile), altrimenti "godot" nel PATH.
setlocal
if "%~1"=="" goto uso
set "RIS=%~f1"
if "%RIS:~-1%"=="\" set "RIS=%RIS:~0,-1%"
if not exist "%RIS%\" goto manca
if defined GODOT set "GODOT=%GODOT:"=%"
if not defined GODOT for %%G in (godot.exe godot4.exe godot.cmd godot.bat) do if not defined GODOT set "GODOT=%%~$PATH:G"
if not defined GODOT goto nogodot
call "%GODOT%" --path "%~dp0." -- "--result=%RIS%"
if errorlevel 1 goto errore
exit /b 0

:uso
echo Trascina la cartella risultato su questo file, oppure: apri_risultato.bat CARTELLA
goto errore
:manca
echo Cartella non trovata: "%RIS%"
goto errore
:nogodot
echo Godot non trovato. Imposta la variabile GODOT, per esempio:
echo   setx GODOT "C:\Godot\Godot_v4.7.2-stable_win64.exe"
echo poi chiudi la finestra e riprova.
:errore
pause
exit /b 1
