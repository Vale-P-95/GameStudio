# Wren vestito nel gioco

Dal personaggio montato da [accessori](../accessori/README.md) ai file in `assets/art/3d/characters/wren/definitivo/`. Stesso Python e stessa cartella di lavoro di [vestiti](../vestiti/README.md), più `pip install meshoptimizer`.

| Comando | Che cosa fa |
| --- | --- |
| `corpo.py <vestito.glb> <wren_intero.glb del 28/12> <texture> <uscita>` | toglie i pezzi sempre coperti, alza di 10 mm per la suola, versioni per la distanza, ombra leggera, fogli ritagliati. Stampa `PORI_CORPO`, da riportare in `wren_materiali.gd` |
| `mosse.py <wren_intero.glb del 28/12> <wren_intero.glb nuovo> <mosse di prima> <uscita>` | porta le mosse sullo scheletro nuovo, con elsa e manovella |
| `orecchio.py <volto_colore.png> <uscita.png>` | pelle pulita dietro le orecchie. Una volta sola |

`gioco/correttive.json` di `16_gioco.py` diventa `wren_correttive.json`. I file di partenza del 28/12 sono in `/mnt/project-files/wren/definitivo-godot/`; le mosse di prima sono nella storia di git, commit 371588ab. `mosse.py` non va lanciato due volte sulle stesse mosse.

Foto di confronto: `godot --path . -s tools/godot/wren_pose.gd -- <cartella> <pixel> nome:real/Corre:0.1:0:130,0,0,.9,0,1.6`.
