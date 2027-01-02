# E-270101-la-lente-della-memoria-carica: La lente della memoria carica i modelli che doveva solo contare

**Data:** 01/01/2027

**Sessione:** Ridurre e controllare la memoria video

**Cosa è successo:** Con i modelli tenuti per percorso (`LazyScene`, PR 1064) la lente contava ancora circa 1 GB di vecchio Wren, armi e oggetti rapidi.

**Causa:** La lente legge tutte le proprietà degli oggetti. Per quelle calcolate con un `get` la lettura stessa carica il modello dal disco.

**Impatto:** Misure falsate: una versione alleggerita sembrava pesare come prima, e dopo la lente la memoria restava occupata davvero.

**Soluzione:** `memory_lens.gd` salta le proprietà con un `get` (`_computed_by`). Prova: `tests/unit/tools/test_memory_lens_getters.gd`. Conteggio del porto da 3767 a 2756 MB.

**Regola nata:** Uno strumento di misura non deve cambiare ciò che misura: prima di credergli si controlla chi ha caricato la voce.

**Stato:** Corretto
