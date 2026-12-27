# Controllo mesh della PR 645 (skill `blender-asset-qa`, profilo `game`, LOD0 dei GLB)

Eseguito su hold_aqueduct, hold_tavern_a, hold_barge, hold_canal_400, hold_chancellery. Il profilo segnala errori su tutti; letti così:

| Segnalazione | Esito |
|---|---|
| Facce con UV ad area zero | Voluto: le tinte piene usano una sola cella dell'atlante. |
| Parti staccate | Ornamenti appoggiati (lanterne, stendardi, foglie, chiodature): nessuno visibile sospeso nelle viste di gioco. |
| Coppie complanari sovrapposte (1-112 per modello) | Sparse sui giunti dei conci e sul ponte delle chiatte, stessa texture in coordinate di mondo. Aperto: da guardare in movimento sul PC per escludere sfarfallii. |
| UV sovrapposte, vertici doppi | Atteso per kit a texture ripetuta e GLB con vertici separati per spigolo. |

Percorsi: `verify_scrivenhold` OK (skill `level-design`: raggiungibilità). Prestazioni: misura sul PC in attesa.
