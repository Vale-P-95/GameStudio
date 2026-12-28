# Le sei animazioni di Wren in Godot: importa, gira un filmato per mossa, scrive i tempi.
# Uso: .\gira.ps1 -Godot <percorso di Godot>    Se una mossa fallisce le altre continuano.
param([Parameter(Mandatory = $true)][string]$Godot, [string[]]$Mosse = @("cammina", "corre", "salta", "capriola", "colpo_leggero", "colpo_pesante"))
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force film | Out-Null
$t = Get-Date
& $Godot --headless --path . --import 2>&1 | Out-File film\importa.log
"importazione: {0:n0} s" -f ((Get-Date) - $t).TotalSeconds | Tee-Object film\tempi.txt
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
foreach ($m in $Mosse) {
	$t = Get-Date
	& $Godot --path . res://regia.tscn --audio-driver Dummy --resolution 1920x1080 --write-movie "$PSScriptRoot\film\$m.ogv" --fixed-fps 60 -- "solo=$m" 2>&1 | Out-File "film\$m.log"
	$mb = if (Test-Path "film\$m.ogv") { (Get-Item "film\$m.ogv").Length / 1MB } else { 0 }
	"{0}: {1:n0} s, {2:n0} MB" -f $m, ((Get-Date) - $t).TotalSeconds, $mb | Tee-Object -Append film\tempi.txt
	if ($ff -and $mb -gt 0) { & $ff.Source -y -loglevel error -i "film\$m.ogv" -an -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p "film\$m.mp4" }
}
