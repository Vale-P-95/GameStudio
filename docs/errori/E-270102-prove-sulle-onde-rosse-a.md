# E-270102-prove-sulle-onde-rosse-a: Prove sulle onde rosse a caso: l'orologio del mare va con i fotogrammi

**Data:** 02/01/2027

**Sessione:** Tirare la zattera a mano

**Cosa è successo:** In `test_tide_works.gd` due prove su 14 rosse su GitHub e verdi nel cloud: la barca che si muove di più con il mare mosso e la zattera lasciata a metà che rallenta. Sul ramo della barca la prima era passata.

**Causa:** Due cause. 1) `HarbourSea.time` avanza in `_process`, quindi con il tempo vero: ogni giro di prove incontra un momento diverso delle onde, e su un computer lento più passi di fisica vedono la stessa onda ferma. Le prove confrontavano un solo istante o la sola onda più alta. 2) Nel cloud provavo con le mappe d'onda della PR 1127, che GitHub non ha: senza quelle, sotto la barca la piena alza di 3 cm sia con il mare normale sia con quello doppio, quindi il confronto sull'altezza non poteva riuscire se non per caso.

**Impatto:** Solo le prove. Il gioco a 60 fps non cambia. Finché la 1127 non è unita la barca si alza poco (3 cm invece di 25), anche se si inclina.

**Soluzione:** Nella prova il mare va a passi di fisica e ogni caso parte dallo stesso momento. La barca si confronta sul beccheggio con il mare senza onda lunga, la zattera lasciata rallenta senza onda lunga, l'inclinazione della zattera è la media di tutta la traversata. Riprovate da 2 a 3 momenti diversi dell'onda, con e senza le mappe della 1127.

**Regola nata:** Una prova che dipende dalle onde fissa `HarbourSea.time`, lo fa andare con la fisica e confronta medie, non istanti. Prima dell'invio si prova con gli stessi file del ramo, non con una fusione.

**Stato:** Risolto
