# E-270101-in-cloud-le-lanterne-ridisegnano: In cloud le lanterne ridisegnano l'ombra anche a gioco fermo

**Data:** 01/01/2027

**Sessione:** Alleggerire ombre e luci al tramonto

**Cosa è successo:** Nel conto dei triangoli in cloud le lanterne ridisegnavano l'ombra a ogni fotogramma anche con Wren nascosta e tutto fermo.

**Causa:** Ipotesi letta nel codice, non provata: le lampade si contendono i posti nella mappa delle ombre, e Godot lascia cedere un posto solo dopo 500 ms. Sul PC succede al massimo due volte al secondo; in cloud un fotogramma dura più di 500 ms, quindi a ogni fotogramma.

**Impatto:** Il conto in cloud delle lanterne a gioco fermo è più alto del vero.

**Soluzione:** Confrontare solo prima e dopo nello stesso ambiente, con Wren vicina alle lanterne, che le fa ridisegnare comunque.

**Aggiornamento 02/01/2027:** spegnendo e riaccendendo le lampade una per una, con l'orologio di sistema rallentato 60 volte, il conto in cloud si assesta. `harbour_shadow_census` lo fa da sé (`_settle_lamps`); l'orologio lento è `slow.c` in `/mnt/project-files/ombre-tramonto/strumenti`.

**Regola nata:** In cloud le lanterne si contano solo a mappe assestate.

**Stato:** Aggirato
