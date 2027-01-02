# E-270102-orme-assenti-sulla-mappa-intera: orme assenti sulla mappa intera del porto

**Data:** 02/01/2027

**Sessione:** Ridare le orme e cercare altri sprechi

**Cosa è successo:** Nel gioco Wren non lasciava orme sulla sabbia, benché approvate. Nel vecchio porto funzionavano.

**Causa:** La mappa intera (`narrows_zone.gd`) riscrive i passi di avvio del porto invece di chiamarli, e le due righe che dicono alla sabbia chi cammina erano in `_ready` di `narrows_porto.gd`, non nella parte comune. Con la stessa causa mancavano l'occlusione e la mappa d'ombra delle lampade. La prova delle orme le impostava da sé, quindi passava.

**Impatto:** Le orme sono mancate da quando si gioca la mappa intera; se n'è accorto il setaccio degli sprechi

**Soluzione:** Le due righe stanno in `_start_playing`, che le due mappe hanno in comune. `test_harbour_play.gd` apre il porto dal menu, fa camminare Wren e conta le orme: senza le due righe fallisce.

**Regola nata:** Ciò che vale per le due mappe si scrive nella parte comune. Una prova che collega da sé due pezzi non dimostra che il gioco li colleghi: ne serve una che parta dal menu.

**Stato:** Corretto
