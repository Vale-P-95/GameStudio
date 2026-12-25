# Ombre a ogni scala: guida di lettura

Ricerca del 25/12/2026. Domanda: come dare ombre e volume a prato, chiome e vedute lontane in Godot 4.7.2, su una GTX 1660
Super in QHD, con lo stile dipinto a tre toni.

| Documento | Tema | Che cosa ne abbiamo preso |
|---|---|---|
| [letteratura-erba.md](letteratura-erba.md) | luce e ombra dentro l'erba | attenuazione lungo il raggio (Beer-Lambert) in una mappa attorno a chi guarda: `MeadowShade` |
| [letteratura-lontano.md](letteratura-lontano.md) | ombre lunghe, chiome, macchie di sole | due raggi ai bordi del sole (`HorizonShadows`), spessore di foglie per vertice (`CanopyVolume`) |
| [letteratura-contatto.md](letteratura-contatto.md) | micro-ombre dove le cose si toccano | non ancora sviluppata: è il prossimo candidato |
| [verifica-matematica.md](verifica-matematica.md) | conti delle ombre lunghe contro raggi esatti | difetti della prima versione, poi corretti |
| [revisione-codice.md](revisione-codice.md) | codice della prima versione, revisore diverso dall'autore | blocco all'accensione, chiome lette come muri, conflitto con `GroundMemory`: corretti |

Le due verifiche parlano della **prima** versione di `horizon_*`: i numeri di riga non valgono più. Gli script stanno in
`verifica/` (`python3 verifica.py`, uscita in `esito.txt`).

**Che fonti ci sono.** Articoli scientifici e presentazioni di studi (SIGGRAPH, GDC, JCGT), lezioni universitarie sulla luce nel
fogliame, blog tecnici, sorgenti e documentazione di Godot. I link sono in fondo a ogni documento, con la licenza e se la
fonte è stata letta o vista solo in un riassunto. I numeri "nostri" sono conti o simulazioni fatte qui.

**Provato e scartato.** Macchie di sole sotto le chiome come immagini del disco solare: sul prato fitto diventano rumore e
la vista peggiora rispetto a oggi.
