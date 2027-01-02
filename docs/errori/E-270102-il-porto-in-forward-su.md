# E-270102-il-porto-in-forward-su: Il porto in Forward+ su Vulkan software riempie i 16 GB e chiude la sessione

**Data:** 02/01/2027

**Sessione:** Costruire molo, saline e mulino

**Cosa è successo:** ripresa del porto con Wren nel cloud, con Vulkan software: la memoria sale di circa 1 GB ogni 6 secondi fino a 13-14 GB, il sistema uccide il processo e una volta ha riavviato la sessione.

**Causa:** la somma di due cose. Il porto intero disegnato senza scheda video ne chiede circa 12,6 da solo. Una prova fallita prima era rimasta aperta e ne teneva altri 6. Togliere modelli dalla scena ha abbassato poco il picco.

**Impatto:** circa 40 minuti persi; nessun file perso.

**Soluzione:** `tools/godot/narrows_wider_shots.tscn` con `leggero` (stanze, relitto e piante basse fuori, niente `PipelineWarmup`), `MALLOC_ARENA_MAX=2`, e uno script che chiude Godot a 13,3 GB. Circa due minuti di avvio, poi uno per immagine. Con OpenGL la memoria basta ma l'acqua esce sbagliata. `LP_NATIVE_VECTOR_WIDTH=128` fa cadere il driver.

**Regola nata:** prima di disegnare il porto nel cloud controllare con `ps -C godot` che non resti aperto un altro Godot, e salvare il lavoro su GitHub.

**Stato:** Risolto
