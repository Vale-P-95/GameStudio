# E-270102-la-prova-da-fermi-non: La prova da fermi non vede i modelli che cambiano

**Data:** 02/01/2027

**Sessione:** Trovare il costo nascosto in pineta

**Cosa è successo:** `harbour_levels voci=` diceva che alberi e oggetti (`LevelBlend`) non costano quasi niente, e che il grosso del costo dei passaggi morbidi in pineta stava in ciò che nessuna voce toglieva

**Causa:** Due errori nella prova. La telecamera stava ferma in 7 punti, e `LevelBlend` lavora solo mentre ci si sposta: camminando, nei primi 15 m della pineta da 1 a 4 pini sono sempre a metà cambio. In più «tutto» era sempre la prima voce misurata dopo lo spostamento, e la prima sembra più lenta di quanto sia

**Impatto:** La PR 1108 ha stretto la fascia dei ciuffi, che pesava meno del previsto, e sul PC ha recuperato meno di 1 fps. Anche il sospetto di un'ombra in più (E-170) era sbagliato: con e senza la vecchia sfumatura di Godot i triangoli e l'immagine della pineta sono gli stessi, a meno del vento

**Soluzione:** `cammino=<percorso>` misura le stesse voci camminando, un passo a fotogramma. In entrambe le prove i primi fotogrammi si scartano, «tutto» si misura all'inizio e alla fine, l'ordine delle altre voci si alterna, e il riassunto dà anche il rumore

**Regola nata:** Una cosa che lavora solo in movimento si misura in movimento. La voce di confronto si ripete alla fine: la distanza fra le due è il rumore, e un guadagno più piccolo non conta

**Stato:** Risolto nello strumento; i millisecondi camminando vanno misurati sul PC
