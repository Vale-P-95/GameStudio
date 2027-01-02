# E-270102-luce-sbagliata-nelle-riprese-del: Luce sbagliata nelle riprese del porto

**Data:** 02/01/2027

**Sessione:** Creare finte stanze dietro le finestre

**Cosa è successo:** Nelle prime riprese la stanza vera era nera e contrastata e la finta no. Nelle seconde la ripresa di notte era uguale a quella di mezzogiorno.

**Causa:** Prima il gioco era in pausa per la schermata del primo avvio, quindi la luce della stanza era ferma ai valori di partenza. Poi l'ora scritta nell'orologio veniva cancellata: al primo fotogramma senza pausa `DayNightCycle` prende l'ora della luce del gioco.

**Impatto:** Circa 40 minuti di riprese rifatte.

**Soluzione:** `photo_rooms_film.gd` toglie la schermata e la pausa, aspetta due fotogrammi e solo dopo scrive l'ora.

**Regola nata:** In uno strumento che riprende il porto l'ora si scrive dopo due fotogrammi senza pausa. Prima di una ripresa lunga si guarda un fotogramma per ogni ora.

**Stato:** Corretto
