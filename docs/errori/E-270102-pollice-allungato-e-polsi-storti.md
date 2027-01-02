# E-270102-pollice-allungato-e-polsi-storti: pollice allungato e polsi storti sulla spada

**Data:** 02/01/2027

**Sessione:** Correggere pollice e polsi sulla spada

**Cosa è successo:** nella presa della PR 1128 il pollice di Wren sembrava lungo quasi il doppio e i polsi erano piegati fino a 69 gradi. L'ha visto Valerio, non le misure.

**Causa:** la spada delle clip stava di traverso alla mano e lontana dal palmo; il calcolo la lasciava lì e piegava il pollice di lato per arrivarci, tirando la pelle fino a 2,75 volte. Si misuravano contatto e pelle dentro il manico, non pelle tirata e angoli dei polsi.

**Impatto:** una prova respinta e un giro in più.

**Soluzione:** manico in diagonale nel palmo, pollice con i soli movimenti di uno vero, polsi e gomiti dei colpi ricalcolati attorno alla presa (`impugna.py`, `polsi.py`).

**Regola nata:** una presa si controlla con `misura_presa.py` lungo tutta la mossa: pelle sotto 1,8 volte e polso sotto 45 gradi nei colpi, oltre al contatto.

**Stato:** Risolto, in attesa del sì di Valerio
