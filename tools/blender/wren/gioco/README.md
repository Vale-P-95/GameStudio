# Wren vestito nel gioco

Dal personaggio montato da [accessori](../accessori/README.md) ai file in `assets/art/3d/characters/wren/definitivo/`. Stesso Python e stessa cartella di lavoro di [vestiti](../vestiti/README.md), più `pip install meshoptimizer`.

| Comando | Che cosa fa |
| --- | --- |
| `riporta.py <vestito.glb> <wren_intero.glb del 28/12> <texture di prima> <texture dei capi nuovi> <uscita>` | materiali e forma dei capi di prima sui capi nuovi; farsetto, cordino, cintura e fibbia. Scrive `vestito.glb` e `texture/` |
| `godot --headless --path <progetto> -s ossa.gd -- <vestito.glb> <correttive.json> <ossa.json>` | matrici delle ossa nelle pose su cui sono nate le forme di spalla e anca; serve a `corpo.py` |
| `corpo.py <vestito.glb> <wren_intero.glb del 28/12> <texture> <uscita> [ossa.json]` | toglie i pezzi sempre coperti, alza di 10 mm per la suola, versioni per la distanza, ombra leggera, fogli ritagliati. Con `ossa.json` sistema anche borsa, pendagli, vita e pieghe a punta (`cintura.py`). Stampa `PORI_CORPO`, da riportare in `wren_materiali.gd` |
| `mosse.py <wren_intero.glb del 28/12> <wren_intero.glb nuovo> <mosse di prima> <uscita>` | porta le mosse sullo scheletro nuovo, con elsa e manovella |
| `impugna.py <cartella definitivo> <uscita.json>` | calcola le due prese della spada, ferma e bassa, sulla pelle vera (circa 25 s; vuole scipy, trimesh, rtree). Scrive `wren_impugnatura.json` |
| `godot --fixed-fps 60 --path <progetto> -s tools/godot/sword_grip.gd -- <uscita> <pixel> <scena:istanti:viste>` | foto e pose della mano sulla spada nel gioco vero |
| `presa.py` | misura quanto la pelle entra in manico e guardia nelle pose scritte dal comando sopra |
| `orecchio.py <volto_colore.png> <uscita.png>` | pelle pulita dietro le orecchie. Una volta sola |

Senza giacca (D-138) è il modo normale; `GIACCA=1 python corpo.py …` la rimonta e copre maniche della camicia e spalle del farsetto. `dettagli.py`, chiamato da `corpo.py`, rifà suola, tacco e fibbia e li disegna nei fogli.

Ordine: `riporta.py`, `ossa.gd`, `corpo.py`. Le texture di prima sono in `/mnt/project-files/wren/definitivo-godot/texture/`; `corpo.py` vuole insieme i fogli di `riporta.py` e quelli del corpo in `/mnt/project-files/wren/corpo-nuovo/completo/texture/`.

`gioco/correttive.json` di `16_gioco.py` diventa `wren_correttive.json`. I file di partenza del 28/12 sono in `/mnt/project-files/wren/definitivo-godot/`; le mosse di prima sono nella storia di git, commit 371588ab. `mosse.py` non va lanciato due volte sulle stesse mosse.

Foto di confronto: `godot --path . -s tools/godot/wren_pose.gd -- <cartella> <pixel> nome:real/Corre:0.1:0:130,0,0,.9,0,1.6`.
