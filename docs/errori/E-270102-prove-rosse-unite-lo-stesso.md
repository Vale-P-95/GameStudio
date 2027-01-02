# E-270102-prove-rosse-unite-lo-stesso: prove rosse unite lo stesso nel gioco

**Data:** 02/01/2027

**Sessione:** Bloccare unioni con prove fallite

**Cosa è successo:** Il 01/01 per tre volte un lavoro con le prove fallite è entrato comunque nel gioco.

**Causa:** Il divieto era solo scritto: nessuna regola di GitHub rendeva obbligatorie le prove. Alcuni controlli partivano solo se cambiavano certi file, quindi non si potevano rendere obbligatori così com'erano.

**Impatto:** Il ramo del gioco poteva restare con prove rosse, e il lavoro seguente partiva da una base rotta.

**Soluzione:** Un controllo unico, «Via libera», che parte su ogni PR, reso obbligatorio nei due rami principali. Provato su un ramo di prova: unione rifiutata con una prova fallita e con prove annullate, accettata se verdi.

**Regola nata:** [COORDINATION](../COORDINATION.md) §10.

**Stato:** Chiuso
