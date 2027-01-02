# E-270102-la-roccia-spunta-dal-prato: La roccia spunta dal prato della pineta

**Data:** 02/01/2027

**Sessione:** Portare nel gioco l'occlusione leggera

**Cosa è successo:** In pineta, sul terreno a destra di Wren, una piccola macchia grigio-azzurra a forma di fiasca, con ogni tipo di occlusione

**Causa:** Nella mesh `cava_terra.glb` la roccia (`cava_rupe_13` e `_14`, materiale `rupe_fondo`) supera il prato (`prato_cava_pineta`) di circa 1 mm lungo la giunta a z = -60,5, da x = 78,4 a 78,7: proprio dove si vede la macchia. Dedotto dalla geometria, non ancora provato spostando il prato. In `cava_rupe.py` sulle strade il prato può stare quasi a filo della roccia

**Impatto:** Solo estetico. Lo stesso controllo su tutta la cava trova altri punti in cui la roccia supera il prato di meno di 5 cm; non è verificato quali si vedano né quali siano voluti

**Soluzione:** PR 1096: `prato_sopra.py` abbassa la roccia in 31 punti delle strade della cava (al massimo 34 mm), fra cui questo; la terra non si muove

**Regola nata:** Quando una superficie ne copre un'altra si controlla sulla mesh finita che resti sopra ovunque

**Stato:** Chiuso
