# Controllo del posizionamento

Trova, senza PC e senza scheda grafica, oggetti sospesi, sepolti, affondati, duplicati,
compenetrati o che entrano negli edifici.

```sh
# il progetto deve essere già importato (godot --headless --import)
tools/godot/placement_audit/run.sh /tmp/audit                 # tutti i livelli
tools/godot/placement_audit/run.sh /tmp/audit floe room:cartwright
# foto delle segnalazioni di un livello: per_nome e massimo sono facoltativi
xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 \
  res://tools/godot/placement_audit/shots.tscn -- floe /tmp/audit/floe 1 16
```

- `dump.gd` scrive mesh, istanze (anche una per una nelle MultiMesh) e quote del terreno.
  Serve un renderer: in `--headless` le MultiMesh non conservano le posizioni.
- `analyze.py` (numpy, scipy) scrive `findings.json`; le soglie sono in cima al file.
  Le eccezioni volute si possono elencare in `eccezioni.json` accanto allo script
  (campi di una segnalazione con caratteri jolly).
- `shots.gd` fotografa ogni segnalazione da due lati, con un riquadro rosso.

Le segnalazioni sono da guardare, non verdetti: restano falsi allarmi (strutture sospese
volute come ponti e piattaforme, pezzi incastrati di proposito).
