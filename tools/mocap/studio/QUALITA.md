# Metro di qualità dello studio di animazione

Una clip entra nel gioco solo se passa questi controlli **e** a occhio (peso, anticipo, contatto, silhouette).
I limiti sono un punto di partenza: si correggono quando una clip approvata da Valerio li supera o una bocciata li rispetta.

| # | Voce | Misura | Limite |
| --- | --- | --- | --- |
| 1 | Piedi fermi | spostamento del piede d'appoggio durante un contatto | ≤ 2 cm |
| 2 | Terreno | punta o tallone sotto terra | ≤ 1 cm |
| 3 | Scatti | rotazione di un'articolazione in 1/30 s | ≤ 45° |
| 4 | Fluidità | tremolio: quota di energia sopra 8 Hz nelle rotazioni, esclusi i fotogrammi di impatto | ≤ quella delle andature da cattura vera (misurata) |
| 5 | Articolazioni | `tools/audit/wren_motion_check.py` (limiti in `tools/godot/wren_bench.md`) | tutto `ok` |
| 6 | Somiglianza al video | errore medio di direzione di braccia e gambe proiettate, solo sulle parti viste | ≤ 12° |
| 7 | Tempi | pose chiave rispetto al video (dopo l'eventuale cambio di ritmo voluto) | ± 2 fotogrammi |
| 8 | Peso | da fermo, baricentro proiettato dentro l'appoggio dei piedi | entro 10 cm |
| 9 | Impugnature | distanza tra il palmo e il punto di presa dell'arma | ≤ 2 cm |
| 10 | Onestà | parti del corpo non viste dal video | segnalate, mai presentate come misurate |
