# E-270102-nella-casa-del-sale-sparivano: Nella casa del sale sparivano padella e focolare: il conto delle facce nascoste vale solo all'aperto

**Data:** 02/01/2027

**Sessione:** Finire la casa del sale

**Cosa è successo:** Nella casa del sale mancavano pezzi di padella, focolare e pareti, e sul tetto spuntavano lastre scure

**Causa:** `facce_nascoste.py` tiene una faccia solo se un raggio esce all'aperto per 40 m: in una stanza non esce nessun raggio. Le lastre scure erano un altro difetto: i sassi del timpano tagliati di sbieco lasciavano una punta sopra la linea del tetto. Tavolato, stecche e fondo del focolare avevano anche la faccia girata dalla parte sbagliata

**Impatto:** Visto nella prima immagine in Blender, prima di entrare nel gioco

**Soluzione:** `togli(..., fuori=0.60)` per i pezzi che si guardano da dentro; i sassi si tagliano alla linea del tetto (`sotto` in `casa_sale.py`); facce rigirate

**Regola nata:** Un modello in cui si entra si controlla anche da dentro, con il rovescio delle facce colorato di magenta: Blender lo mostra, Godot no

**Stato:** chiuso
