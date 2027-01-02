# E-270102-i-muri-che-nascondono-cancellavano: I muri che nascondono cancellavano cose in vista

**Data:** 02/01/2027

**Sessione:** Setacciare il gioco dagli sprechi (PR 1074)

**Cosa è successo:** riaccesi sulla mappa intera i muri che nascondono, vicino al cancello di assi (42,9; 4,5; -11,0) spariva mezza barca; in discesa verso la secca un pezzo grande dell'immagine. Trovato camminando sul PC prima dell'unione.

**Causa:** le sagome vengono dalle forme d'ombra. 23 di queste sono più grandi di ciò che si vede, o lo diventano quando si semplificano (la rupe della discesa fino a 1,2 m), e coprono i varchi. Il primo controllo in cloud non l'ha visto: guardava da meno punti, e la scheda di benvenuto del gioco copriva parte dell'immagine.

**Impatto:** nessuno nel gioco: la PR non era unita.

**Soluzione:** le 23 forme sono escluse (`HarbourOccluders.LOOSE`). Nuovo strumento `tools/godot/harbour_occluder_check.tscn`: confronta ogni vista con e senza, e misura quanto ogni sagoma sporge. Ricontrollo in cloud: 666 viste lungo i percorsi e 360 attorno ai due punti, zero diverse; con le forme di prima il controllo trova il difetto.

**Regola nata:** una forma d'ombra nuova o cambiata si controlla con lo strumento prima di unirla; prima di confrontare immagini si nascondono menu e scritte.

**Stato:** Risolto, riprovato sul PC (circa 720 viste a mezzogiorno, al massimo 5 punti diversi su 518.400; barca da 424 a 0). Ombre al tramonto non confrontate.
