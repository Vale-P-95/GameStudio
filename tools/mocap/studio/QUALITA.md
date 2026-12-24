# Metro di qualità dello studio di animazione

Una clip entra nel gioco solo se passa questi controlli **e** a occhio (peso, anticipo, contatto, silhouette).
I limiti sono un punto di partenza: si correggono quando una clip approvata da Valerio li supera o una bocciata li rispetta.

| # | Voce | Misura | Limite |
| --- | --- | --- | --- |
| 1 | Piedi fermi | deriva del punto che porta il peso durante un contatto (il rotolamento tallone-punta non conta; nei cicli sul posto si misura rispetto al terreno che scorre) | ≤ 2 cm |
| 2 | Terreno | punta o tallone sotto terra | ≤ 1 cm |
| 3 | Scatti | rotazione di un'articolazione in 1/30 s | ≤ 45° |
| 4 | Fluidità | tremolio: quota di energia sopra 8 Hz nelle velocità angolari, esclusi i fotogrammi di impatto (nei cicli brevi non si escludono) | busto, testa, braccia ≤ 0,065; gambe e piedi ≤ 0,20 (sotto 0,15° RMS passa comunque) |
| 5 | Articolazioni | `tools/audit/wren_motion_check.py` (limiti in `tools/godot/wren_bench.md`) | tutto `ok` |
| 6 | Somiglianza al video | errore medio di direzione di braccia e gambe proiettate, solo sulle parti viste | ≤ 12° |
| 7 | Tempi | pose chiave rispetto al video (dopo l'eventuale cambio di ritmo voluto) | ± 2 fotogrammi |
| 8 | Peso | da fermo, baricentro proiettato dentro l'appoggio dei piedi | entro 10 cm |
| 9 | Impugnature | distanza tra il palmo e il punto di presa dell'arma | ≤ 2 cm |
| 10 | Onestà | parti del corpo non viste dal video | segnalate, mai presentate come misurate |

## Come si misura

`python -m tools.mocap.studio.clean.gate <take.npz> [--kp2d f.kp2d.npz]` (vedi `clean/README.md`).
Ogni voce è `pass`, `fail` o `not-measurable`; una voce non misurata non conta mai come superata
(verdetto `INCOMPLETE`). La voce 5 su un file `.npz` controlla solo un sottoinsieme (gomiti, ginocchia,
polsi, torsioni, lunghezza delle ossa): per dirsi superata serve `--glb` con la clip esportata.

## Taratura del tremolio (24/12, voce 4)

Andature approvate di `char_wren_blade_combat.glb`, cicli di 21 fotogrammi:

| Clip | busto e braccia | gambe e piedi |
| --- | --- | --- |
| Gait_Walk | 0,025 | 0,199 |
| Gait_Jog | 0,064 | 0,113 |
| Gait_Sprint | 0,003 | 0,074 |

Catture GEM-X non pulite: busto e braccia 0,116 (salto in corsa) e 0,154 (frenata), dopo la pulizia 0,005.
Busto e gambe si misurano separati perché l'appoggio del piede è alta frequenza vera: un numero unico
(0,11-0,14 nelle andature) non distingueva una cattura tremolante da una buona. Il margine sulla corsa leggera
(0,064 contro 0,065) e sulle gambe della camminata (0,199 contro 0,20) è minimo, con sole tre clip di riferimento.

## Clip approvate che oggi non passano (da decidere, limiti non cambiati)

| Clip | Voce | Misurato | Limite |
| --- | --- | --- | --- |
| Gait_Walk | 1 piedi fermi (terreno a velocità costante) | 5,0 cm | 2 cm |
| Gait_Walk | 2 terreno | 1,6 cm | 1 cm |
| Gait_Jog | 1 piedi fermi | 5,3 cm | 2 cm |
| Gait_Sprint | 1 piedi fermi | 4,3 cm | 2 cm |
| Gait_Sprint | 2 terreno | 4,6 cm | 1 cm |

Il tallone è stimato 5 cm dietro la caviglia, come in `wren_motion_check.py`. Se a occhio queste andature
restano buone, i limiti per i cicli sul posto vanno alzati; altrimenti le clip vanno pulite (`--loop --in-place`).
