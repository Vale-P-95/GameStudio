# Curupira: dalla base Higgsfield allo stile c

Piccolo guardiano della foresta di Cedar Deep. Tavola comune: `../leshy_curupira_tavola_stile_c.jpg`.

| | |
|---|---|
| Base | Hunyuan 3D v3 da `curupira_riferimento_higgsfield.jpg`, 195.820 tris |
| Misure | 0,9 m di altezza |
| LOD0 | 30.236 tris (26.750 dopo la pipeline, piu' la suddivisione delle caviglie per la torsione dei piedi) |
| LOD1 | 15.118 tris (`curupira_LOD1.glb`) |
| Pipeline | 1,0 min (bake CPU) |
| QA / export Godot | PASS / PASS, anche il LOD1 (dopo il ritocco 02) |
| IoU sul riferimento | 0,81 (base grezza 0,80 con la stessa camera) |

**Piedi rivolti all'indietro**, il tratto del canone: nel riferimento sono normali. `assets/art/creatures/curupira/scripts/01_piedi_indietro.py`
gira ogni piede di 180 gradi attorno a un asse verticale al centro della caviglia: sotto i 5,5 cm la rotazione e' rigida, tra 5,5
e 12,5 cm l'angolo sale con continuita' (smoothstep), su una fascia suddivisa una volta. La mesh resta chiusa (0 spigoli di
bordo). Talloni in avanti, dita indietro: si legge nel laterale e in `curupira_primo_piano_piedi_{laterale,34}.jpg`.
La caviglia, torta di 180 gradi, mostra qualche piega da vicino.

**Z-fighting.** La base aveva 14 coppie di triangoli sovrapposti, salite a 41 con la torsione. `02_separa_facce_coplanari.py` sposta di
1,5 mm il triangolo piu' piccolo di ogni coppia, senza aprire buchi: dopo 3 passate ne restano 0 e il QA passa.

**Volto e occhi.** Occhi ambra puliti, pupille leggibili, denti turchesi come nel riferimento; nessun ritocco necessario.
Primi piani: `curupira_primo_piano_volto_{fronte,34}_{stile_c,clay}.jpg`. Nessuna parte rompibile, nessun emissivo.

Render: `curupira_stile_c_34.jpg` (camera calibrata sul riferimento), `_laterale.jpg`, `_cedardeep.jpg`, `_scala_umana.jpg` (figura di 1,70 m).
