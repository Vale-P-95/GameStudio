# Wren vestito nel gioco

Dal personaggio montato da [accessori](../accessori/README.md) ai file in `assets/art/3d/characters/wren/definitivo/`. Stesso Python e stessa cartella di lavoro di [vestiti](../vestiti/README.md), più `pip install meshoptimizer`.

| Comando | Che cosa fa |
| --- | --- |
| `riporta.py <vestito.glb> <wren_intero.glb del 28/12> <texture di prima> <texture dei capi nuovi> <uscita>` | materiali e forma dei capi di prima sui capi nuovi; farsetto, cordino, cintura e fibbia. Scrive `vestito.glb` e `texture/` |
| `godot --headless --path <progetto> -s ossa.gd -- <vestito.glb> <correttive.json> <ossa.json>` | matrici delle ossa nelle pose su cui sono nate le forme di spalla e anca; serve a `corpo.py` |
| `corpo.py <vestito.glb> <wren_intero.glb del 28/12> <texture> <uscita> [ossa.json]` | toglie i pezzi sempre coperti, alza di 10 mm per la suola, versioni per la distanza, ombra leggera, fogli ritagliati. Con `ossa.json` sistema anche borsa, pendagli, vita e pieghe a punta (`cintura.py`). Stampa `PORI_CORPO`, da riportare in `wren_materiali.gd` |
| `mosse.py <wren_intero.glb del 28/12> <wren_intero.glb nuovo> <mosse di prima> <uscita>` | porta le mosse sullo scheletro nuovo, con elsa e manovella |
| `impugna.py <cartella definitivo> <uscita.json>` | calcola la presa della spada sulla pelle vera, mano destra e mano sinistra (circa 45 s; vuole scipy, trimesh, rtree). Scrive `wren_impugnatura.json` |
| `polsi.py <wren_intero.glb> <cartella delle clip di prima> <wren_impugnatura.json> <uscita>` | rifà spalla, gomito, avambraccio e polso dei colpi attorno a quella presa, con la spada ferma dov'era (circa 40 s). Riscrive `wren_mosse.glb`; il `wren_spada.glb` che scrive non si usa più, lo fa `estrazione.py` |
| `fodero.py presa <cartella definitivo>` | calcola la sinistra attorno al fodero e la aggiunge a `wren_impugnatura.json`, quindi dopo `impugna.py` (circa 40 s) |
| `fodero.py misura <cartella definitivo> <pose.json>` | quanto la mano entra nel fodero in ogni fotogramma scritto da `wren_stance.gd` |
| `attesa.py <cartella definitivo> <uscita>` | costruisce le due pose da fermo con la spada e i passaggi fra loro (circa 5 s; vuole scipy). Scrive `wren_attesa.glb` e `wren_attesa.json`; da rilanciare se cambiano `impugna.py`, `fodero.py` o `Fermo` |
| `estrazione.py <cartella definitivo> <uscita> [scrivi]` | costruisce `Estrae`, `Estrae_Allerta` e `Rinfodera` (circa un minuto; con `scrivi` pochi secondi, dalle curve già trovate in `estrazione_curve.npz`). Scrive `wren_spada.glb` e `wren_spada.json`; da rilanciare dopo `attesa.py` |
| `estrazione.py <cartella definitivo> <pose.json>` | misura nel gioco, dalle pose di `wren_stance.gd`: polsi, scatti, spada e fodero dentro pelle e vestiti in ogni fotogramma |
| `godot --fixed-fps 60 --path <progetto> -s tools/godot/wren_stance.gd -- <uscita> <nome> <pixel> <viste> <da-a/ogni> <comandi>` | foto, film e misure di Wren mentre esegue una lista di comandi; con 0 pixel solo numeri |
| `godot --fixed-fps 60 --path <progetto> -s tools/godot/sword_grip.gd -- <uscita> <pixel> <scena:istanti:viste>` | foto e pose della mano sulla spada nel gioco vero |
| `presa.py` | misura quanto la pelle entra in manico e guardia nelle pose scritte dal comando sopra |
| `misura_presa.py <wren_intero.glb> <cartella delle pose>` | angoli di polso e avambraccio e pelle tirata del pollice lungo una mossa intera |
| `orecchio.py <volto_colore.png> <uscita.png>` | pelle pulita dietro le orecchie. Una volta sola |

Senza giacca (D-138) è il modo normale; `GIACCA=1 python corpo.py …` la rimonta e copre maniche della camicia e spalle del farsetto. `dettagli.py`, chiamato da `corpo.py`, rifà suola, tacco e fibbia e li disegna nei fogli.

Ordine: `riporta.py`, `ossa.gd`, `corpo.py`. Le texture di prima sono in `/mnt/project-files/wren/definitivo-godot/texture/`; `corpo.py` vuole insieme i fogli di `riporta.py` e quelli del corpo in `/mnt/project-files/wren/corpo-nuovo/completo/texture/`.

`gioco/correttive.json` di `16_gioco.py` diventa `wren_correttive.json`. I file di partenza del 28/12 sono in `/mnt/project-files/wren/definitivo-godot/`; le mosse di prima sono nella storia di git, commit 371588ab. `mosse.py` e `polsi.py` non vanno lanciati due volte sulle stesse mosse. Le clip da dare a `polsi.py` sono quelle del commit 1abb1cad; `impugna.py` legge il pugno da `Colpo_Leggero`, le cui dita destre non cambiano.

Foto di confronto: `godot --path . -s tools/godot/wren_pose.gd -- <cartella> <pixel> nome:real/Corre:0.1:0:130,0,0,.9,0,1.6`.
