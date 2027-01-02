# E-270102-il-fuoco-della-torre-spariva: Il fuoco della torre spariva per un fotogramma

**Data:** 02/01/2027

**Sessione:** Togliere lo sfarfallio dalle parti nascoste (PR 1125)

**Cosa è successo:** con le sagome che nascondono riordinate e il limite a 80.000 triangoli, da (24,6; 5,5; -6,1) verso 60 gradi e da (-36,3; 2,5; -11,5) verso -120 una striscia sul bordo alto dell'immagine mancava in 1-2 fotogrammi su 45.

**Causa:** la striscia erano le fiamme del fuoco della torre: la sagoma del braciere (`Ombra_TorreFuoco`) è piena, le fiamme bruciano dentro. Sul bordo dell'immagine i raggi del motore, che tremano a ogni fotogramma, a volte trovavano solo il braciere. Il controllo nuovo ha trovato altri casi che quello vecchio non vedeva: i pini fra le ante del portone della cava (226 punti su 129.600) e una ventina di viste con 1-8 punti, guardando fra sagome piccole o con fessure (ponte di corda, casotto, cabina del relitto).

**Impatto:** nessuno nel gioco: la PR non era unita.

**Soluzione:** escluse altre 25 sagome (`HarbourOccluders.LOOSE`) e tutte quelle che coprono meno di 10 m² (`SMALLEST`). Strumento nuovo, `tools/godot/harbour_occluder_walk.tscn`: disegna lo stesso fotogramma con e senza sagome, camminando, e scrive che cosa manca e quale sagoma ci sta davanti.

**Regola nata:** il motore nasconde una cosa solo dopo nove fotogrammi coperti, e i suoi raggi sono tanti quanti i processori: il controllo si fa con `jitter_projection` spento e 2048 raggi per processore, o il difetto si vede a caso. Due modelli nello stesso punto devono avere colori diversi, o se ne sparisce uno non si vede. La camera di prova si ferma prima dei muri: dentro un muro i difetti sono falsi. I triangoli invece si contano con `jitter_projection` acceso, come nel gioco, o il risparmio sembra doppio.

**Stato:** Corretto; giri di controllo fatti in cloud, manca la misura sul PC
