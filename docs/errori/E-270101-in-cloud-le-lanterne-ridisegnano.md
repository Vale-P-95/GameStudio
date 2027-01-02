# E-270101-in-cloud-le-lanterne-ridisegnano: In cloud le lanterne ridisegnano l'ombra anche a gioco fermo

**Data:** 01/01/2027

**Sessione:** Alleggerire ombre e luci al tramonto

**Cosa è successo:** Nel conto dei triangoli in cloud le lanterne ridisegnavano l'ombra a ogni fotogramma anche con Wren nascosta e tutto fermo.

**Causa:** Ipotesi letta nel codice, non provata: le lampade si contendono i posti nella mappa delle ombre, e Godot lascia cedere un posto solo dopo 500 ms. Sul PC succede al massimo due volte al secondo; in cloud un fotogramma dura più di 500 ms, quindi a ogni fotogramma.

**Impatto:** Il conto in cloud delle lanterne a gioco fermo è più alto del vero.

**Soluzione:** Confrontare solo prima e dopo nello stesso ambiente, con Wren vicina alle lanterne, che le fa ridisegnare comunque.

**Regola nata:** Il costo delle lanterne a gioco fermo si misura sul PC, non in cloud.

**Stato:** Aggirato
