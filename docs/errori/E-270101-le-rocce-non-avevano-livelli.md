# E-270101-le-rocce-non-avevano-livelli: Le rocce non avevano livelli di dettaglio lontani

**Data:** 01/01/2027

**Sessione:** Alleggerire promontorio e pineta

**Cosa è successo:** Rupi, cava e secca si disegnavano intere anche da oltre 100 m, con i livelli di dettaglio automatici accesi

**Causa:** Le UV erano spezzate in migliaia di isole: il semplificatore di Godot non può togliere uno spigolo su una cucitura. Lo shader di quelle rocce non legge nemmeno le UV

**Impatto:** Circa 960.000 triangoli di roccia senza livelli lontani; nella pineta mezzo milione di troppo fra vista e ombre

**Soluzione:** Provato `rock_import.gd`, che toglie UV e tangenti all'importazione e genera i livelli. Sul PC vale 0,0-0,4 fps, dentro il rumore: tolto dal gioco (PR 1069)

**Regola nata:** Un modello che non usa le UV si esporta senza. Dopo l'importazione di un modello grande si controlla che i livelli ci siano davvero

**Stato:** Chiuso: la correzione non dà fps, le rocce restano intere
